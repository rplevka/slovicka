import type { GameMode } from '../game/reducer';
import type { Category } from '../game/types';
import { Mascot } from './Mascot';
import { MuteButton } from './MuteButton';

interface CategoryIntroProps {
  category: Category;
  imageUrl?: string;
  onPlay: (mode: GameMode) => void;
  onOpenSettings: () => void;
  onBack: () => void;
  muted: boolean;
  onToggleMute: () => void;
}

export function CategoryIntro({
  category,
  imageUrl,
  onPlay,
  onOpenSettings,
  onBack,
  muted,
  onToggleMute,
}: CategoryIntroProps) {
  return (
    <div className="screen screen--intro">
      <div className="topbar">
        <button type="button" className="icon-button" onClick={onBack} aria-label="Zpět">
          ←
        </button>
        <MuteButton muted={muted} onToggle={onToggleMute} />
      </div>
      <div className="intro-art">
        {imageUrl ? <img src={imageUrl} alt="" draggable={false} /> : <Mascot />}
      </div>
      <h2 className="section-title">{category.name}</h2>
      <p className="intro-text">{category.intro}</p>
      <div className="mode-choice">
        <p className="mode-question">Jak budeme hádat?</p>
        <div className="mode-buttons">
          <button type="button" className="mode-button" onClick={() => onPlay('word')}>
            <span className="mode-icon" aria-hidden="true">
              📖
            </span>
            <span className="mode-name">Podle slova</span>
            <span className="mode-hint">Uslyšíš slovo.</span>
          </button>
          <button
            type="button"
            className="mode-button"
            onClick={() => onPlay('description')}
          >
            <span className="mode-icon" aria-hidden="true">
              💡
            </span>
            <span className="mode-name">Podle popisu</span>
            <span className="mode-hint">Uslyšíš nápovědu.</span>
          </button>
        </div>
        <button type="button" className="settings-button" onClick={onOpenSettings}>
          <span aria-hidden="true">⚙️</span> Nastavení
        </button>
      </div>
    </div>
  );
}
