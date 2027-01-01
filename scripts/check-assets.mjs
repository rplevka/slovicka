import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const topicsFile = path.join(root, 'public/content/topics.json');
const assetsRoot = path.join(root, 'public/assets');
const imageManifestFile = path.join(assetsRoot, 'images/images-manifest.json');
const audioManifestFile = path.join(assetsRoot, 'audio/tts-manifest.json');
const SUPPORTED_CONTENT_VERSION = 4;
const MIN_DESCRIPTIONS = 2;
const MAX_DESCRIPTIONS = 3;

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

function fileExists(relativeFile) {
  return relativeFile && fs.existsSync(path.join(assetsRoot, relativeFile));
}

const topics = readJson(topicsFile).topics;
const contentFiles = topics.map((topic) => path.join(root, 'public', topic.content));
const imageManifest = readJson(imageManifestFile);
const audioManifest = readJson(audioManifestFile);

const images = new Map(
  imageManifest.items.filter((item) => item.file).map((item) => [item.id, item.file]),
);
const audio = new Map(audioManifest.items.map((item) => [item.id, item]));

const problems = [];
const expectedAudioText = new Map();
const expectedImages = new Set();
const imageFileOwners = new Map();
const imageIds = new Set();
const perTopic = [];
let totalWords = 0;

for (const topic of topics) {
  if (!topic.sampleImage) {
    problems.push(`topic-sample-image:${topic.id}`);
  } else if (!images.has(topic.sampleImage)) {
    problems.push(`topic-sample-image-missing:${topic.id}:${topic.sampleImage}`);
  }
}

for (const item of imageManifest.items) {
  if (imageIds.has(item.id)) {
    problems.push(`image-duplicate-id:${item.id}`);
  }
  imageIds.add(item.id);
  if (!item.file) continue;
  const base = path.basename(item.file, path.extname(item.file));
  if (base !== item.id) {
    problems.push(`image-file-mismatch:${item.id}:${item.file}`);
  }
  if (imageFileOwners.has(item.file)) {
    problems.push(`image-duplicate-file:${item.id}:${imageFileOwners.get(item.file)}`);
  }
  imageFileOwners.set(item.file, item.id);
  const imageFile = path.join(assetsRoot, item.file);
  if (item.hash && fs.existsSync(imageFile)) {
    const hash = crypto.createHash('sha256').update(fs.readFileSync(imageFile)).digest('hex');
    if (hash !== item.hash) {
      problems.push(`image-hash-mismatch:${item.id}`);
    }
  }
}

function addExpectedAudio(id, text) {
  const existing = expectedAudioText.get(id);
  if (existing !== undefined && existing !== text) {
    problems.push(`audio-text-conflict:${id}`);
  }
  expectedAudioText.set(id, text);
}

for (const file of contentFiles) {
  const content = readJson(file);
  const topicName = content.category.name || content.category.id;
  let uiCount = 0;

  if (content.version !== SUPPORTED_CONTENT_VERSION) {
    problems.push(`content:${content.category.id}:version:${content.version}`);
  }
  if (
    typeof content.revealTemplate !== 'string' ||
    !content.revealTemplate.includes('{{label}}')
  ) {
    problems.push(`content:${content.category.id}:revealTemplate`);
  }
  if (
    typeof content.correctTemplate !== 'string' ||
    !content.correctTemplate.includes('{{label}}')
  ) {
    problems.push(`content:${content.category.id}:correctTemplate`);
  }

  const wordIds = new Set(content.words.map((item) => item.id));
  for (const word of content.words) {
    const label = typeof word.label === 'string' ? word.label.trim() : '';
    const lemma = typeof word.lemma === 'string' ? word.lemma.trim() : '';
    if (!label) {
      problems.push(`content:${word.id}:label`);
    }
    if (word.oppositeId !== undefined) {
      if (
        typeof word.oppositeId !== 'string' ||
        word.oppositeId === word.id ||
        !wordIds.has(word.oppositeId)
      ) {
        problems.push(`content:${word.id}:oppositeId`);
      } else {
        const opposite = content.words.find((item) => item.id === word.oppositeId);
        if (opposite?.oppositeId !== word.id) {
          problems.push(`content:${word.id}:oppositeId-asymmetric`);
        }
      }
    }
    if (typeof word.prompt !== 'string' || !word.prompt.trim()) {
      problems.push(`content:${word.id}:prompt`);
    } else {
      addExpectedAudio(`${word.id}-prompt`, word.prompt);
    }
    if (word.promptVariants !== undefined) {
      if (!Array.isArray(word.promptVariants) || word.promptVariants.length === 0) {
        problems.push(`content:${word.id}:promptVariants`);
      } else {
        const seenVariants = new Set([
          typeof word.prompt === 'string' ? word.prompt.trim() : '',
        ]);
        word.promptVariants.forEach((variant, index) => {
          const id = `${word.id}-prompt-${index + 2}`;
          if (typeof variant !== 'string' || !variant.trim()) {
            problems.push(`content:${id}:empty`);
            return;
          }
          const normalized = variant.trim();
          if (seenVariants.has(normalized)) {
            problems.push(`content:${id}:duplicate`);
            return;
          }
          seenVariants.add(normalized);
          addExpectedAudio(id, variant);
        });
      }
    }
    expectedImages.add(word.id);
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
        } else if (
          lemma &&
          text.toLocaleLowerCase('cs').includes(lemma.toLocaleLowerCase('cs'))
        ) {
          problems.push(`content:${id}:spoiler-lemma`);
        }
        addExpectedAudio(id, text);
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
    if (hasFact) {
      addExpectedAudio(`${word.id}-fact`, word.fact);
    }
    addExpectedAudio(
      `${word.id}-correct`,
      typeof word.correct === 'string'
        ? word.correct
        : content.correctTemplate.replaceAll('{{label}}', label),
    );
    addExpectedAudio(
      `${word.id}-reveal`,
      typeof word.reveal === 'string'
        ? word.reveal
        : content.revealTemplate.replaceAll('{{label}}', label),
    );
  }

  addExpectedAudio(`${content.category.id}-intro`, content.category.intro);
  for (const line of content.ui) {
    const id = `ui-${line.id}`;
    if (typeof line.text !== 'string' || !line.text.trim()) {
      problems.push(`content:${id}:empty`);
    }
    addExpectedAudio(id, line.text);
    uiCount += 1;
  }

  totalWords += content.words.length;
  perTopic.push(`${topicName}: ${content.words.length} words, ${uiCount} UI`);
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
for (const id of images.keys()) {
  if (!expectedImages.has(id)) {
    problems.push(`image-extra:${id}`);
  }
}

console.log(
  `content check: ${contentFiles.length} topic(s), ${totalWords} words, ${images.size} images, ${audio.size} audio, ${problems.length} problem(s)`,
);
if (perTopic.length > 0) {
  console.log(perTopic.join(' · '));
}

if (problems.length > 0) {
  console.error(problems.join('\n'));
  process.exit(1);
}
