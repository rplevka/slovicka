import { CARDS_PER_ROUND_OPTIONS } from '../game/settings';
import type { GameSettings } from '../game/settings';

interface SettingsDialogProps {
  settings: GameSettings;
  onChange: (settings: GameSettings) => void;
  onClose: () => void;
}

export function SettingsDialog({ settings, onChange, onClose }: SettingsDialogProps) {
  return (
    <div
      className="modal-backdrop"
      role="dialog"
      aria-modal="true"
      aria-labelledby="settings-title"
    >
      <div className="modal settings-modal">
        <h3 id="settings-title">Nastavení</h3>

        <div className="setting-group">
          <span className="setting-label" id="cards-per-round-label">
            Počet kartiček v kole
          </span>
          <div
            className="segmented"
            role="group"
            aria-labelledby="cards-per-round-label"
          >
            {CARDS_PER_ROUND_OPTIONS.map((count) => (
              <button
                key={count}
                type="button"
                className={`segmented-option ${settings.cardsPerRound === count ? 'is-active' : ''}`}
                aria-label={`${count} kartiček`}
                aria-pressed={settings.cardsPerRound === count}
                onClick={() => onChange({ ...settings, cardsPerRound: count })}
              >
                {count}
              </button>
            ))}
          </div>
        </div>

        <label className="setting-row">
          <span className="setting-copy">
            <span className="setting-title">Skrýt vyluštěné kartičky</span>
            <span className="setting-hint">Vyluštěné obrázky z tabule zmizí.</span>
          </span>
          <input
            type="checkbox"
            className="setting-toggle"
            checked={settings.hideSolved}
            onChange={(event) => onChange({ ...settings, hideSolved: event.target.checked })}
          />
        </label>

        <label className="setting-row">
          <span className="setting-copy">
            <span className="setting-title">Nechat vyluštěné kartičky barevné</span>
            <span className="setting-hint">
              Vyluštěné kartičky zůstanou barevné i s nápisem.
            </span>
          </span>
          <input
            type="checkbox"
            className="setting-toggle"
            checked={settings.keepSolvedColor}
            onChange={(event) =>
              onChange({ ...settings, keepSolvedColor: event.target.checked })
            }
          />
        </label>

        <button type="button" className="primary-button" onClick={onClose}>
          Hotovo
        </button>
      </div>
    </div>
  );
}
