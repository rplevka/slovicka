import { Mascot } from './Mascot';
import { MuteButton } from './MuteButton';

interface WelcomeScreenProps {
  onStart: () => void;
  muted: boolean;
  onToggleMute: () => void;
}

export function WelcomeScreen({ onStart, muted, onToggleMute }: WelcomeScreenProps) {
  return (
    <div className="screen screen--welcome">
      <div className="topbar topbar--end">
        <MuteButton muted={muted} onToggle={onToggleMute} />
      </div>
      <Mascot />
      <h1 className="title">Slovíčka</h1>
      <p className="subtitle">Poslechni zadání a ťukni na obrázek.</p>
      <button type="button" className="primary-button" onClick={onStart}>
        Začít
      </button>
      <p className="parent-note">Pro děti 5–6 let · hraje se samo</p>
    </div>
  );
}
