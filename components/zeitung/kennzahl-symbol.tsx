import type { KennzahlSymbol as Art } from '@/lib/zeitung/kennzahl-symbol';

/** Linien-Symbole (24er-Raster), Farbe über currentColor. */
const PFADE: Record<Art, React.ReactNode> = {
  wasser: <path d="M12 3c3 4 6 7.5 6 11a6 6 0 0 1-12 0c0-3.5 3-7 6-11z" />,
  strom: <path d="M13 2 4 14h7l-1 8 9-12h-7z" />,
  kueste: <path d="M2 16c2 0 2-1.5 4-1.5s2 1.5 4 1.5 2-1.5 4-1.5 2 1.5 4 1.5 2-1.5 4-1.5M2 20c2 0 2-1.5 4-1.5s2 1.5 4 1.5 2-1.5 4-1.5 2 1.5 4 1.5 2-1.5 4-1.5M15 11a4 4 0 0 0-8 0M11 3v2M5.3 5.3l1.4 1.4M16.7 5.3l-1.4 1.4" />,
  geld: <><ellipse cx="9" cy="6" rx="6" ry="2.5" /><path d="M3 6v4c0 1.4 2.7 2.5 6 2.5s6-1.1 6-2.5V6M3 10v4c0 1.4 2.7 2.5 6 2.5M15 13.5c0-1.4 1.8-2.5 3-2.5 1.7 0 3 1.1 3 2.5v4c0 1.4-1.3 2.5-3 2.5s-3-1.1-3-2.5z" /></>,
  wahl: <><path d="M4 12h16v8H4zM8 12V5h8v7" /><path d="m10 8.5 1.5 1.5L14 7" /></>,
  recht: <path d="M12 3v18M7 21h10M4 7h16M7 7l-3 7a3 3 0 0 0 6 0zM17 7l-3 7a3 3 0 0 0 6 0z" />,
  menschen: <><circle cx="9" cy="8" r="3" /><circle cx="17" cy="9" r="2.5" /><path d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6M15 14.5c3 0 5.5 2 5.5 5.5" /></>,
  kalender: <><rect x="3" y="5" width="18" height="16" rx="2" /><path d="M3 10h18M8 3v4M16 3v4" /></>,
  politik: <path d="M3 21h18M5 21V10M9.5 21V10M14.5 21V10M19 21V10M2 10l10-6 10 6z" />,
  kurve: <path d="M3 3v18h18M7 15l4-4 3 3 6-7" />,
  umwelt: <path d="M5 21c0-9 6-15 15-16-1 9-7 15-15 16zM5 21l8-8" />,
  sport: <><circle cx="12" cy="12" r="9" /><path d="m12 7 4 3-1.5 4.5h-5L8 10zM12 3v4M21 10l-5 0M3 10h5M14.5 14.5 17 19M9.5 14.5 7 19" /></>,
  alltag: <path d="M3 11 12 4l9 7M5 10v10h14V10M10 20v-5h4v5" />,
};

export function KennzahlSymbol({ art }: { art: Art }) {
  return (
    <svg className="gz-zahl-symbol" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {PFADE[art]}
    </svg>
  );
}
