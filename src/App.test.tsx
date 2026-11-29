// @vitest-environment jsdom

import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { App } from './App';

vi.mock('./game/content', () => ({
  loadGameContent: vi.fn().mockResolvedValue({
    category: {
      id: 'zemedelske-stroje',
      name: 'Zemědělské stroje',
      intro: 'Najdeme stroje, které pomáhají na poli.',
    },
    words: [
      { id: 'word-0', label: 'word 0', prompt: 'Kde je word 0?', fact: 'Fact 0.' },
      { id: 'word-1', label: 'word 1', prompt: 'Kde je word 1?', fact: 'Fact 1.' },
      { id: 'word-2', label: 'word 2', prompt: 'Kde je word 2?', fact: 'Fact 2.' },
      { id: 'word-3', label: 'word 3', prompt: 'Kde je word 3?', fact: 'Fact 3.' },
    ],
    ui: {},
    images: {},
    audio: {},
  }),
}));

vi.mock('./game/audio', () => ({
  audio: {
    setMuted: vi.fn(),
    play: vi.fn().mockResolvedValue(undefined),
    sequence: vi.fn().mockResolvedValue(undefined),
    stop: vi.fn(),
  },
}));

afterEach(cleanup);

describe('App', () => {
  it('walks from welcome to the board', async () => {
    render(<App />);

    expect(await screen.findByText('Slovíčka')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Začít' }));

    expect(screen.getByText('Vyber si téma')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /Zemědělské stroje/ }));

    expect(screen.getByText('Hrát')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Hrát' }));

    const cards = screen.getAllByRole('button', { name: /word/ });
    expect(cards).toHaveLength(4);
    expect(screen.getByLabelText('0 z 4 slov')).toBeTruthy();
  });
});
