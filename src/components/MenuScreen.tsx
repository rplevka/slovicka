import type { Category } from '../game/types';
import { MuteButton } from './MuteButton';

interface MenuScreenProps {
  category: Category;
  onOpen: () => void;
  muted: boolean;
  onToggleMute: () => void;
}

export function MenuScreen({ category, onOpen, muted, onToggleMute }: MenuScreenProps) {
  return (
    <div className="screen screen--menu">
      <div className="topbar">
        <span className="brand">Slovíčka</span>
        <MuteButton muted={muted} onToggle={onToggleMute} />
      </div>
      <h2 className="section-title">Vyber si téma</h2>
      <button type="button" className="category-card" onClick={onOpen}>
        <span className="category-icon" aria-hidden="true">
          🚜
        </span>
        <span className="category-text">
          <span className="category-name">{category.name}</span>
          <span className="category-hint">Stroje, zvířata a místa na farmě.</span>
        </span>
        <span className="category-arrow" aria-hidden="true">
          ›
        </span>
      </button>
      <p className="parent-note">Další témata připravujeme.</p>
    </div>
  );
}
