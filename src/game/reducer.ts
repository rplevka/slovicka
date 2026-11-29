import { shuffle } from './shuffle';
import type { Word } from './types';

export type Phase =
  | 'welcome'
  | 'menu'
  | 'intro'
  | 'playing'
  | 'correct'
  | 'wrong'
  | 'revealing'
  | 'complete';

export type FeedbackReason = 'praise' | 'retry' | 'try-another' | 'reveal';

export interface GameState {
  phase: Phase;
  words: Word[];
  board: string[];
  order: string[];
  orderIndex: number;
  activeId: string | null;
  solved: string[];
  attempts: number;
  lastWrongId: string | null;
  feedbackWordId: string | null;
  feedbackReason: FeedbackReason | null;
  hint: 'none' | 'fact';
}

export type GameAction =
  | { type: 'LOAD_WORDS'; words: Word[] }
  | { type: 'START' }
  | { type: 'OPEN_CATEGORY' }
  | { type: 'BEGIN_ROUND' }
  | { type: 'SELECT_WORD'; id: string }
  | { type: 'ADVANCE' }
  | { type: 'RETRY' }
  | { type: 'RESTART' }
  | { type: 'GO_MENU' };

export const MAX_ATTEMPTS = 3;

export function createInitialState(words: Word[] = []): GameState {
  return {
    phase: 'welcome',
    words,
    board: [],
    order: [],
    orderIndex: 0,
    activeId: null,
    solved: [],
    attempts: 0,
    lastWrongId: null,
    feedbackWordId: null,
    feedbackReason: null,
    hint: 'none',
  };
}

export function gameReducer(state: GameState, action: GameAction): GameState {
  switch (action.type) {
    case 'LOAD_WORDS':
      return createInitialState(action.words);
    case 'START':
      return { ...state, phase: 'menu' };
    case 'OPEN_CATEGORY':
      return { ...state, phase: 'intro' };
    case 'BEGIN_ROUND':
      return beginRound(state);
    case 'SELECT_WORD':
      return selectWord(state, action.id);
    case 'ADVANCE':
      return advance(state);
    case 'RETRY':
      return {
        ...state,
        phase: 'playing',
        feedbackWordId: null,
        feedbackReason: null,
        hint: 'none',
      };
    case 'RESTART':
      return beginRound(state);
    case 'GO_MENU':
      return {
        ...state,
        phase: 'menu',
        board: [],
        order: [],
        orderIndex: 0,
        activeId: null,
        solved: [],
        attempts: 0,
        lastWrongId: null,
        feedbackWordId: null,
        feedbackReason: null,
        hint: 'none',
      };
    default:
      return state;
  }
}

function beginRound(state: GameState): GameState {
  if (state.words.length === 0) return state;
  const ids = state.words.map((word) => word.id);
  const board = shuffle(ids);
  const order = shuffle(ids);
  return {
    ...state,
    phase: 'playing',
    board,
    order,
    orderIndex: 0,
    activeId: order[0],
    solved: [],
    attempts: 0,
    lastWrongId: null,
    feedbackWordId: null,
    feedbackReason: null,
    hint: 'none',
  };
}

function selectWord(state: GameState, id: string): GameState {
  if (state.phase !== 'playing' || !state.activeId) return state;
  if (state.solved.includes(id)) return state;

  if (id === state.activeId) {
    return {
      ...state,
      phase: 'correct',
      solved: [...state.solved, state.activeId],
      feedbackWordId: state.activeId,
      feedbackReason: 'praise',
      hint: 'none',
    };
  }

  const repeated = state.lastWrongId === id;
  const attempts = repeated ? state.attempts : state.attempts + 1;

  if (attempts >= MAX_ATTEMPTS) {
    return {
      ...state,
      phase: 'revealing',
      solved: [...state.solved, state.activeId],
      attempts,
      lastWrongId: id,
      feedbackWordId: state.activeId,
      feedbackReason: 'reveal',
      hint: 'fact',
    };
  }

  return {
    ...state,
    phase: 'wrong',
    attempts,
    lastWrongId: id,
    feedbackWordId: id,
    feedbackReason: repeated ? 'try-another' : 'retry',
    hint: attempts === 2 ? 'fact' : 'none',
  };
}

function advance(state: GameState): GameState {
  if (state.phase !== 'correct' && state.phase !== 'revealing') return state;

  const nextIndex = state.orderIndex + 1;
  if (nextIndex >= state.order.length) {
    return {
      ...state,
      phase: 'complete',
      activeId: null,
      feedbackWordId: null,
      feedbackReason: null,
      hint: 'none',
    };
  }

  return {
    ...state,
    phase: 'playing',
    orderIndex: nextIndex,
    activeId: state.order[nextIndex],
    attempts: 0,
    lastWrongId: null,
    feedbackWordId: null,
    feedbackReason: null,
    hint: 'none',
  };
}
