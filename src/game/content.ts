import type { AssetManifest, ContentFile, GameContent, TopicSummary } from './types';

const BASE = import.meta.env.BASE_URL;
const TOPICS_URL = `${BASE}content/topics.json`;
const IMAGE_MANIFEST_URL = `${BASE}assets/images/images-manifest.json`;
const AUDIO_MANIFEST_URL = `${BASE}assets/audio/tts-manifest.json`;
const SUPPORTED_CONTENT_VERSION = 4;

function assetUrl(file: string, version?: string | null): string {
  const query = version ? `?v=${encodeURIComponent(version)}` : '';
  return `${BASE}assets/${file}${query}`;
}

export function assertSupportedContent(content: ContentFile): void {
  if (content.version !== SUPPORTED_CONTENT_VERSION) {
    throw new Error(
      `Nepodporovaná verze obsahu ${content.version}; očekává se ${SUPPORTED_CONTENT_VERSION}.`,
    );
  }
  const wordIds = new Set(content.words.map((word) => word.id));
  for (const word of content.words) {
    if (typeof word.prompt !== 'string' || !word.prompt.trim()) {
      throw new Error(`Slovo ${word.id} nemá slovní zadání.`);
    }
    if (word.promptVariants !== undefined) {
      if (!Array.isArray(word.promptVariants) || word.promptVariants.length === 0) {
        throw new Error(`Slovo ${word.id} má neplatné varianty zadání.`);
      }
      const seen = new Set([word.prompt.trim()]);
      for (const variant of word.promptVariants) {
        if (typeof variant !== 'string' || !variant.trim()) {
          throw new Error(`Slovo ${word.id} má prázdnou variantu zadání.`);
        }
        const normalized = variant.trim();
        if (seen.has(normalized)) {
          throw new Error(`Slovo ${word.id} má duplicitní variantu zadání.`);
        }
        seen.add(normalized);
      }
    }
    if (word.oppositeId !== undefined) {
      if (!wordIds.has(word.oppositeId) || word.oppositeId === word.id) {
        throw new Error(`Slovo ${word.id} má neplatný protiklad ${word.oppositeId}.`);
      }
      const opposite = content.words.find((item) => item.id === word.oppositeId);
      if (opposite?.oppositeId !== word.id) {
        throw new Error(`Protiklad slova ${word.id} není vzájemný.`);
      }
    }
    if (
      !Array.isArray(word.descriptions) ||
      word.descriptions.length < 2 ||
      word.descriptions.length > 3
    ) {
      throw new Error(`Slovo ${word.id} nemá 2 až 3 popisy.`);
    }
    if (typeof word.lemma === 'string' && word.lemma.trim()) {
      const lemma = word.lemma.toLocaleLowerCase('cs');
      if (
        word.descriptions.some((description) =>
          description.toLocaleLowerCase('cs').includes(lemma),
        )
      ) {
        throw new Error(`Popis slova ${word.id} prozrazuje lemma ${word.lemma}.`);
      }
    }
  }
}

async function fetchJson<T>(url: string): Promise<T> {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Nepodařilo se načíst ${url} (${response.status}).`);
  }
  return (await response.json()) as T;
}

export async function loadTopics(): Promise<TopicSummary[]> {
  const [data, images] = await Promise.all([
    fetchJson<{ topics: TopicSummary[] }>(TOPICS_URL),
    fetchJson<AssetManifest>(IMAGE_MANIFEST_URL),
  ]);
  if (!Array.isArray(data.topics) || data.topics.length === 0) {
    throw new Error('Seznam témat je prázdný.');
  }
  const imageById = new Map(
    images.items.filter((item) => item.file).map((item) => [item.id, item]),
  );
  const imageVersion = images.generatedAt ?? undefined;
  return data.topics.map((topic) => {
    if (!topic.sampleImage) return topic;
    const item = imageById.get(topic.sampleImage);
    if (!item?.file) {
      throw new Error(`Chybí ukázkový obrázek pro téma ${topic.id}.`);
    }
    return { ...topic, image: assetUrl(item.file, item.hash ?? imageVersion) };
  });
}

export async function loadGameContent(topic: TopicSummary): Promise<GameContent> {
  const [content, images, audio] = await Promise.all([
    fetchJson<ContentFile>(`${BASE}${topic.content}`),
    fetchJson<AssetManifest>(IMAGE_MANIFEST_URL),
    fetchJson<AssetManifest>(AUDIO_MANIFEST_URL),
  ]);

  assertSupportedContent(content);

  const imageMap: Record<string, string> = {};
  const imageVersion = images.generatedAt ?? undefined;
  const imageFileOwners = new Map<string, string>();
  for (const item of images.items) {
    if (!item.file) continue;
    if (imageFileOwners.has(item.file)) {
      throw new Error(
        `Stejný obrázek je přiřazen slovům ${imageFileOwners.get(item.file)} a ${item.id}.`,
      );
    }
    imageFileOwners.set(item.file, item.id);
    imageMap[item.id] = assetUrl(item.file, item.hash ?? imageVersion);
  }
  for (const word of content.words) {
    if (!imageMap[word.id]) {
      throw new Error(`Chybí obrázek pro slovo ${word.id}.`);
    }
  }

  const audioMap: Record<string, string> = {};
  const audioVersion = audio.generatedAt ?? undefined;
  for (const item of audio.items) {
    if (item.file) audioMap[item.id] = assetUrl(item.file, audioVersion ?? item.hash);
  }

  const sliceParam = new URLSearchParams(window.location.search).get('words');
  const words = sliceParam === '8' ? content.words.slice(0, 8) : content.words;

  return {
    category: { ...content.category, hint: topic.hint, icon: topic.icon },
    revealTemplate: content.revealTemplate,
    correctTemplate: content.correctTemplate ?? 'To je {{label}}.',
    words,
    ui: Object.fromEntries(content.ui.map((line) => [line.id, line.text])),
    images: imageMap,
    audio: audioMap,
  };
}
