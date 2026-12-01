import type { TopicSummary } from '../game/types';
import { MuteButton } from './MuteButton';

interface MenuScreenProps {
  topics: TopicSummary[];
  onOpen: (topic: TopicSummary) => void;
  muted: boolean;
  onToggleMute: () => void;
}

export function MenuScreen({ topics, onOpen, muted, onToggleMute }: MenuScreenProps) {
  return (
    <div className="screen screen--menu">
      <div className="topbar">
        <span className="brand">Slovíčka</span>
        <MuteButton muted={muted} onToggle={onToggleMute} />
      </div>
      <h2 className="section-title">Vyber si téma</h2>
      <div className="category-list">
        {topics.map((topic) => (
          <button
            key={topic.id}
            type="button"
            className="category-card"
            onClick={() => onOpen(topic)}
          >
            <span className="category-icon" aria-hidden="true">
              {topic.icon}
            </span>
            <span className="category-text">
              <span className="category-name">{topic.name}</span>
              <span className="category-hint">{topic.hint}</span>
            </span>
            <span className="category-arrow" aria-hidden="true">
              ›
            </span>
          </button>
        ))}
      </div>
      <p className="parent-note">Další témata připravujeme.</p>
    </div>
  );
}
