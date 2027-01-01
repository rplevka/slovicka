// @vitest-environment jsdom

import { afterEach, describe, expect, it } from 'vitest';

import { DEFAULT_SETTINGS, loadSettings, normalizeSettings, saveSettings } from './settings';

afterEach(() => {
  localStorage.clear();
});

describe('game settings', () => {
  it('defaults to 10 cards per round with greying enabled and hiding disabled', () => {
    expect(DEFAULT_SETTINGS).toEqual({
      cardsPerRound: 10,
      hideSolved: false,
      keepSolvedColor: false,
    });
    expect(loadSettings()).toEqual(DEFAULT_SETTINGS);
  });

  it('normalizes invalid stored values back to defaults', () => {
    expect(
      normalizeSettings({
        cardsPerRound: 7,
        hideSolved: 'yes',
        keepSolvedColor: 1,
      }),
    ).toEqual(DEFAULT_SETTINGS);
    expect(
      normalizeSettings({
        cardsPerRound: 12,
        hideSolved: true,
        keepSolvedColor: true,
      }),
    ).toEqual({
      cardsPerRound: 12,
      hideSolved: true,
      keepSolvedColor: true,
    });
  });

  it('round-trips settings through localStorage', () => {
    saveSettings({ cardsPerRound: 16, hideSolved: true, keepSolvedColor: true });
    expect(loadSettings()).toEqual({
      cardsPerRound: 16,
      hideSolved: true,
      keepSolvedColor: true,
    });
  });

  it('handles malformed local storage safely', () => {
    localStorage.setItem('slovicka-settings', '{broken');
    expect(loadSettings()).toEqual(DEFAULT_SETTINGS);
  });
});
