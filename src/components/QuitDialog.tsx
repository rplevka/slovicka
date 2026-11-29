interface QuitDialogProps {
  ui: Record<string, string>;
  onConfirm: () => void;
  onCancel: () => void;
}

export function QuitDialog({ ui, onConfirm, onCancel }: QuitDialogProps) {
  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="quit-title">
      <div className="modal">
        <h3 id="quit-title">{ui.quit ?? 'Chceš skončit?'}</h3>
        <div className="button-row">
          <button type="button" className="primary-button" onClick={onConfirm}>
            {ui['quit-yes'] ?? 'Ano'}
          </button>
          <button type="button" className="secondary-button" onClick={onCancel}>
            {ui['quit-no'] ?? 'Ne, hrát dál.'}
          </button>
        </div>
      </div>
    </div>
  );
}
