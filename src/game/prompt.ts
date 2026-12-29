import type { GameState } from './reducer';
import type { GameContent, Word } from './types';

export const OPPOSITE_INSTRUCTION_IDS = ['opposite', 'opposite-2', 'opposite-3'] as const;

export interface PromptVariant {
  text: string;
  audioId: string;
}

export interface OppositeInstruction extends PromptVariant {
  key: string;
}

export function wordPromptVariants(word: Word): PromptVariant[] {
  if (!word.prompt) return [];
  return [word.prompt, ...(word.promptVariants ?? [])].map((text, index) => ({
    text,
    audioId: index === 0 ? `${word.id}-prompt` : `${word.id}-prompt-${index + 1}`,
  }));
}

export function selectWordPrompt(
  word: Word | undefined,
  orderIndex: number,
): PromptVariant | undefined {
  if (!word) return undefined;
  const variants = wordPromptVariants(word);
  if (variants.length === 0) return undefined;
  return variants[orderIndex % variants.length];
}

export function selectOppositeInstruction(
  content: GameContent,
  orderIndex: number,
): OppositeInstruction | undefined {
  const available: Array<{ key: string; text: string }> = [];
  for (const key of OPPOSITE_INSTRUCTION_IDS) {
    const text = content.ui[key];
    if (typeof text === 'string' && text.trim()) {
      available.push({ key, text });
    }
  }
  if (available.length === 0) return undefined;
  const chosen = available[orderIndex % available.length];
  return {
    key: chosen.key,
    text: chosen.text,
    audioId: `ui-${chosen.key}`,
  };
}

export function activePromptUrls(state: GameState, content: GameContent): string[] {
  if (!state.activeId) return [];
  const activeWord = state.words.find((word) => word.id === state.activeId);
  if (!activeWord) return [];

  if (state.mode === 'word') {
    const variant = selectWordPrompt(activeWord, state.orderIndex);
    const url = variant
      ? (content.audio[variant.audioId] ?? content.audio[`${activeWord.id}-prompt`])
      : content.audio[`${activeWord.id}-prompt`];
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
    const instruction = selectOppositeInstruction(content, state.orderIndex);
    const instructionUrl = instruction
      ? (content.audio[instruction.audioId] ?? content.audio['ui-opposite'])
      : content.audio['ui-opposite'];
    return instructionUrl ? [instructionUrl, descriptionUrl] : [descriptionUrl];
  }
  return [descriptionUrl];
}
