import { describe, expect, it } from 'vitest';

import { activePromptUrls } from './prompt';
import { createInitialState } from './reducer';
import type { GameMode, GameState } from './reducer';
import type { GameContent, Word } from './types';

const words: Word[] = [
  {
    id: 'vesely',
    label: 'veselý kluk',
    prompt: 'Najdi protiklad ke smutnému chlapci.',
    descriptions: ['Veselý popis 1.', 'Veselý popis 2.'],
    fact: 'Veselý kluk se směje.',
    oppositeId: 'smutny',
  },
  {
    id: 'smutny',
    label: 'smutný kluk',
    prompt: 'Najdi protiklad k veselému chlapci.',
    descriptions: ['Smutný popis 1.', 'Smutný popis 2.'],
    fact: 'Smutný kluk potřebuje pohladit.',
    oppositeId: 'vesely',
  },
];

const content: GameContent = {
  category: { id: 'protiklady', name: 'Protiklady', intro: 'Protiklady!' },
  words,
  ui: { opposite: 'Najdi protiklad.' },
  images: {},
  audio: {
    'vesely-prompt': 'vesely-prompt.mp3',
    'smutny-prompt': 'smutny-prompt.mp3',
    'vesely-desc-1': 'vesely-desc-1.mp3',
    'vesely-desc-2': 'vesely-desc-2.mp3',
    'smutny-desc-1': 'smutny-desc-1.mp3',
    'smutny-desc-2': 'smutny-desc-2.mp3',
    'ui-opposite': 'opposite.mp3',
  },
};

function makeState(
  mode: GameMode,
  activeId: string,
  descriptionIndex = 0,
): GameState {
  return {
    ...createInitialState(words),
    phase: 'playing',
    mode,
    activeId,
    descriptionIndex,
    board: words.map((word) => word.id),
    order: words.map((word) => word.id),
  };
}

describe('activePromptUrls', () => {
  it('uses the opposite word descriptions with the instruction in description mode', () => {
    expect(activePromptUrls(makeState('description', 'vesely'), content)).toEqual([
      'opposite.mp3',
      'smutny-desc-1.mp3',
    ]);
    expect(activePromptUrls(makeState('description', 'vesely', 1), content)).toEqual([
      'opposite.mp3',
      'smutny-desc-2.mp3',
    ]);
  });

  it('uses the answer prompt in opposite word mode', () => {
    expect(activePromptUrls(makeState('word', 'vesely'), content)).toEqual([
      'vesely-prompt.mp3',
    ]);
  });

  it('keeps the normal prompt behavior for words without an opposite', () => {
    const normal: Word = {
      id: 'traktor',
      label: 'traktor',
      prompt: 'Kde je traktor?',
      descriptions: ['Popis 1.', 'Popis 2.'],
      fact: 'Traktor tahá pluh.',
    };
    const normalContent: GameContent = {
      ...content,
      words: [normal],
      audio: { 'traktor-prompt': 'traktor-prompt.mp3', 'traktor-desc-1': 'traktor-desc-1.mp3' },
    };
    const base = makeState('word', 'traktor');
    const state: GameState = { ...base, words: [normal], board: ['traktor'], order: ['traktor'] };
    expect(activePromptUrls(state, normalContent)).toEqual(['traktor-prompt.mp3']);
    expect(activePromptUrls({ ...state, mode: 'description' }, normalContent)).toEqual([
      'traktor-desc-1.mp3',
    ]);
  });
});
