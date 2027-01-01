import { useEffect, useRef, useState } from 'react';

import type { GameSettings } from '../game/settings';
import type { GameContent, Word } from '../game/types';

import type { GameState } from '../game/reducer';
import { selectOppositeInstruction, selectWordPrompt } from '../game/prompt';
import { MuteButton } from './MuteButton';

const CARD_FADE_MS = 320;

type FeedbackSnapshot = {
  phase: GameState['phase'];
  wordId: string | null;
};

function isFeedbackPhase(phase: GameState['phase']): boolean {
  return phase === 'correct' || phase === 'revealing';
}

interface GameScreenProps {
  content: GameContent;
  state: GameState;
  settings: GameSettings;
  onSelect: (id: string) => void;
  onReplay: () => void;
  onQuit: () => void;
  muted: boolean;
  onToggleMute: () => void;
}

export function GameScreen({
  content,
  state,
  settings,
  onSelect,
  onReplay,
  onQuit,
  muted,
  onToggleMute,
}: GameScreenProps) {
  const wordById = new Map<string, Word>(state.words.map((word) => [word.id, word]));
  const activeWord = state.activeId ? wordById.get(state.activeId) : undefined;
  const [leavingWordId, setLeavingWordId] = useState<string | null>(null);
  const previousFeedback = useRef<FeedbackSnapshot>({
    phase: state.phase,
    wordId: state.feedbackWordId,
  });
  const fadeTimer = useRef<number | null>(null);

  const previous = previousFeedback.current;
  const justFinishedFeedback =
    isFeedbackPhase(previous.phase) &&
    previous.wordId !== null &&
    (state.phase === 'playing' || state.phase === 'complete');
  const fadingWordId = justFinishedFeedback ? previous.wordId : leavingWordId;

  useEffect(() => {
    const prev = previousFeedback.current;
    previousFeedback.current = { phase: state.phase, wordId: state.feedbackWordId };
    const endedFeedback =
      isFeedbackPhase(prev.phase) &&
      prev.wordId !== null &&
      (state.phase === 'playing' || state.phase === 'complete');
    if (!endedFeedback || !settings.hideSolved) return;

    const leavingId = prev.wordId;
    setLeavingWordId(leavingId);
    if (fadeTimer.current !== null) window.clearTimeout(fadeTimer.current);
    fadeTimer.current = window.setTimeout(() => {
      fadeTimer.current = null;
      setLeavingWordId((current) => (current === leavingId ? null : current));
    }, CARD_FADE_MS);
  }, [state.phase, state.feedbackWordId, settings.hideSolved]);

  useEffect(
    () => () => {
      if (fadeTimer.current !== null) window.clearTimeout(fadeTimer.current);
    },
    [],
  );

  const boardWords = state.board
    .map((id) => wordById.get(id))
    .filter((word): word is Word => Boolean(word))
    .filter((word) => {
      if (!settings.hideSolved || !state.solved.includes(word.id)) return true;
      return word.id === state.feedbackWordId || word.id === fadingWordId;
    });

  const isOppositeMode = Boolean(activeWord?.oppositeId);
  const clueWord = activeWord?.oppositeId
    ? wordById.get(activeWord.oppositeId)
    : activeWord;
  const description = clueWord
    ? clueWord.descriptions[
        Math.min(state.descriptionIndex, clueWord.descriptions.length - 1)
      ]
    : '';
  const isWordMode = state.mode === 'word';
  const wordPrompt = isOppositeMode ? selectWordPrompt(activeWord, state.orderIndex) : undefined;
  const promptText = isWordMode
    ? isOppositeMode
      ? (wordPrompt?.text ?? activeWord?.prompt ?? activeWord?.label ?? '')
      : (activeWord?.label ?? '')
    : description;
  const promptClass = isWordMode
    ? isOppositeMode
      ? 'prompt-opposite'
      : 'prompt-word'
    : '';
  const instruction =
    isOppositeMode && !isWordMode
      ? (selectOppositeInstruction(content, state.orderIndex)?.text ??
        content.ui['opposite'] ??
        'Najdi protiklad.')
      : '';
  const feedback = feedbackText(state, content, activeWord);

  return (
    <div className="game">
      <div className="game-header">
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
            {state.words.map((word, index) => {
              const outcome = state.outcomes[index];
              return (
                <span
                  key={word.id}
                  className={`dot ${outcome === 'correct' ? 'is-filled' : outcome === 'reveal' ? 'is-missed' : ''}`}
                />
              );
            })}
          </div>
          <MuteButton muted={muted} onToggle={onToggleMute} />
        </div>

        <div className="prompt-panel">
          {instruction && <p className="prompt-instruction">{instruction}</p>}
          <div className="prompt-row">
            <p className={`prompt-description ${promptClass}`}>{promptText}</p>
            <button
              type="button"
              className="replay-button"
              onClick={onReplay}
              disabled={state.phase !== 'playing'}
              aria-label={isWordMode ? 'Přehrát slovo' : 'Přehrát popis'}
              title={isWordMode ? 'Přehrát slovo' : 'Přehrát popis'}
            >
              🔊
            </button>
          </div>
        </div>
      </div>

      <div
        className={`board ${state.phase !== 'playing' ? 'is-locked' : ''}`}
        data-count={state.words.length}
      >
        {boardWords.map((word, index) => {
          const isSolved = state.solved.includes(word.id);
          const isCorrect = state.phase === 'correct' && state.feedbackWordId === word.id;
          const isWrong = state.phase === 'wrong' && state.feedbackWordId === word.id;
          const isReveal = state.phase === 'revealing' && state.feedbackWordId === word.id;
          const isRevealed = isSolved || isCorrect || isReveal;
          const isKeepColor = settings.keepSolvedColor && isRevealed;
          const isLeaving =
            settings.hideSolved &&
            isSolved &&
            state.feedbackWordId !== word.id &&
            word.id === fadingWordId;
          const classes = [
            'card',
            isSolved ? 'is-solved' : '',
            isCorrect ? 'is-correct' : '',
            isWrong ? 'is-wrong' : '',
            isReveal ? 'is-reveal' : '',
            isKeepColor ? 'is-keep-color' : '',
            isLeaving ? 'is-leaving' : '',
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
              aria-label={isRevealed ? word.label : `Obrázek ${index + 1}`}
              data-word-id={word.id}
            >
              {content.images[word.id] ? (
                <img src={content.images[word.id]} alt="" draggable={false} />
              ) : (
                <span className="card-fallback" aria-hidden="true">
                  {word.placeholderIcon ?? '?'}
                </span>
              )}
              {isRevealed && (
                <span className="card-label" aria-hidden="true">
                  {word.label.toLocaleUpperCase('cs')}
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

function feedbackText(state: GameState, content: GameContent, activeWord?: Word): string {
  switch (state.phase) {
    case 'correct':
      return activeWord
        ? `Výborně! ${activeWord.correct ?? `To je ${activeWord.label}.`}`
        : 'Výborně!';
    case 'wrong':
      return 'Zkus to znovu.';
    case 'revealing':
      if (!activeWord) return '';
      return (
        activeWord.reveal ??
        (content.revealTemplate ?? 'Ne, hledali jsme jiný obrázek. Tady je {{label}}.').replaceAll(
          '{{label}}',
          activeWord.label,
        )
      );
    default:
      return '';
  }
}
