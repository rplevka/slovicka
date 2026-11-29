import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const contentFile = process.env.CONTENT_FILE
  ? path.resolve(process.env.CONTENT_FILE)
  : path.join(root, 'public/content/zemedelske-stroje.json');
const assetsRoot = path.join(root, 'public/assets');
const imageManifestFile = path.join(assetsRoot, 'images/images-manifest.json');
const audioManifestFile = path.join(assetsRoot, 'audio/tts-manifest.json');

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

function fileExists(relativeFile) {
  return relativeFile && fs.existsSync(path.join(assetsRoot, relativeFile));
}

const content = readJson(contentFile);
const imageManifest = readJson(imageManifestFile);
const audioManifest = readJson(audioManifestFile);

const images = new Map(
  imageManifest.items.filter((item) => item.file).map((item) => [item.id, item.file]),
);
const audio = new Map(
  audioManifest.items.filter((item) => item.file).map((item) => [item.id, item.file]),
);

const missing = [];
for (const word of content.words) {
  if (!images.has(word.id) || !fileExists(images.get(word.id))) {
    missing.push(`image:${word.id}`);
  }
  for (let index = 1; index <= word.descriptions.length; index += 1) {
    const id = `${word.id}-desc-${index}`;
    if (!audio.has(id) || !fileExists(audio.get(id))) {
      missing.push(`audio:${id}`);
    }
  }
  for (const suffix of ['fact', 'word', 'reveal']) {
    const id = `${word.id}-${suffix}`;
    if (!audio.has(id) || !fileExists(audio.get(id))) {
      missing.push(`audio:${id}`);
    }
  }
}

const introId = `${content.category.id}-intro`;
if (!audio.has(introId) || !fileExists(audio.get(introId))) {
  missing.push(`audio:${introId}`);
}
for (const line of content.ui) {
  const id = `ui-${line.id}`;
  if (!audio.has(id) || !fileExists(audio.get(id))) {
    missing.push(`audio:${id}`);
  }
}

console.log(
  `content check: ${content.words.length} words, ${images.size} images, ${audio.size} audio, ${missing.length} missing`,
);

if (missing.length > 0) {
  console.error(missing.join('\n'));
  process.exit(1);
}
