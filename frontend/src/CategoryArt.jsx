const art = {
  // microphone and sound waves
  concert: (
    <>
      <rect x="46" y="14" width="28" height="52" rx="14" />
      <path d="M36 50a24 24 0 0 0 48 0M60 74v28M40 104h40M24 28q-14 20 0 40M96 28q14 20 0 40" fill="none" />
    </>
  ),
  // presentation screen and audience
  conference: (
    <>
      <path d="M18 12h84v54H18zM32 52l18-18 14 10 24-22" fill="none" />
      {[30, 60, 90].map((x) => (
        <g key={x}>
          <circle cx={x} cy="84" r="8" />
          <path d={`M${x - 13} 112q0-18 13-18t13 18z`} />
        </g>
      ))}
    </>
  ),
  // trophy
  sports: (
    <>
      <path d="M38 14h44v30a22 22 0 0 1-44 0zM54 66h12v26H54zM36 92h48v14H36z" />
      <path d="M38 24H20q0 28 24 30M82 24h18q0 28-24 30" fill="none" />
    </>
  ),
  // stage with curtains
  theatre: (
    <>
      <path d="M8 10h104v14q-13 14-26 0q-13 14-26 0q-13 14-26 0q-13 14-26 0z" />
      <path d="M10 34h32q-2 42-30 68h-2zM110 34H78q2 42 30 68h2z" />
      <path d="M6 108h108" fill="none" />
    </>
  ),
};

export default function CategoryArt({ category, className }) {
  return (
    <svg viewBox="0 0 120 120" aria-hidden="true"
      className={`pointer-events-none fill-current stroke-current stroke-[5] [stroke-linecap:round] ${className}`}>
      {art[category]}
    </svg>
  );
}
