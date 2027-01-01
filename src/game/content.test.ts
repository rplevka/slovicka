// @vitest-environment jsdom

import { afterEach, describe, expect, it, vi } from 'vitest';

import { assertSupportedContent, loadGameContent, loadTopics } from './content';
import type { AssetManifest, ContentFile } from './types';

function makeContent(overrides: Partial<ContentFile> = {}): ContentFile {
  return {
    version: 4,
    category: {
      id: 'zemedelske-stroje',
      name: 'Zemědělské stroje',
      intro: 'Najdeme stroje, které pomáhají na poli.',
    },
    revealTemplate: 'To je ono. Tady je {{label}}.',
    words: [
      {
        id: 'traktor',
        label: 'traktor',
        prompt: 'Kde je traktor?',
        descriptions: ['Je to velký stroj.', 'Má velká kola.'],
        fact: 'Traktor tahá pluh.',
      },
    ],
    ui: [],
    ...overrides,
  };
}

function jsonResponse(data: unknown) {
  return {
    ok: true,
    json: async () => data,
  } as Response;
}

afterEach(() => {
  vi.unstubAllGlobals();
  window.history.replaceState(null, '', '/');
});

describe('assertSupportedContent', () => {
  it('accepts the current content version and two or three descriptions', () => {
    expect(() => assertSupportedContent(makeContent())).not.toThrow();
  });

  it('rejects an old content version', () => {
    expect(() => assertSupportedContent(makeContent({ version: 3 }))).toThrow(
      /Nepodporovaná verze obsahu/,
    );
  });

  it('rejects a word without enough descriptions', () => {
    const content = makeContent();
    content.words[0].descriptions = ['Jen jeden popis.'];
    expect(() => assertSupportedContent(content)).toThrow(/2 až 3 popisy/);
  });

  it('rejects a word without a word-mode prompt', () => {
    const content = makeContent();
    delete content.words[0].prompt;
    expect(() => assertSupportedContent(content)).toThrow(/nemá slovní zadání/);
  });

  it('validates optional word prompt variants', () => {
    const content = makeContent();
    content.words[0].promptVariants = ['Kde je traktor?'];
    expect(() => assertSupportedContent(content)).toThrow(/duplicitní variantu/);
    content.words[0].promptVariants = [''];
    expect(() => assertSupportedContent(content)).toThrow(/prázdnou variantu/);
    content.words[0].promptVariants = [];
    expect(() => assertSupportedContent(content)).toThrow(/neplatné varianty/);
    content.words[0].promptVariants = ['Který obrázek je traktor?', 'Ukaž traktor.'];
    expect(() => assertSupportedContent(content)).not.toThrow();
  });

  it('rejects a description that contains the lemma', () => {
    const content = makeContent();
    content.words[0].label = 'velký slon';
    content.words[0].lemma = 'velký';
    content.words[0].prompt = 'Kde je velký slon?';
    content.words[0].descriptions = ['Je to velký tvor.', 'Má rád vodu.'];
    expect(() => assertSupportedContent(content)).toThrow(/prozrazuje lemma/);
  });

  it('requires opposite pairs to be reciprocal', () => {
    const content = makeContent();
    content.words[0].oppositeId = 'pes';
    content.words.push({
      id: 'pes',
      label: 'pes',
      prompt: 'Najdi protiklad k traktoru.',
      descriptions: ['Je to zvíře.', 'Má ocas.'],
      fact: 'Pes štěká.',
      oppositeId: 'traktor',
    });
    expect(() => assertSupportedContent(content)).not.toThrow();

    content.words[1].oppositeId = undefined;
    expect(() => assertSupportedContent(content)).toThrow(/není vzájemný/);
  });
});

describe('loadTopics', () => {
  it('resolves topic card sample images from the image manifest', async () => {
    const topics = {
      topics: [
        {
          id: 'zemedelske-stroje',
          name: 'Farma',
          hint: 'Stroje, zvířata a místa na farmě.',
          icon: '🚜',
          sampleImage: 'traktor',
          content: 'content/zemedelske-stroje.json',
        },
      ],
    };
    const images: AssetManifest = {
      items: [
        {
          id: 'traktor',
          file: 'images/zemedelske-stroje/traktor.webp',
          hash: 'traktor-hash',
        },
      ],
    };
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValueOnce(jsonResponse(topics))
        .mockResolvedValueOnce(jsonResponse(images)),
    );

    const loaded = await loadTopics();

    expect(loaded[0].image).toBe(
      '/assets/images/zemedelske-stroje/traktor.webp?v=traktor-hash',
    );
  });
});

describe('loadGameContent', () => {
  it('cache-busts image and audio URLs from the manifest generation time', async () => {
    const content = makeContent();
    const images: AssetManifest = {
      generatedAt: '2026-11-29T20:00:00.000Z',
      items: [
        {
          id: 'traktor',
          file: 'images/zemedelske-stroje/traktor.svg',
          hash: 'image-hash',
        },
      ],
    };
    const audio: AssetManifest = {
      generatedAt: '2026-11-29T20:05:00.000Z',
      items: [
        {
          id: 'traktor-desc-1',
          file: 'audio/zemedelske-stroje/traktor-desc-1.mp3',
          hash: 'audio-hash',
        },
      ],
    };
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(jsonResponse(content))
      .mockResolvedValueOnce(jsonResponse(images))
      .mockResolvedValueOnce(jsonResponse(audio));
    vi.stubGlobal('fetch', fetchMock);

    const loaded = await loadGameContent({
      id: 'zemedelske-stroje',
      name: 'Farma',
      hint: 'Stroje, zvířata a místa na farmě.',
      icon: '🚜',
      content: 'content/zemedelske-stroje.json',
    });

    expect(loaded.images.traktor).toBe(
      '/assets/images/zemedelske-stroje/traktor.svg?v=image-hash',
    );
    expect(loaded.audio['traktor-desc-1']).toBe(
      '/assets/audio/zemedelske-stroje/traktor-desc-1.mp3?v=2026-11-29T20%3A05%3A00.000Z',
    );
  });

  it('rejects duplicate image files and missing card images', async () => {
    const content = makeContent();
    const images: AssetManifest = {
      items: [
        { id: 'traktor', file: 'images/zemedelske-stroje/traktor.webp', hash: 'a' },
        { id: 'kopec', file: 'images/zemedelske-stroje/traktor.webp', hash: 'a' },
      ],
    };
    const audio: AssetManifest = { items: [] };
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValueOnce(jsonResponse(content))
        .mockResolvedValueOnce(jsonResponse(images))
        .mockResolvedValueOnce(jsonResponse(audio)),
    );
    const topic = {
      id: 'zemedelske-stroje',
      name: 'Farma',
      hint: 'Stroje, zvířata a místa na farmě.',
      icon: '🚜',
      content: 'content/zemedelske-stroje.json',
    };
    await expect(loadGameContent(topic)).rejects.toThrow(/Stejný obrázek/);

    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValueOnce(jsonResponse(content))
        .mockResolvedValueOnce(jsonResponse({ items: [] }))
        .mockResolvedValueOnce(jsonResponse(audio)),
    );
    await expect(loadGameContent(topic)).rejects.toThrow(/Chybí obrázek/);
  });
});
