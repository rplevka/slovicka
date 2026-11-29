import { useEffect, useReducer, useState } from 'react';

import { CategoryIntro } from './components/CategoryIntro';
import { CompletionScreen } from './components/CompletionScreen';
import { GameScreen } from './components/GameScreen';
import { Mascot } from './components/Mascot';
import { MenuScreen } from './components/MenuScreen';
import { QuitDialog } from './components/QuitDialog';
import { WelcomeScreen } from './components/WelcomeScreen';
import { audio } from './game/audio';
import { loadGameContent } from './game/content';
import { createInitialState, gameReducer } from './game/reducer';
import type { GameContent } from './game/types';

const MIN_FEEDBACK_MS = 700;

export function App() {
  const [content, setContent] = useState<GameContent | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [state, dispatch] = useReducer(gameReducer, createInitialState());
  const [muted, setMuted] = useState(() => {
    try {
      return localStorage.getItem('slovicka-muted') === '1';
    } catch {
      return false;
    }
  });
  const [quitOpen, setQuitOpen] = useState(false);

  useEffect(() => {
    let cancelled = false;
    loadGameContent()
      .then((loaded) => {
        if (cancelled) return;
        setContent(loaded);
        dispatch({ type: 'LOAD_WORDS', words: loaded.words });
      })
      .catch((loadError: unknown) => {
        if (cancelled) return;
        setError(loadError instanceof Error ? loadError.message : 'Neznámá chyba.');
      });
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    audio.setMuted(muted);
    try {
      localStorage.setItem('slovicka-muted', muted ? '1' : '0');
    } catch {
      // Storage can be unavailable in private mode; the game still works.
    }
  }, [muted]);

  useEffect(() => {
    if (state.phase !== 'playing' || !state.activeId || !content) return;
    void audio.play(content.audio[`${state.activeId}-prompt`]);
    return () => audio.stop();
  }, [state.phase, state.activeId, content]);

  useEffect(() => {
    if (state.phase !== 'correct' || !content || !state.feedbackWordId) return;
    let cancelled = false;
    const praiseId = `ui-praise-${1 + Math.floor(Math.random() * 3)}`;
    void Promise.all([
      audio.sequence([
        content.audio[praiseId],
        content.audio[`${state.feedbackWordId}-fact`],
      ]),
      delay(900),
    ]).then(() => {
      if (!cancelled) dispatch({ type: 'ADVANCE' });
    });
    return () => {
      cancelled = true;
      audio.stop();
    };
  }, [state.phase, state.feedbackWordId, content]);

  useEffect(() => {
    if (state.phase !== 'wrong' || !content) return;
    let cancelled = false;
    const retryId = state.feedbackReason === 'try-another' ? 'ui-try-another' : 'ui-retry';
    const wrongWordUrl = state.feedbackWordId
      ? content.audio[`${state.feedbackWordId}-word`]
      : null;
    const targetPromptUrl = state.activeId
      ? content.audio[`${state.activeId}-prompt`]
      : null;
    const hintUrl =
      state.hint === 'fact' && state.activeId
        ? content.audio[`${state.activeId}-fact`]
        : null;
    const sequence =
      state.feedbackReason === 'try-another'
        ? [content.audio[retryId], targetPromptUrl]
        : [content.audio[retryId], wrongWordUrl, hintUrl ?? targetPromptUrl];

    void Promise.all([audio.sequence(sequence), delay(MIN_FEEDBACK_MS)]).then(() => {
      if (!cancelled) dispatch({ type: 'RETRY' });
    });
    return () => {
      cancelled = true;
      audio.stop();
    };
  }, [
    state.phase,
    state.feedbackReason,
    state.feedbackWordId,
    state.hint,
    state.activeId,
    content,
  ]);

  useEffect(() => {
    if (state.phase !== 'revealing' || !content || !state.feedbackWordId) return;
    let cancelled = false;
    void Promise.all([
      audio.sequence([
        content.audio[`${state.feedbackWordId}-reveal`],
        content.audio[`${state.feedbackWordId}-fact`],
      ]),
      delay(1100),
    ]).then(() => {
      if (!cancelled) dispatch({ type: 'ADVANCE' });
    });
    return () => {
      cancelled = true;
      audio.stop();
    };
  }, [state.phase, state.feedbackWordId, content]);

  useEffect(() => {
    if (state.phase !== 'intro' || !content) return;
    void audio.play(content.audio[`${content.category.id}-intro`]);
    return () => audio.stop();
  }, [state.phase, content]);

  useEffect(() => {
    if (state.phase !== 'complete' || !content) return;
    if (content.words.length === 16) {
      void audio.play(content.audio['ui-complete']);
    }
    return () => audio.stop();
  }, [state.phase, content]);

  const start = () => {
    if (content) void audio.play(content.audio['ui-welcome']);
    dispatch({ type: 'START' });
  };

  const play = () => {
    audio.stop();
    dispatch({ type: 'BEGIN_ROUND' });
  };

  const replay = () => {
    if (content && state.activeId) {
      void audio.play(content.audio[`${state.activeId}-prompt`]);
    }
  };

  const openQuit = () => {
    if (state.phase !== 'playing') return;
    audio.stop();
    if (content) void audio.play(content.audio['ui-quit']);
    setQuitOpen(true);
  };

  const cancelQuit = () => {
    setQuitOpen(false);
    if (content && state.activeId && state.phase === 'playing') {
      void audio.play(content.audio[`${state.activeId}-prompt`]);
    }
  };

  const confirmQuit = () => {
    setQuitOpen(false);
    audio.stop();
    dispatch({ type: 'GO_MENU' });
  };

  if (error) {
    return (
      <div className="screen screen--loading">
        <Mascot />
        <h1 className="section-title">Hra se nepodařila načíst</h1>
        <p className="error-text">{error}</p>
        <button
          type="button"
          className="secondary-button"
          onClick={() => window.location.reload()}
        >
          Zkusit znovu
        </button>
      </div>
    );
  }

  if (!content) {
    return (
      <div className="screen screen--loading">
        <Mascot />
        <p className="subtitle">Připravuji hru…</p>
      </div>
    );
  }

  const toggleMute = () => setMuted((value) => !value);

  return (
    <div className="app">
      {state.phase === 'welcome' && (
        <WelcomeScreen onStart={start} muted={muted} onToggleMute={toggleMute} />
      )}
      {state.phase === 'menu' && (
        <MenuScreen
          category={content.category}
          onOpen={() => dispatch({ type: 'OPEN_CATEGORY' })}
          muted={muted}
          onToggleMute={toggleMute}
        />
      )}
      {state.phase === 'intro' && (
        <CategoryIntro
          category={content.category}
          imageUrl={content.images['traktor']}
          onPlay={play}
          onBack={() => dispatch({ type: 'GO_MENU' })}
          muted={muted}
          onToggleMute={toggleMute}
        />
      )}
      {['playing', 'correct', 'wrong', 'revealing'].includes(state.phase) && (
        <GameScreen
          content={content}
          state={state}
          onSelect={(id) => dispatch({ type: 'SELECT_WORD', id })}
          onReplay={replay}
          onQuit={openQuit}
          muted={muted}
          onToggleMute={toggleMute}
        />
      )}
      {state.phase === 'complete' && (
        <CompletionScreen
          total={content.words.length}
          onRestart={() => dispatch({ type: 'RESTART' })}
          onHome={() => dispatch({ type: 'GO_MENU' })}
          muted={muted}
          onToggleMute={toggleMute}
        />
      )}
      {quitOpen && (
        <QuitDialog ui={content.ui} onConfirm={confirmQuit} onCancel={cancelQuit} />
      )}
    </div>
  );
}

function delay(ms: number): Promise<void> {
  return new Promise((resolve) => {
    window.setTimeout(resolve, ms);
  });
}
