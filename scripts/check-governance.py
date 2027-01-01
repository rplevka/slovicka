#!/usr/bin/env python3
"""Check dependency release-age quarantine and governance exceptions.

Validates that every resolved npm and Python package in the committed lockfiles
was published at least 7 days ago (or has an explicit, time-boxed exception),
and validates that all documented security exceptions are complete and unexpired.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import gzip
import json
import sys
import time
import tomllib
import urllib.error
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
EXCEPTIONS_FILE = ROOT / "scripts" / "security-exceptions.json"
PACKAGE_LOCK = ROOT / "package-lock.json"
UV_LOCK = ROOT / "tools" / "assetgen" / "uv.lock"
DEFAULT_MAX_AGE_DAYS = 7


def parse_iso(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def load_exceptions(now: datetime) -> list[dict[str, Any]]:
    if not EXCEPTIONS_FILE.exists():
        return []
    data = json.loads(EXCEPTIONS_FILE.read_text(encoding="utf-8"))
    entries = data.get("exceptions", [])
    if not isinstance(entries, list):
        raise SystemExit("security-exceptions.json: 'exceptions' must be a list")
    validated = []
    errors = []
    required = ("kind", "ecosystem", "package", "version", "owner", "reason", "expires")
    for index, entry in enumerate(entries):
        label = f"exceptions[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{label}: must be an object")
            continue
        for key in required:
            if not isinstance(entry.get(key), str) or not entry[key].strip():
                errors.append(f"{label}: missing {key}")
        if entry.get("kind") not in ("release-age", "vulnerability"):
            errors.append(f"{label}: invalid kind {entry.get('kind')!r}")
        if entry.get("kind") == "vulnerability" and not entry.get("id"):
            errors.append(f"{label}: vulnerability exception needs id")
        try:
            expires = datetime.strptime(str(entry.get("expires", "")), "%Y-%m-%d").replace(
                tzinfo=UTC
            ) + timedelta(days=1)
            if expires <= now:
                errors.append(f"{label}: expired on {entry.get('expires')} ({entry.get('package')})")
        except ValueError:
            errors.append(f"{label}: expires must be YYYY-MM-DD")
        validated.append(entry)
    if errors:
        raise SystemExit("Invalid security exceptions:\n" + "\n".join(errors))
    return validated


def has_age_exception(
    exceptions: list[dict[str, Any]], ecosystem: str, name: str, version: str
) -> bool:
    return any(
        e.get("kind") == "release-age"
        and e.get("ecosystem") == ecosystem
        and e.get("package") == name
        and e.get("version") == version
        for e in exceptions
    )


def fetch_npm_metadata(name: str) -> dict[str, Any]:
    url = f"https://registry.npmjs.org/{name}"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "User-Agent": "slovicka-ci-governance",
        },
    )
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                raw = response.read()
                if response.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                return json.loads(raw)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            time.sleep(1 + attempt)
    raise RuntimeError(f"npm metadata fetch failed for {name}: {last_error}")


def npm_lock_versions() -> list[tuple[str, str]]:
    lock = json.loads(PACKAGE_LOCK.read_text(encoding="utf-8"))
    versions: set[tuple[str, str]] = set()
    for path, meta in lock.get("packages", {}).items():
        if not path or meta.get("link"):
            continue
        resolved = meta.get("resolved", "")
        if "registry.npmjs.org" not in resolved:
            continue
        name = path.split("node_modules/")[-1]
        version = meta.get("version")
        if name and version:
            versions.add((name, version))
    return sorted(versions)


def check_npm_ages(
    exceptions: list[dict[str, Any]], cutoff: datetime
) -> list[str]:
    versions = npm_lock_versions()
    by_name: dict[str, list[str]] = {}
    for name, version in versions:
        by_name.setdefault(name, []).append(version)

    issues: list[str] = []
    times_by_name: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        futures = {pool.submit(fetch_npm_metadata, name): name for name in by_name}
        for future in concurrent.futures.as_completed(futures):
            name = futures[future]
            try:
                data = future.result()
            except Exception as exc:  # noqa: BLE001 - report registry failures as CI failures
                issues.append(f"npm: could not check {name}: {exc}")
                continue
            times_by_name[name] = data.get("time", {}) or {}

    for name, locked_versions in sorted(by_name.items()):
        times = times_by_name.get(name)
        if times is None:
            continue
        for version in sorted(locked_versions):
            published = times.get(version)
            if not published:
                issues.append(f"npm: no publish timestamp for {name}@{version}")
                continue
            if parse_iso(published) > cutoff and not has_age_exception(
                exceptions, "npm", name, version
            ):
                issues.append(
                    f"npm: {name}@{version} published {published} is newer than {cutoff.isoformat()}"
                )
    print(f"npm release-age check: {len(versions)} locked package versions checked")
    return issues


def uv_lock_packages() -> list[tuple[str, str, list[str]]]:
    data = tomllib.loads(UV_LOCK.read_text(encoding="utf-8"))
    packages = []
    for package in data.get("package", []):
        source = package.get("source", {})
        if "registry" not in source:
            continue
        name = package.get("name")
        version = package.get("version")
        artifacts: list[dict[str, Any]] = []
        if isinstance(package.get("sdist"), dict):
            artifacts.append(package["sdist"])
        artifacts.extend(package.get("wheels", []) or [])
        upload_times = sorted(
            {a["upload-time"] for a in artifacts if isinstance(a.get("upload-time"), str)}
        )
        if name and version:
            packages.append((name, version, upload_times))
    return sorted(packages)


def check_uv_ages(exceptions: list[dict[str, Any]], cutoff: datetime) -> list[str]:
    packages = uv_lock_packages()
    issues: list[str] = []
    for name, version, upload_times in packages:
        if not upload_times:
            issues.append(f"PyPI: no upload timestamp for {name}@{version}")
            continue
        published = parse_iso(upload_times[-1])
        if published > cutoff and not has_age_exception(exceptions, "PyPI", name, version):
            issues.append(
                f"PyPI: {name}@{version} uploaded {upload_times[-1]} is newer than {cutoff.isoformat()}"
            )
    print(f"PyPI release-age check: {len(packages)} locked package versions checked")
    return issues


def pip_audit_ignores(exceptions: list[dict[str, Any]]) -> str:
    ids = sorted(
        {
            str(e["id"])
            for e in exceptions
            if e.get("kind") == "vulnerability"
        }
    )
    return " ".join(f"--ignore-vuln {vuln_id}" for vuln_id in ids)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-age-days", type=int, default=DEFAULT_MAX_AGE_DAYS)
    parser.add_argument("--now", help="Override current UTC time (ISO 8601) for testing")
    parser.add_argument(
        "--pip-audit-ignores",
        action="store_true",
        help="Print pip-audit --ignore-vuln flags for active vulnerability exceptions",
    )
    args = parser.parse_args()
    now = parse_iso(args.now) if args.now else datetime.now(UTC)
    exceptions = load_exceptions(now)
    if args.pip_audit_ignores:
        print(pip_audit_ignores(exceptions))
        return 0
    cutoff = now - timedelta(days=args.max_age_days)
    issues = []
    issues.extend(check_npm_ages(exceptions, cutoff))
    issues.extend(check_uv_ages(exceptions, cutoff))
    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 1
    if exceptions:
        print(f"Governance exceptions active: {len(exceptions)} (all unexpired)")
    print("Dependency release-age check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
