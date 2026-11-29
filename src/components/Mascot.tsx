interface MascotProps {
  small?: boolean;
}

export function Mascot({ small = false }: MascotProps) {
  return (
    <div className={`mascot ${small ? 'mascot--small' : ''}`} aria-hidden="true">
      🚜
    </div>
  );
}
