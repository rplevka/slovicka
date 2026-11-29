interface MuteButtonProps {
  muted: boolean;
  onToggle: () => void;
}

export function MuteButton({ muted, onToggle }: MuteButtonProps) {
  return (
    <button
      type="button"
      className="icon-button"
      onClick={onToggle}
      aria-label={muted ? 'Zapnout zvuk' : 'Ztlumit zvuk'}
      aria-pressed={muted}
      title={muted ? 'Zapnout zvuk' : 'Ztlumit zvuk'}
    >
      {muted ? '🔇' : '🔊'}
    </button>
  );
}
