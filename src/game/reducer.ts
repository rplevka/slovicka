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

export type FeedbackReason = 'praise' | 'retry' | 'reveal';
export type Outcome = 'correct' | 'reveal';
export type GameMode = 'word' | 'description';

export interface GameState {
  phase: Phase;
  mode: GameMode | null;
  words: Word[];
  board: string[];
  order: string[];
  orderIndex: number;
  activeId: string | null;
  solved: string[];
  outcomes: Outcome[];
  attempts: number;
  descriptionIndex: number;
  feedbackWordId: string | null;
  feedbackReason: FeedbackReason | null;
}

export type GameAction =
  | { type: 'LOAD_WORDS'; words: Word[] }
  | { type: 'START' }
  | { type: 'OPEN_CATEGORY' }
  | { type: 'BEGIN_ROUND'; mode: GameMode }
  | { type: 'SELECT_WORD'; id: string }
  | { type: 'ADVANCE' }
  | { type: 'RETRY' }
  | { type: 'RESTART' }
  | { type: 'GO_MENU' };

export const MAX_ATTEMPTS = 3;

export function createInitialState(words: Word[] = []): GameState {
  return {
    phase: 'welcome',
    mode: null,
    words,
    board: [],
    order: [],
    orderIndex: 0,
    activeId: null,
    solved: [],
    outcomes: [],
    attempts: 0,
    descriptionIndex: 0,
    feedbackWordId: null,
    feedbackReason: null,
  };
}

export function gameReducer(state: GameState, action: GameAction): GameState {
  switch (action.type) {
    case 'LOAD_WORDS':
      return createInitialState(action.words);
    case 'START':
      return { ...state, phase: 'menu' };
    case 'OPEN_CATEGORY':
      return { ...state, phase: 'intro', mode: null };
    case 'BEGIN_ROUND':
      return beginRound(state, action.mode);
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
      };
    case 'RESTART':
      return beginRound(state, state.mode ?? 'description');
    case 'GO_MENU':
      return {
        ...state,
        phase: 'menu',
        mode: null,
        board: [],
        order: [],
        orderIndex: 0,
        activeId: null,
        solved: [],
        outcomes: [],
        attempts: 0,
        descriptionIndex: 0,
        feedbackWordId: null,
        feedbackReason: null,
      };
    default:
      return state;
  }
}

function beginRound(state: GameState, mode: GameMode): GameState {
  if (state.words.length === 0) return state;
  const ids = state.words.map((word) => word.id);
  const board = shuffle(ids);
  const order = shuffle(ids);
  return {
    ...state,
    phase: 'playing',
    mode,
    board,
    order,
    orderIndex: 0,
    activeId: order[0],
    solved: [],
    outcomes: [],
    attempts: 0,
    descriptionIndex: 0,
    feedbackWordId: null,
    feedbackReason: null,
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
      outcomes: [...state.outcomes, 'correct'],
      feedbackWordId: state.activeId,
      feedbackReason: 'praise',
    };
  }

  const activeWord = state.words.find((word) => word.id === state.activeId);
  const maxDescriptionIndex = Math.max(0, (activeWord?.descriptions.length ?? 1) - 1);
  const attempts = state.attempts + 1;
  const descriptionIndex =
    state.mode === 'description'
      ? Math.min(state.descriptionIndex + 1, maxDescriptionIndex)
      : 0;

  if (attempts >= MAX_ATTEMPTS) {
    return {
      ...state,
      phase: 'revealing',
      solved: [...state.solved, state.activeId],
      outcomes: [...state.outcomes, 'reveal'],
      attempts,
      descriptionIndex,
      feedbackWordId: state.activeId,
      feedbackReason: 'reveal',
    };
  }

  return {
    ...state,
    phase: 'wrong',
    attempts,
    descriptionIndex,
    feedbackWordId: id,
    feedbackReason: 'retry',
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
      descriptionIndex: 0,
      feedbackWordId: null,
      feedbackReason: null,
    };
  }

  return {
    ...state,
    phase: 'playing',
    orderIndex: nextIndex,
    activeId: state.order[nextIndex],
    attempts: 0,
    descriptionIndex: 0,
    feedbackWordId: null,
    feedbackReason: null,
  };
}
