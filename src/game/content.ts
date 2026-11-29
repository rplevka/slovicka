import type { AssetManifest, ContentFile, GameContent } from './types';

const BASE = import.meta.env.BASE_URL;
const CONTENT_URL = `${BASE}content/zemedelske-stroje.json`;
const IMAGE_MANIFEST_URL = `${BASE}assets/images/images-manifest.json`;
const AUDIO_MANIFEST_URL = `${BASE}assets/audio/tts-manifest.json`;
const SUPPORTED_CONTENT_VERSION = 2;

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
  for (const word of content.words) {
    if (
      !Array.isArray(word.descriptions) ||
      word.descriptions.length < 2 ||
      word.descriptions.length > 3
    ) {
      throw new Error(`Slovo ${word.id} nemá 2 až 3 popisy.`);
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

export async function loadGameContent(): Promise<GameContent> {
  const [content, images, audio] = await Promise.all([
    fetchJson<ContentFile>(CONTENT_URL),
    fetchJson<AssetManifest>(IMAGE_MANIFEST_URL),
    fetchJson<AssetManifest>(AUDIO_MANIFEST_URL),
  ]);

  assertSupportedContent(content);

  const imageMap: Record<string, string> = {};
  const imageVersion = images.generatedAt ?? undefined;
  for (const item of images.items) {
    if (item.file) imageMap[item.id] = assetUrl(item.file, imageVersion ?? item.hash);
  }

  const audioMap: Record<string, string> = {};
  const audioVersion = audio.generatedAt ?? undefined;
  for (const item of audio.items) {
    if (item.file) audioMap[item.id] = assetUrl(item.file, audioVersion ?? item.hash);
  }

  const sliceParam = new URLSearchParams(window.location.search).get('words');
  const words = sliceParam === '8' ? content.words.slice(0, 8) : content.words;

  return {
    category: content.category,
    words,
    ui: Object.fromEntries(content.ui.map((line) => [line.id, line.text])),
    images: imageMap,
    audio: audioMap,
  };
}
