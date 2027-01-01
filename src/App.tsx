import { useEffect, useReducer, useState } from 'react';

import { CategoryIntro } from './components/CategoryIntro';
import { CompletionScreen } from './components/CompletionScreen';
import { GameScreen } from './components/GameScreen';
import { Mascot } from './components/Mascot';
import { MenuScreen } from './components/MenuScreen';
import { QuitDialog } from './components/QuitDialog';
import { SettingsDialog } from './components/SettingsDialog';
import { WelcomeScreen } from './components/WelcomeScreen';
import { audio } from './game/audio';
import { loadGameContent, loadTopics } from './game/content';
import { activePromptUrls } from './game/prompt';
import { createInitialState, gameReducer, MAX_ATTEMPTS } from './game/reducer';
import type { GameMode } from './game/reducer';
import { loadSettings, saveSettings } from './game/settings';
import type { GameSettings } from './game/settings';
import type { GameContent, TopicSummary } from './game/types';

const MIN_FEEDBACK_MS = 700;
const NEXT_ROUND_PAUSE_MS = 900;
const LAST_WORD_PAUSE_MS = 600;
const NEXT_PHRASE_COUNT = 5;

export function App() {
  const [content, setContent] = useState<GameContent | null>(null);
  const [topics, setTopics] = useState<TopicSummary[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [state, dispatch] = useReducer(gameReducer, createInitialState());
  const [muted, setMuted] = useState(() => {
    try {
      return localStorage.getItem('slovicka-muted') === '1';
    } catch {
      return false;
    }
  });
  const [settings, setSettings] = useState<GameSettings>(() => loadSettings());
  const [quitOpen, setQuitOpen] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const loadedTopics = await loadTopics();
      const first = loadedTopics[0];
      if (!first) throw new Error('Žádné téma k hraní.');
      const loaded = await loadGameContent(first);
      if (cancelled) return;
      setTopics(loadedTopics);
      setContent(loaded);
      dispatch({ type: 'LOAD_WORDS', words: loaded.words });
    })().catch((loadError: unknown) => {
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
    if (state.phase !== 'playing' || !content) return;
    const urls = activePromptUrls(state, content);
    if (urls.length === 0) return;
    void audio.sequence(urls);
    return () => audio.stop();
  }, [
    state.phase,
    state.activeId,
    state.mode,
    state.descriptionIndex,
    state.orderIndex,
    state.words,
    content,
  ]);

  useEffect(() => {
    if (state.phase !== 'correct' || !content || !state.feedbackWordId) return;
    let cancelled = false;
    const praiseId = `ui-praise-${1 + Math.floor(Math.random() * 5)}`;
    const isLast = state.solved.length >= state.words.length;
    const intermezzo = isLast
      ? undefined
      : content.audio[nextPhraseId()] ?? content.audio['ui-next-1'];
    void audio
      .sequence([
        content.audio[praiseId] ?? content.audio['ui-praise-1'],
        content.audio[`${state.feedbackWordId}-correct`],
        content.audio[`${state.feedbackWordId}-fact`],
        intermezzo,
      ])
      .then(() => delay(isLast ? LAST_WORD_PAUSE_MS : NEXT_ROUND_PAUSE_MS))
      .then(() => {
        if (!cancelled) dispatch({ type: 'ADVANCE' });
      });
    return () => {
      cancelled = true;
      audio.stop();
    };
  }, [state.phase, state.feedbackWordId, state.solved.length, state.words.length, content]);

  useEffect(() => {
    if (state.phase !== 'wrong' || !content) return;
    let cancelled = false;
    const retryId = `ui-retry-${1 + Math.floor(Math.random() * 4)}`;
    const retryUrl = content.audio[retryId] ?? content.audio['ui-retry-1'];
    const sequence = [retryUrl];
    if (state.mode === 'word' && state.attempts === MAX_ATTEMPTS - 1 && state.activeId) {
      const hintUrl = content.audio[`${state.activeId}-fact`];
      if (hintUrl) sequence.push(hintUrl);
    }

    void audio
      .sequence(sequence)
      .then(() => delay(MIN_FEEDBACK_MS))
      .then(() => {
        if (!cancelled) dispatch({ type: 'RETRY' });
      });
    return () => {
      cancelled = true;
      audio.stop();
    };
  }, [state.phase, state.mode, state.attempts, state.activeId, content]);

  useEffect(() => {
    if (state.phase !== 'revealing' || !content || !state.feedbackWordId) return;
    let cancelled = false;
    const isLast = state.solved.length >= state.words.length;
    const intermezzo = isLast
      ? undefined
      : content.audio[nextPhraseId()] ?? content.audio['ui-next-1'];
    void audio
      .sequence([
        content.audio[`${state.feedbackWordId}-reveal`],
        content.audio[`${state.feedbackWordId}-fact`],
        intermezzo,
      ])
      .then(() => delay(isLast ? LAST_WORD_PAUSE_MS : NEXT_ROUND_PAUSE_MS))
      .then(() => {
        if (!cancelled) dispatch({ type: 'ADVANCE' });
      });
    return () => {
      cancelled = true;
      audio.stop();
    };
  }, [state.phase, state.feedbackWordId, state.solved.length, state.words.length, content]);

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

  const play = (mode: GameMode) => {
    audio.stop();
    dispatch({ type: 'BEGIN_ROUND', mode, cardsPerRound: settings.cardsPerRound });
  };

  const updateSettings = (next: GameSettings) => {
    setSettings(next);
    saveSettings(next);
  };

  const replay = () => {
    if (content) {
      const urls = activePromptUrls(state, content);
      if (urls.length > 0) void audio.sequence(urls);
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
    if (content && state.phase === 'playing') {
      const urls = activePromptUrls(state, content);
      if (urls.length > 0) void audio.sequence(urls);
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

  const openTopic = (topic: TopicSummary) => {
    if (content?.category.id === topic.id) {
      dispatch({ type: 'OPEN_CATEGORY' });
      return;
    }
    void loadGameContent(topic)
      .then((loaded) => {
        setContent(loaded);
        dispatch({ type: 'LOAD_WORDS', words: loaded.words });
        dispatch({ type: 'OPEN_CATEGORY' });
      })
      .catch((loadError: unknown) => {
        setError(loadError instanceof Error ? loadError.message : 'Neznámá chyba.');
      });
  };

  return (
    <div className="app">
      {state.phase === 'welcome' && (
        <WelcomeScreen onStart={start} muted={muted} onToggleMute={toggleMute} />
      )}
      {state.phase === 'menu' && (
        <MenuScreen
          topics={topics}
          onOpen={openTopic}
          muted={muted}
          onToggleMute={toggleMute}
        />
      )}
      {state.phase === 'intro' && (
        <CategoryIntro
          category={content.category}
          imageUrl={content.images[content.words[0]?.id ?? '']}
          onPlay={play}
          onOpenSettings={() => setSettingsOpen(true)}
          onBack={() => dispatch({ type: 'GO_MENU' })}
          muted={muted}
          onToggleMute={toggleMute}
        />
      )}
      {['playing', 'correct', 'wrong', 'revealing'].includes(state.phase) && (
        <GameScreen
          content={content}
          state={state}
          settings={settings}
          onSelect={(id) => dispatch({ type: 'SELECT_WORD', id })}
          onReplay={replay}
          onQuit={openQuit}
          muted={muted}
          onToggleMute={toggleMute}
        />
      )}
      {state.phase === 'complete' && (
        <CompletionScreen
          total={state.words.length}
          onRestart={() => dispatch({ type: 'RESTART' })}
          onHome={() => dispatch({ type: 'GO_MENU' })}
          muted={muted}
          onToggleMute={toggleMute}
        />
      )}
      {quitOpen && (
        <QuitDialog ui={content.ui} onConfirm={confirmQuit} onCancel={cancelQuit} />
      )}
      {settingsOpen && (
        <SettingsDialog
          settings={settings}
          onChange={updateSettings}
          onClose={() => setSettingsOpen(false)}
        />
      )}
    </div>
  );
}

function delay(ms: number): Promise<void> {
  return new Promise((resolve) => {
    window.setTimeout(resolve, ms);
  });
}

function nextPhraseId(): string {
  return `ui-next-${1 + Math.floor(Math.random() * NEXT_PHRASE_COUNT)}`;
}
