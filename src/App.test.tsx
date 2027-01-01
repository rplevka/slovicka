// @vitest-environment jsdom

import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { App } from './App';
import { audio } from './game/audio';

vi.mock('./game/content', () => {
  const words = [
    {
      id: 'word-0',
      label: 'word 0',
      prompt: 'Kde je word 0?',
      descriptions: ['Popis 0.', 'Popis 0b.'],
      fact: 'Fact 0.',
    },
    {
      id: 'word-1',
      label: 'word 1',
      prompt: 'Kde je word 1?',
      descriptions: ['Popis 1.', 'Popis 1b.'],
      fact: 'Fact 1.',
    },
    {
      id: 'word-2',
      label: 'word 2',
      prompt: 'Kde je word 2?',
      descriptions: ['Popis 2.', 'Popis 2b.'],
      fact: 'Fact 2.',
    },
    {
      id: 'word-3',
      label: 'word 3',
      prompt: 'Kde je word 3?',
      descriptions: ['Popis 3.', 'Popis 3b.'],
      fact: 'Fact 3.',
    },
  ];

  const audioUrls: Record<string, string> = {};
  for (const word of words) {
    word.descriptions.forEach((_, index) => {
      audioUrls[`${word.id}-desc-${index + 1}`] = `${word.id}-desc-${index + 1}.mp3`;
    });
    audioUrls[`${word.id}-prompt`] = `${word.id}-prompt.mp3`;
    audioUrls[`${word.id}-fact`] = `${word.id}-fact.mp3`;
    audioUrls[`${word.id}-correct`] = `${word.id}-correct.mp3`;
    audioUrls[`${word.id}-reveal`] = `${word.id}-reveal.mp3`;
  }
  for (let index = 1; index <= 5; index += 1) {
    audioUrls[`ui-praise-${index}`] = `ui-praise-${index}.mp3`;
  }
  for (let index = 1; index <= 4; index += 1) {
    audioUrls[`ui-retry-${index}`] = `ui-retry-${index}.mp3`;
  }
  for (let index = 1; index <= 5; index += 1) {
    audioUrls[`ui-next-${index}`] = `ui-next-${index}.mp3`;
  }

  return {
    loadTopics: vi.fn().mockResolvedValue([
      {
        id: 'zemedelske-stroje',
        name: 'Zemědělské stroje',
        hint: 'Stroje, které pomáhají na poli.',
        icon: '🚜',
        sampleImage: 'word-0',
        image: '/assets/images/zemedelske-stroje/word-0.webp?v=sample',
        content: 'content/zemedelske-stroje.json',
      },
    ]),
    loadGameContent: vi.fn().mockResolvedValue({
      category: {
        id: 'zemedelske-stroje',
        name: 'Zemědělské stroje',
        intro: 'Najdeme stroje, které pomáhají na poli.',
      },
      revealTemplate: 'Ne, hledali jsme jiný obrázek. Tady je {{label}}.',
      correctTemplate: 'To je {{label}}.',
      words,
      ui: {},
      images: {},
      audio: audioUrls,
    }),
  };
});

vi.mock('./game/audio', () => ({
  audio: {
    setMuted: vi.fn(),
    play: vi.fn().mockResolvedValue(undefined),
    sequence: vi.fn().mockResolvedValue(undefined),
    stop: vi.fn(),
  },
}));

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
  localStorage.clear();
});

async function openIntro() {
  render(<App />);

  expect(await screen.findByText('Slovíčka')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: 'Začít' }));

  expect(screen.getByText('Vyber si téma')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: /Zemědělské stroje/ }));

  expect(screen.getByRole('button', { name: /Podle slova/ })).toBeTruthy();
}

async function startGame(mode: 'word' | 'description' = 'description') {
  await openIntro();
  fireEvent.click(
    screen.getByRole('button', {
      name: mode === 'word' ? /Podle slova/ : /Podle popisu/,
    }),
  );

  await screen.findByText(mode === 'word' ? /^word \d$/ : /^Popis \d/);
}

function targetIndex(): number {
  const text = screen.getByText(/^Popis \d/).textContent ?? '';
  return Number(text.match(/^Popis (\d)/)?.[1]);
}

function wordTargetIndex(): number {
  const text = screen.getByText(/^word \d$/).textContent ?? '';
  return Number(text.match(/^word (\d)$/)?.[1]);
}

function cardFor(id: string): HTMLElement {
  const card = document.querySelector<HTMLElement>(`[data-word-id="${id}"]`);
  if (!card) throw new Error(`Card ${id} not found`);
  return card;
}

function playedUrls(): string[] {
  return vi
    .mocked(audio.sequence)
    .mock.calls.flatMap(([urls]) => urls)
    .map((url) => String(url));
}

describe('App', () => {
  it('offers word and description modes on the category intro', async () => {
    await openIntro();

    expect(screen.getByRole('button', { name: /Podle slova/ })).toBeTruthy();
    expect(screen.getByRole('button', { name: /Podle popisu/ })).toBeTruthy();
    expect(screen.queryByRole('button', { name: 'Hrát' })).toBeNull();
  });

  it('opens settings before the game, keeps solved cards visible by default, and persists changes', async () => {
    await openIntro();

    fireEvent.click(screen.getByRole('button', { name: /Nastavení/ }));
    expect(screen.getByRole('dialog', { name: 'Nastavení' })).toBeTruthy();
    expect(
      screen.getByRole('button', { name: '10 kartiček' }).getAttribute('aria-pressed'),
    ).toBe('true');
    expect(
      (screen.getByRole('checkbox', { name: /Skrýt vyluštěné kartičky/ }) as HTMLInputElement)
        .checked,
    ).toBe(false);

    fireEvent.click(screen.getByRole('button', { name: '12 kartiček' }));
    fireEvent.click(screen.getByRole('checkbox', { name: /Skrýt vyluštěné kartičky/ }));
    fireEvent.click(screen.getByRole('button', { name: 'Hotovo' }));

    expect(JSON.parse(localStorage.getItem('slovicka-settings') ?? '{}')).toEqual({
      cardsPerRound: 12,
      hideSolved: true,
      keepSolvedColor: false,
    });

    fireEvent.click(screen.getByRole('button', { name: /Podle popisu/ }));
    await screen.findByText(/^Popis \d/);
    const index = targetIndex();
    fireEvent.click(cardFor(`word-${index}`));

    await screen.findByText(`Výborně! To je word ${index}.`);
    const solvedCard = cardFor(`word-${index}`);
    expect(solvedCard.querySelector('.card-label')?.textContent).toBe(`WORD ${index}`);
    expect(solvedCard.classList.contains('is-solved')).toBe(true);
    expect(solvedCard.classList.contains('is-leaving')).toBe(false);
    await waitFor(
      () => expect(cardFor(`word-${index}`).classList.contains('is-leaving')).toBe(true),
      { timeout: 3000 },
    );
    expect(cardFor(`word-${index}`).querySelector('.card-label')?.textContent).toBe(
      `WORD ${index}`,
    );
    await waitFor(
      () => expect(document.querySelector(`[data-word-id="word-${index}"]`)).toBeNull(),
      { timeout: 1500 },
    );
  });

  it('keeps a revealed solved card visible through feedback and fades it on the next term', async () => {
    await openIntro();
    fireEvent.click(screen.getByRole('button', { name: /Nastavení/ }));
    fireEvent.click(screen.getByRole('checkbox', { name: /Skrýt vyluštěné kartičky/ }));
    fireEvent.click(screen.getByRole('button', { name: 'Hotovo' }));

    fireEvent.click(screen.getByRole('button', { name: /Podle popisu/ }));
    await screen.findByText(/^Popis \d/);
    const index = targetIndex();
    const wrongIds = ['word-0', 'word-1', 'word-2', 'word-3'].filter(
      (id) => id !== `word-${index}`,
    );

    for (const id of wrongIds.slice(0, 2)) {
      fireEvent.click(cardFor(id));
      await waitFor(() =>
        expect(
          (screen.getByRole('button', { name: 'Přehrát popis' }) as HTMLButtonElement).disabled,
        ).toBe(false),
      );
    }

    fireEvent.click(cardFor(wrongIds[2]));
    await screen.findByText(`Ne, hledali jsme jiný obrázek. Tady je word ${index}.`);
    const revealedCard = cardFor(`word-${index}`);
    expect(revealedCard.classList.contains('is-reveal')).toBe(true);
    expect(revealedCard.querySelector('.card-label')?.textContent).toBe(`WORD ${index}`);

    await waitFor(
      () => expect(cardFor(`word-${index}`).classList.contains('is-leaving')).toBe(true),
      { timeout: 3000 },
    );
    await waitFor(
      () => expect(document.querySelector(`[data-word-id="word-${index}"]`)).toBeNull(),
      { timeout: 1500 },
    );
  });

  it('keeps solved cards in full color when the second toggle is enabled', async () => {
    await openIntro();
    fireEvent.click(screen.getByRole('button', { name: /Nastavení/ }));
    fireEvent.click(
      screen.getByRole('checkbox', { name: /Nechat vyluštěné kartičky barevné/ }),
    );
    fireEvent.click(screen.getByRole('button', { name: 'Hotovo' }));

    fireEvent.click(screen.getByRole('button', { name: /Podle popisu/ }));
    await screen.findByText(/^Popis \d/);
    const index = targetIndex();
    const card = cardFor(`word-${index}`);
    fireEvent.click(card);

    await screen.findByText(`Výborně! To je word ${index}.`);
    expect(document.querySelector(`[data-word-id="word-${index}"]`)).toBe(card);
    expect(card.classList.contains('is-keep-color')).toBe(true);
    expect(card.querySelector('.card-label')?.textContent).toBe(`WORD ${index}`);
  });

  it('renders topic cards with sample images instead of emojis', async () => {
    render(<App />);

    expect(await screen.findByText('Slovíčka')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Začít' }));

    const card = screen.getByRole('button', { name: /Zemědělské stroje/ });
    const image = card.querySelector('img');
    expect(image?.getAttribute('src')).toBe('/assets/images/zemedelske-stroje/word-0.webp?v=sample');
    expect(card.textContent).not.toContain('🚜');
  });

  it('walks from welcome to the board with neutral card labels', async () => {
    await startGame();

    const cards = screen.getAllByRole('button', { name: /Obrázek/ });
    expect(cards).toHaveLength(4);
    expect(screen.queryByRole('button', { name: 'word 0' })).toBeNull();
    expect(screen.getByLabelText('0 z 4 slov')).toBeTruthy();
  });

  it('shows and plays the target word in word mode', async () => {
    await startGame('word');
    const index = wordTargetIndex();

    expect(screen.getByText(`word ${index}`)).toBeTruthy();
    await waitFor(() => expect(playedUrls()).toContain(`word-${index}-prompt.mp3`));
  });

  it('plays the target fact as a hint only after the second word-mode miss', async () => {
    await startGame('word');
    const index = wordTargetIndex();
    const wrongIds = ['word-0', 'word-1', 'word-2', 'word-3'].filter(
      (id) => id !== `word-${index}`,
    );

    fireEvent.click(cardFor(wrongIds[0]));
    await waitFor(() => expect(playedUrls().some((url) => url.startsWith('ui-retry-'))).toBe(true));
    expect(playedUrls().some((url) => url.endsWith('-fact.mp3'))).toBe(false);
    await waitFor(() =>
      expect(
        (screen.getByRole('button', { name: 'Přehrát slovo' }) as HTMLButtonElement)
          .disabled,
      ).toBe(false),
    );

    fireEvent.click(cardFor(wrongIds[1]));
    await waitFor(() => expect(playedUrls()).toContain(`word-${index}-fact.mp3`));
    expect(screen.getByText(`word ${index}`)).toBeTruthy();
    expect(playedUrls()).not.toContain(`word-${wrongIds[0]}-fact.mp3`);
    expect(playedUrls()).not.toContain(`word-${wrongIds[1]}-fact.mp3`);
  });

  it('plays praise, the target word, its fact, and a next-round phrase after a correct answer', async () => {
    await startGame();
    const index = targetIndex();

    fireEvent.click(cardFor(`word-${index}`));

    expect(await screen.findByText(`Výborně! To je word ${index}.`)).toBeTruthy();
    await waitFor(() => expect(playedUrls()).toContain(`word-${index}-correct.mp3`));
    const urls = playedUrls();
    expect(urls.some((url) => url.startsWith('ui-praise-'))).toBe(true);
    expect(urls).toContain(`word-${index}-fact.mp3`);
    expect(urls.some((url) => url.startsWith('ui-next-'))).toBe(true);
  });

  it('reveals the solved word in caps on its card', async () => {
    await startGame();
    const index = targetIndex();
    const card = cardFor(`word-${index}`);
    expect(card.querySelector('.card-label')).toBeNull();

    fireEvent.click(card);

    await screen.findByText(`Výborně! To je word ${index}.`);
    expect(card.classList.contains('is-solved')).toBe(true);
    expect(card.querySelector('.card-label')?.textContent).toBe(`WORD ${index}`);
    expect(card.getAttribute('aria-label')).toBe(`word ${index}`);
  });

  it('shows a correction and marks the progress dot red after the third miss', async () => {
    await startGame();
    const index = targetIndex();
    const wrongIds = ['word-0', 'word-1', 'word-2', 'word-3']
      .map((id, wordIndex) => ({ id, wordIndex }))
      .filter(({ wordIndex }) => wordIndex !== index)
      .map(({ id }) => id);

    for (const id of wrongIds.slice(0, 2)) {
      fireEvent.click(cardFor(id));
      await waitFor(() =>
        expect(
          (screen.getByRole('button', { name: 'Přehrát popis' }) as HTMLButtonElement).disabled,
        ).toBe(false),
      );
    }

    fireEvent.click(cardFor(wrongIds[2]));

    expect(
      await screen.findByText(`Ne, hledali jsme jiný obrázek. Tady je word ${index}.`),
    ).toBeTruthy();
    const dots = document.querySelectorAll('.dot');
    expect(dots[0].classList.contains('is-missed')).toBe(true);
    expect(dots[0].classList.contains('is-filled')).toBe(false);
    await waitFor(() => expect(playedUrls()).toContain(`word-${index}-reveal.mp3`));
  });

  it('advances the clue on a miss and never plays the wrong card name', async () => {
    await startGame();
    const index = targetIndex();
    const wrongIndex = (index + 1) % 4;

    fireEvent.click(cardFor(`word-${wrongIndex}`));

    expect(await screen.findByText(`Popis ${index}b.`)).toBeTruthy();
    await waitFor(() => expect(playedUrls().some((url) => url.startsWith('ui-retry-'))).toBe(true));
    const urls = playedUrls();
    expect(urls).not.toContain(`word-${wrongIndex}-correct.mp3`);
    expect(urls.some((url) => url.endsWith('-fact.mp3'))).toBe(false);
  });
});
