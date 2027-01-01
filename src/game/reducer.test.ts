import { describe, expect, it } from 'vitest';

import { createInitialState, gameReducer, MAX_ATTEMPTS } from './reducer';
import type { GameMode } from './reducer';
import type { Word } from './types';

const manyWords: Word[] = Array.from({ length: 16 }, (_, index) => ({
  id: `many-${index}`,
  label: `many ${index}`,
  descriptions: [`Popis ${index}.`, `Popis ${index}b.`, `Popis ${index}c.`],
  fact: `Fact ${index}.`,
}));

const oppositeWords: Word[] = Array.from({ length: 8 }, (_, index) => [
  {
    id: `left-${index}`,
    label: `left ${index}`,
    descriptions: [`Popis L${index}.`, `Popis L${index}b.`],
    fact: `Fact L${index}.`,
    oppositeId: `right-${index}`,
  },
  {
    id: `right-${index}`,
    label: `right ${index}`,
    descriptions: [`Popis R${index}.`, `Popis R${index}b.`],
    fact: `Fact R${index}.`,
    oppositeId: `left-${index}`,
  },
]).flat();

function loadState(wordsToLoad: Word[], cardsPerRound = 10) {
  let state = gameReducer(createInitialState(), { type: 'LOAD_WORDS', words: wordsToLoad });
  state = gameReducer(state, { type: 'START' });
  state = gameReducer(state, { type: 'OPEN_CATEGORY' });
  return gameReducer(state, { type: 'BEGIN_ROUND', mode: 'description', cardsPerRound });
}

const words: Word[] = Array.from({ length: 4 }, (_, index) => ({
  id: `word-${index}`,
  label: `word ${index}`,
  descriptions: [
    `Popis ${index}.`,
    `Podrobnější popis ${index}.`,
    `Nejkonkrétnější popis ${index}.`,
  ],
  fact: `Fact ${index}.`,
}));

function beginRound(mode: GameMode = 'description') {
  let state = gameReducer(createInitialState(), { type: 'LOAD_WORDS', words });
  state = gameReducer(state, { type: 'START' });
  state = gameReducer(state, { type: 'OPEN_CATEGORY' });
  return gameReducer(state, { type: 'BEGIN_ROUND', mode });
}

describe('gameReducer', () => {
  it('moves from welcome to menu to intro to playing', () => {
    let state = gameReducer(createInitialState(), { type: 'LOAD_WORDS', words });
    expect(state.phase).toBe('welcome');
    expect(state.words).toHaveLength(4);

    state = gameReducer(state, { type: 'START' });
    expect(state.phase).toBe('menu');

    state = gameReducer(state, { type: 'OPEN_CATEGORY' });
    expect(state.phase).toBe('intro');

    state = gameReducer(state, { type: 'BEGIN_ROUND', mode: 'description' });
    expect(state.phase).toBe('playing');
    expect(state.mode).toBe('description');
    expect(state.board).toHaveLength(4);
    expect(state.order).toHaveLength(4);
    expect(state.activeId).toBe(state.order[0]);
    expect(state.solved).toEqual([]);
    expect(state.outcomes).toEqual([]);
  });

  it('stores the chosen mode and resets it when leaving the intro', () => {
    let state = gameReducer(createInitialState(), { type: 'LOAD_WORDS', words });
    state = gameReducer(state, { type: 'START' });
    state = gameReducer(state, { type: 'OPEN_CATEGORY' });
    expect(state.mode).toBeNull();

    state = gameReducer(state, { type: 'BEGIN_ROUND', mode: 'word' });
    expect(state.mode).toBe('word');
    expect(gameReducer(state, { type: 'RESTART' }).mode).toBe('word');

    state = gameReducer(state, { type: 'GO_MENU' });
    expect(state.mode).toBeNull();
    state = gameReducer(state, { type: 'OPEN_CATEGORY' });
    expect(state.mode).toBeNull();
  });

  it('accepts the active word and advances', () => {
    const state = beginRound();
    const active = state.activeId;
    expect(active).not.toBeNull();

    const correct = gameReducer(state, { type: 'SELECT_WORD', id: active! });
    expect(correct.phase).toBe('correct');
    expect(correct.solved).toContain(active);
    expect(correct.outcomes).toEqual(['correct']);
    expect(correct.feedbackWordId).toBe(active);
    expect(correct.feedbackReason).toBe('praise');

    const next = gameReducer(correct, { type: 'ADVANCE' });
    expect(next.phase).toBe('playing');
    expect(next.orderIndex).toBe(1);
    expect(next.activeId).toBe(state.order[1]);
    expect(next.attempts).toBe(0);
  });

  it('advances the description on every miss and reveals after the third', () => {
    const state = beginRound();
    const active = state.activeId!;
    const wrongIds = state.board.filter((id) => id !== active);

    let current = gameReducer(state, { type: 'SELECT_WORD', id: wrongIds[0] });
    expect(current.phase).toBe('wrong');
    expect(current.attempts).toBe(1);
    expect(current.descriptionIndex).toBe(1);
    expect(current.feedbackReason).toBe('retry');
    expect(current.outcomes).toEqual([]);

    current = gameReducer(current, { type: 'RETRY' });
    expect(current.phase).toBe('playing');
    expect(current.descriptionIndex).toBe(1);

    current = gameReducer(current, { type: 'SELECT_WORD', id: wrongIds[0] });
    expect(current.phase).toBe('wrong');
    expect(current.attempts).toBe(2);
    expect(current.descriptionIndex).toBe(2);

    current = gameReducer(current, { type: 'RETRY' });
    current = gameReducer(current, { type: 'SELECT_WORD', id: wrongIds[1] });
    expect(current.phase).toBe('revealing');
    expect(current.attempts).toBe(MAX_ATTEMPTS);
    expect(current.solved).toContain(active);
    expect(current.outcomes).toEqual(['reveal']);
    expect(current.feedbackWordId).toBe(active);
    expect(current.feedbackReason).toBe('reveal');

    const next = gameReducer(current, { type: 'ADVANCE' });
    expect(next.phase).toBe('playing');
    expect(next.activeId).toBe(state.order[1]);
    expect(next.descriptionIndex).toBe(0);
    expect(next.outcomes).toEqual(['reveal']);
  });

  it('does not advance the clue in word mode', () => {
    const state = beginRound('word');
    const active = state.activeId!;
    const wrongId = state.board.find((id) => id !== active)!;

    let current = gameReducer(state, { type: 'SELECT_WORD', id: wrongId });
    expect(current.phase).toBe('wrong');
    expect(current.mode).toBe('word');
    expect(current.attempts).toBe(1);
    expect(current.descriptionIndex).toBe(0);

    current = gameReducer(current, { type: 'RETRY' });
    current = gameReducer(current, { type: 'SELECT_WORD', id: wrongId });
    expect(current.phase).toBe('wrong');
    expect(current.attempts).toBe(2);
    expect(current.descriptionIndex).toBe(0);
  });

  it('clamps at the last clue for a two-description word', () => {
    const twoClueWords = words.map((word) => ({
      ...word,
      descriptions: word.descriptions.slice(0, 2),
    }));
    let state = gameReducer(createInitialState(), { type: 'LOAD_WORDS', words: twoClueWords });
    state = gameReducer(state, { type: 'START' });
    state = gameReducer(state, { type: 'OPEN_CATEGORY' });
    state = gameReducer(state, { type: 'BEGIN_ROUND', mode: 'description' });
    const active = state.activeId!;
    const wrongId = state.board.find((id) => id !== active)!;

    let current = gameReducer(state, { type: 'SELECT_WORD', id: wrongId });
    expect(current.descriptionIndex).toBe(1);

    current = gameReducer(current, { type: 'RETRY' });
    current = gameReducer(current, { type: 'SELECT_WORD', id: wrongId });
    expect(current.phase).toBe('wrong');
    expect(current.attempts).toBe(2);
    expect(current.descriptionIndex).toBe(1);
  });

  it('picks 10 random cards per round by default and keeps the full pool for restart', () => {
    const state = loadState(manyWords);
    expect(state.words).toHaveLength(10);
    expect(state.board).toHaveLength(10);
    expect(state.order).toHaveLength(10);
    expect(new Set(state.words.map((word) => word.id)).size).toBe(10);
    expect(new Set(state.board)).toEqual(new Set(state.words.map((word) => word.id)));
    expect(new Set(state.order)).toEqual(new Set(state.words.map((word) => word.id)));
    expect(state.pool).toHaveLength(16);
    expect(state.cardsPerRound).toBe(10);

    const restarted = gameReducer(state, { type: 'RESTART' });
    expect(restarted.words).toHaveLength(10);
    expect(restarted.words.every((word) => manyWords.some((all) => all.id === word.id))).toBe(true);
    expect(restarted.cardsPerRound).toBe(10);
    expect(restarted.pool).toHaveLength(16);
  });

  it('honors the configured cards-per-round count', () => {
    for (const count of [8, 10, 12, 16]) {
      const state = loadState(manyWords, count);
      expect(state.words).toHaveLength(count);
      expect(state.board).toHaveLength(count);
      expect(state.order).toHaveLength(count);
      expect(state.cardsPerRound).toBe(count);
    }

    const clamped = loadState(words, 16);
    expect(clamped.words).toHaveLength(4);
    expect(clamped.board).toHaveLength(4);
  });

  it('keeps opposite pairs together in a selected round', () => {
    const state = loadState(oppositeWords, 10);
    expect(state.words).toHaveLength(10);
    for (const word of state.words) {
      const opposite = state.words.find((item) => item.id === word.oppositeId);
      expect(opposite).toBeTruthy();
    }
    expect(state.board).toHaveLength(10);
    expect(state.order).toHaveLength(10);
  });

  it('completes after every word is solved', () => {
    let state = beginRound();
    let guard = 0;

    while (state.phase !== 'complete' && guard < 50) {
      if (state.phase === 'playing') {
        state = gameReducer(state, { type: 'SELECT_WORD', id: state.activeId! });
      } else if (state.phase === 'correct' || state.phase === 'revealing') {
        state = gameReducer(state, { type: 'ADVANCE' });
      } else {
        throw new Error(`Unexpected phase: ${state.phase}`);
      }
      guard += 1;
    }

    expect(state.phase).toBe('complete');
    expect(state.solved).toHaveLength(4);
  });

  it('restarts and returns to the menu cleanly', () => {
    let state = beginRound();
    const active = state.activeId!;
    state = gameReducer(state, { type: 'SELECT_WORD', id: active });

    const restarted = gameReducer(state, { type: 'RESTART' });
    expect(restarted.phase).toBe('playing');
    expect(restarted.solved).toEqual([]);
    expect(restarted.outcomes).toEqual([]);
    expect(restarted.order).toHaveLength(4);
    expect(restarted.orderIndex).toBe(0);

    const menu = gameReducer(restarted, { type: 'GO_MENU' });
    expect(menu.phase).toBe('menu');
    expect(menu.activeId).toBeNull();
    expect(menu.solved).toEqual([]);
    expect(menu.outcomes).toEqual([]);
  });
});
