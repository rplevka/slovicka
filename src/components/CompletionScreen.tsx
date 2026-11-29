import { Mascot } from './Mascot';
import { MuteButton } from './MuteButton';

interface CompletionScreenProps {
  total: number;
  onRestart: () => void;
  onHome: () => void;
  muted: boolean;
  onToggleMute: () => void;
}

export function CompletionScreen({
  total,
  onRestart,
  onHome,
  muted,
  onToggleMute,
}: CompletionScreenProps) {
  return (
    <div className="screen screen--complete">
      <div className="topbar topbar--end">
        <MuteButton muted={muted} onToggle={onToggleMute} />
      </div>
      <div className="confetti" aria-hidden="true">
        <span>🎉</span>
        <span>✨</span>
        <span>🎊</span>
      </div>
      <Mascot />
      <h2 className="title">Hotovo!</h2>
      <p className="subtitle">Našli jsme {total} slov.</p>
      <div className="button-row">
        <button type="button" className="primary-button" onClick={onRestart}>
          Znovu
        </button>
        <button type="button" className="secondary-button" onClick={onHome}>
          Domů
        </button>
      </div>
    </div>
  );
}
