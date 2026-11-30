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
const SUPPORTED_CONTENT_VERSION = 3;
const MIN_DESCRIPTIONS = 2;
const MAX_DESCRIPTIONS = 3;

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
const audio = new Map(audioManifest.items.map((item) => [item.id, item]));

const problems = [];
const expectedAudioText = new Map();

if (content.version !== SUPPORTED_CONTENT_VERSION) {
  problems.push(`content:version:${content.version}`);
}
if (
  typeof content.revealTemplate !== 'string' ||
  !content.revealTemplate.includes('{{label}}')
) {
  problems.push('content:revealTemplate');
}

for (const word of content.words) {
  const label = typeof word.label === 'string' ? word.label.trim() : '';
  if (!label) {
    problems.push(`content:${word.id}:label`);
  }
  if (!images.has(word.id) || !fileExists(images.get(word.id))) {
    problems.push(`image:${word.id}`);
  }

  if (
    !Array.isArray(word.descriptions) ||
    word.descriptions.length < MIN_DESCRIPTIONS ||
    word.descriptions.length > MAX_DESCRIPTIONS
  ) {
    problems.push(`content:${word.id}:descriptions`);
  } else {
    word.descriptions.forEach((text, index) => {
      const id = `${word.id}-desc-${index + 1}`;
      if (typeof text !== 'string' || !text.trim()) {
        problems.push(`content:${id}:empty`);
      } else if (
        label &&
        text.toLocaleLowerCase('cs').includes(label.toLocaleLowerCase('cs'))
      ) {
        problems.push(`content:${id}:spoiler`);
      }
      expectedAudioText.set(id, text);
    });
  }

  const hasFact = typeof word.fact === 'string' && word.fact.trim().length > 0;
  if (word.fact !== undefined && !hasFact) {
    problems.push(`content:${word.id}:fact`);
  }
  if (
    word.correct !== undefined &&
    (typeof word.correct !== 'string' || !word.correct.trim())
  ) {
    problems.push(`content:${word.id}:correct`);
  }
  if (
    word.reveal !== undefined &&
    (typeof word.reveal !== 'string' || !word.reveal.trim())
  ) {
    problems.push(`content:${word.id}:reveal`);
  }
  const correctTemplate =
    typeof content.correctTemplate === 'string'
      ? content.correctTemplate
      : 'To je {{label}}.';
  if (hasFact) {
    expectedAudioText.set(`${word.id}-fact`, word.fact);
  }
  expectedAudioText.set(
    `${word.id}-correct`,
    typeof word.correct === 'string'
      ? word.correct
      : correctTemplate.replaceAll('{{label}}', label),
  );
  if (typeof content.revealTemplate === 'string') {
    expectedAudioText.set(
      `${word.id}-reveal`,
      typeof word.reveal === 'string'
        ? word.reveal
        : content.revealTemplate.replaceAll('{{label}}', label),
    );
  }
}

const introId = `${content.category.id}-intro`;
expectedAudioText.set(introId, content.category.intro);
for (const line of content.ui) {
  const id = `ui-${line.id}`;
  if (typeof line.text !== 'string' || !line.text.trim()) {
    problems.push(`content:${id}:empty`);
  }
  expectedAudioText.set(id, line.text);
}

for (const [id, text] of expectedAudioText) {
  const item = audio.get(id);
  if (!item || !item.file) {
    problems.push(`audio:${id}`);
    continue;
  }
  if (!fileExists(item.file)) {
    problems.push(`audio-file:${id}`);
  }
  if (item.text !== text) {
    problems.push(`audio-text:${id}`);
  }
}
for (const id of audio.keys()) {
  if (!expectedAudioText.has(id)) {
    problems.push(`audio-extra:${id}`);
  }
}

console.log(
  `content check: ${content.words.length} words, ${images.size} images, ${audio.size} audio, ${problems.length} problem(s)`,
);

if (problems.length > 0) {
  console.error(problems.join('\n'));
  process.exit(1);
}
