import type { GameState } from './reducer';
import type { GameContent } from './types';

export function activePromptUrls(state: GameState, content: GameContent): string[] {
  if (!state.activeId) return [];
  const activeWord = state.words.find((word) => word.id === state.activeId);
  if (!activeWord) return [];

  if (state.mode === 'word') {
    const url = content.audio[`${activeWord.id}-prompt`];
    return url ? [url] : [];
  }

  const clueWord = activeWord.oppositeId
    ? state.words.find((word) => word.id === activeWord.oppositeId)
    : activeWord;
  const descriptionUrl = clueWord
    ? content.audio[`${clueWord.id}-desc-${state.descriptionIndex + 1}`]
    : undefined;
  if (!descriptionUrl) return [];

  if (activeWord.oppositeId) {
    const instruction = content.audio['ui-opposite'];
    return instruction ? [instruction, descriptionUrl] : [descriptionUrl];
  }
  return [descriptionUrl];
}
