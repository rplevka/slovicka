import { describe, expect, it } from 'vitest';

import {
  activePromptUrls,
  selectOppositeInstruction,
  selectWordPrompt,
} from './prompt';
import { createInitialState } from './reducer';
import type { GameMode, GameState } from './reducer';
import type { GameContent, Word } from './types';

const words: Word[] = [
  {
    id: 'vesely',
    label: 'veselý kluk',
    prompt: 'Najdi protiklad ke smutnému chlapci.',
    promptVariants: [
      'Který obrázek je opakem smutného chlapce?',
      'Ukaž mi opačný obrázek ke smutnému chlapci.',
      'Co je protikladem smutného chlapce?',
    ],
    descriptions: ['Veselý popis 1.', 'Veselý popis 2.'],
    fact: 'Veselý kluk se směje.',
    oppositeId: 'smutny',
  },
  {
    id: 'smutny',
    label: 'smutný kluk',
    prompt: 'Najdi protiklad k veselému chlapci.',
    promptVariants: [
      'Který obrázek je opakem veselého chlapce?',
      'Ukaž mi opačný obrázek k veselému chlapci.',
      'Co je protikladem veselého chlapce?',
    ],
    descriptions: ['Smutný popis 1.', 'Smutný popis 2.'],
    fact: 'Smutný kluk potřebuje pohladit.',
    oppositeId: 'vesely',
  },
];

const content: GameContent = {
  category: { id: 'protiklady', name: 'Protiklady', intro: 'Protiklady!' },
  words,
  ui: {
    opposite: 'Najdi protiklad.',
    'opposite-2': 'Najdi opak.',
    'opposite-3': 'Ukaž opačný obrázek.',
  },
  images: {},
  audio: {
    'vesely-prompt': 'vesely-prompt.mp3',
    'vesely-prompt-2': 'vesely-prompt-2.mp3',
    'vesely-prompt-3': 'vesely-prompt-3.mp3',
    'vesely-prompt-4': 'vesely-prompt-4.mp3',
    'smutny-prompt': 'smutny-prompt.mp3',
    'smutny-prompt-2': 'smutny-prompt-2.mp3',
    'smutny-prompt-3': 'smutny-prompt-3.mp3',
    'smutny-prompt-4': 'smutny-prompt-4.mp3',
    'vesely-desc-1': 'vesely-desc-1.mp3',
    'vesely-desc-2': 'vesely-desc-2.mp3',
    'smutny-desc-1': 'smutny-desc-1.mp3',
    'smutny-desc-2': 'smutny-desc-2.mp3',
    'ui-opposite': 'opposite.mp3',
    'ui-opposite-2': 'opposite-2.mp3',
    'ui-opposite-3': 'opposite-3.mp3',
  },
};

function makeState(
  mode: GameMode,
  activeId: string,
  descriptionIndex = 0,
  orderIndex = 0,
): GameState {
  return {
    ...createInitialState(words),
    phase: 'playing',
    mode,
    activeId,
    descriptionIndex,
    orderIndex,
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

  it('cycles opposite word prompt variants by round position', () => {
    expect(activePromptUrls(makeState('word', 'vesely', 0, 1), content)).toEqual([
      'vesely-prompt-2.mp3',
    ]);
    expect(activePromptUrls(makeState('word', 'vesely', 0, 2), content)).toEqual([
      'vesely-prompt-3.mp3',
    ]);
    expect(activePromptUrls(makeState('word', 'vesely', 0, 3), content)).toEqual([
      'vesely-prompt-4.mp3',
    ]);
    expect(activePromptUrls(makeState('word', 'vesely', 0, 4), content)).toEqual([
      'vesely-prompt.mp3',
    ]);
  });

  it('cycles description instructions by round position without changing the clue', () => {
    expect(activePromptUrls(makeState('description', 'vesely', 0, 1), content)).toEqual([
      'opposite-2.mp3',
      'smutny-desc-1.mp3',
    ]);
    expect(activePromptUrls(makeState('description', 'vesely', 0, 2), content)).toEqual([
      'opposite-3.mp3',
      'smutny-desc-1.mp3',
    ]);
    expect(activePromptUrls(makeState('description', 'vesely', 0, 3), content)).toEqual([
      'opposite.mp3',
      'smutny-desc-1.mp3',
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

describe('prompt variant selection', () => {
  it('returns matching text and audio id for the selected word prompt', () => {
    expect(selectWordPrompt(words[0], 0)).toEqual({
      text: 'Najdi protiklad ke smutnému chlapci.',
      audioId: 'vesely-prompt',
    });
    expect(selectWordPrompt(words[0], 1)).toEqual({
      text: 'Který obrázek je opakem smutného chlapce?',
      audioId: 'vesely-prompt-2',
    });
    expect(selectWordPrompt(words[0], 3)).toEqual({
      text: 'Co je protikladem smutného chlapce?',
      audioId: 'vesely-prompt-4',
    });
  });

  it('returns matching text and audio id for the selected opposite instruction', () => {
    expect(selectOppositeInstruction(content, 0)).toEqual({
      key: 'opposite',
      text: 'Najdi protiklad.',
      audioId: 'ui-opposite',
    });
    expect(selectOppositeInstruction(content, 1)).toEqual({
      key: 'opposite-2',
      text: 'Najdi opak.',
      audioId: 'ui-opposite-2',
    });
    expect(selectOppositeInstruction(content, 2)).toEqual({
      key: 'opposite-3',
      text: 'Ukaž opačný obrázek.',
      audioId: 'ui-opposite-3',
    });
  });
});
