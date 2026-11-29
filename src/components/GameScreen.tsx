import type { GameContent, Word } from '../game/types';
import type { GameState } from '../game/reducer';
import { MuteButton } from './MuteButton';

interface GameScreenProps {
  content: GameContent;
  state: GameState;
  onSelect: (id: string) => void;
  onReplay: () => void;
  onQuit: () => void;
  muted: boolean;
  onToggleMute: () => void;
}

export function GameScreen({
  content,
  state,
  onSelect,
  onReplay,
  onQuit,
  muted,
  onToggleMute,
}: GameScreenProps) {
  const wordById = new Map<string, Word>(state.words.map((word) => [word.id, word]));
  const activeWord = state.activeId ? wordById.get(state.activeId) : undefined;
  const wrongWord = state.feedbackWordId
    ? wordById.get(state.feedbackWordId)
    : undefined;
  const boardWords = state.board
    .map((id) => wordById.get(id))
    .filter((word): word is Word => Boolean(word));

  const feedback = feedbackText(state, activeWord, wrongWord);
  const hint = state.hint === 'fact' && activeWord ? `Nápověda: ${activeWord.fact}` : '';

  return (
    <div className="game">
      <div className="topbar">
        <button
          type="button"
          className="icon-button"
          onClick={onQuit}
          aria-label="Domů"
          disabled={state.phase !== 'playing'}
        >
          ←
        </button>
        <div
          className="progress"
          aria-label={`${state.solved.length} z ${state.words.length} slov`}
        >
          {state.words.map((word, index) => (
            <span
              key={word.id}
              className={`dot ${index < state.solved.length ? 'is-filled' : ''}`}
            />
          ))}
        </div>
        <MuteButton muted={muted} onToggle={onToggleMute} />
      </div>

      <div className="prompt-panel">
        <div className="prompt-row">
          <span className="prompt-word">{activeWord?.label ?? ''}</span>
          <button
            type="button"
            className="replay-button"
            onClick={onReplay}
            aria-label="Přehrát slovo"
            title="Přehrát slovo"
          >
            🔊
          </button>
        </div>
        <p className={`hint ${hint ? 'is-visible' : ''}`} aria-live="polite">
          {hint || ' '}
        </p>
      </div>

      <div className={`board ${state.phase !== 'playing' ? 'is-locked' : ''}`}>
        {boardWords.map((word) => {
          const isSolved = state.solved.includes(word.id);
          const isCorrect = state.phase === 'correct' && state.feedbackWordId === word.id;
          const isWrong = state.phase === 'wrong' && state.feedbackWordId === word.id;
          const isReveal = state.phase === 'revealing' && state.feedbackWordId === word.id;
          const classes = [
            'card',
            isSolved ? 'is-solved' : '',
            isCorrect ? 'is-correct' : '',
            isWrong ? 'is-wrong' : '',
            isReveal ? 'is-reveal' : '',
          ]
            .filter(Boolean)
            .join(' ');

          return (
            <button
              key={word.id}
              type="button"
              className={classes}
              onClick={() => onSelect(word.id)}
              disabled={state.phase !== 'playing' || isSolved}
              aria-label={word.label}
            >
              {content.images[word.id] ? (
                <img src={content.images[word.id]} alt="" draggable={false} />
              ) : (
                <span className="card-fallback" aria-hidden="true">
                  {word.placeholderIcon ?? '?'}
                </span>
              )}
            </button>
          );
        })}
      </div>

      <p className="feedback" aria-live="polite">
        {feedback || ' '}
      </p>
    </div>
  );
}

function feedbackText(
  state: GameState,
  activeWord?: Word,
  wrongWord?: Word,
): string {
  switch (state.phase) {
    case 'correct':
      return 'Výborně!';
    case 'wrong':
      if (state.feedbackReason === 'try-another') {
        return activeWord
          ? `Zkus jiný obrázek. Kde je ${activeWord.label}?`
          : 'Zkus jiný obrázek.';
      }
      if (state.hint === 'fact') return 'Zkus to znovu.';
      return wrongWord && activeWord
        ? `To je ${wrongWord.label}. Kde je ${activeWord.label}?`
        : 'Zkus to znovu.';
    case 'revealing':
      return activeWord ? `To je ono. Tady je ${activeWord.label}.` : 'To je ono.';
    default:
      return '';
  }
}
