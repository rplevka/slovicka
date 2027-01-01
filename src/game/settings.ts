export const CARDS_PER_ROUND_OPTIONS = [8, 10, 12, 16] as const;

export interface GameSettings {
  cardsPerRound: number;
  hideSolved: boolean;
  keepSolvedColor: boolean;
}

export const DEFAULT_SETTINGS: GameSettings = {
  cardsPerRound: 10,
  hideSolved: false,
  keepSolvedColor: false,
};

const STORAGE_KEY = 'slovicka-settings';

export function normalizeSettings(value: unknown): GameSettings {
  const raw = typeof value === 'object' && value !== null ? (value as Record<string, unknown>) : {};
  const cardsPerRound =
    typeof raw.cardsPerRound === 'number' &&
    (CARDS_PER_ROUND_OPTIONS as readonly number[]).includes(raw.cardsPerRound)
      ? raw.cardsPerRound
      : DEFAULT_SETTINGS.cardsPerRound;
  return {
    cardsPerRound,
    hideSolved: typeof raw.hideSolved === 'boolean' ? raw.hideSolved : DEFAULT_SETTINGS.hideSolved,
    keepSolvedColor:
      typeof raw.keepSolvedColor === 'boolean'
        ? raw.keepSolvedColor
        : DEFAULT_SETTINGS.keepSolvedColor,
  };
}

export function loadSettings(): GameSettings {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return { ...DEFAULT_SETTINGS };
    return normalizeSettings(JSON.parse(raw));
  } catch {
    return { ...DEFAULT_SETTINGS };
  }
}

export function saveSettings(settings: GameSettings): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
  } catch {
    // Storage can be unavailable in private mode; the settings still work for this session.
  }
}
