import { DEFAULT_SETTINGS } from './settings';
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
  pool: Word[];
  words: Word[];
  cardsPerRound: number;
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
  | { type: 'BEGIN_ROUND'; mode: GameMode; cardsPerRound?: number }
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
    pool: words,
    words,
    cardsPerRound: DEFAULT_SETTINGS.cardsPerRound,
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
      return beginRound(state, action.mode, action.cardsPerRound);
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
      return beginRound(state, state.mode ?? 'description', state.cardsPerRound);
    case 'GO_MENU':
      return {
        ...state,
        phase: 'menu',
        mode: null,
        words: state.pool,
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

function selectRoundWords(pool: Word[], cardsPerRound: number): Word[] {
  if (pool.length === 0) return [];
  const count = Math.max(1, Math.min(cardsPerRound, pool.length));
  const hasOpposites = pool.some((word) => word.oppositeId);
  if (!hasOpposites) return shuffle(pool).slice(0, count);

  const byId = new Map(pool.map((word) => [word.id, word]));
  const pairs: Array<[Word, Word]> = [];
  const used = new Set<string>();
  for (const word of pool) {
    if (used.has(word.id)) continue;
    const opposite = word.oppositeId ? byId.get(word.oppositeId) : undefined;
    if (opposite && opposite.oppositeId === word.id) {
      pairs.push([word, opposite]);
      used.add(word.id);
      used.add(opposite.id);
    } else {
      used.add(word.id);
    }
  }
  const pairCount = Math.min(Math.floor(count / 2), pairs.length);
  return shuffle(pairs)
    .slice(0, pairCount)
    .flat();
}

function beginRound(
  state: GameState,
  mode: GameMode,
  cardsPerRound = state.cardsPerRound,
): GameState {
  const pool = state.pool.length > 0 ? state.pool : state.words;
  const selected = selectRoundWords(pool, cardsPerRound);
  if (selected.length === 0) return state;
  const ids = selected.map((word) => word.id);
  const board = shuffle(ids);
  const order = shuffle(ids);
  return {
    ...state,
    phase: 'playing',
    mode,
    words: selected,
    cardsPerRound,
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
