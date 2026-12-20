'use client';

import { useRef, type ReactNode } from 'react';

/** Horizontale Leiste mit Blätter-Knöpfen (Desktop); auf dem Handy wird per Wischen gescrollt. */
export function ErklaerSpur({ children, zurueck, weiter }: { children: ReactNode; zurueck: string; weiter: string }) {
  const spur = useRef<HTMLDivElement>(null);

  const blaettern = (richtung: 1 | -1) => {
    const el = spur.current;
    if (!el) return;
    const erste = el.firstElementChild as HTMLElement | null;
    const schritt = erste ? erste.offsetWidth + 16 : el.clientWidth * 0.8;
    el.scrollBy({ left: richtung * schritt, behavior: 'smooth' });
  };

  return (
    <>
      <div className="gz-erklaer-steuerung">
        <button type="button" className="gz-erklaer-knopf" aria-label={zurueck} onClick={() => blaettern(-1)}>‹</button>
        <button type="button" className="gz-erklaer-knopf" aria-label={weiter} onClick={() => blaettern(1)}>›</button>
      </div>
      <div ref={spur} className="gz-erklaer-spur">{children}</div>
    </>
  );
}
