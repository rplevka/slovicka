import type { AssetManifest, ContentFile, GameContent } from './types';

const BASE = import.meta.env.BASE_URL;
const CONTENT_URL = `${BASE}content/zemedelske-stroje.json`;
const IMAGE_MANIFEST_URL = `${BASE}assets/images/images-manifest.json`;
const AUDIO_MANIFEST_URL = `${BASE}assets/audio/tts-manifest.json`;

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

  const imageMap: Record<string, string> = {};
  for (const item of images.items) {
    if (item.file) imageMap[item.id] = `${BASE}assets/${item.file}`;
  }

  const audioMap: Record<string, string> = {};
  for (const item of audio.items) {
    if (item.file) audioMap[item.id] = `${BASE}assets/${item.file}`;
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
