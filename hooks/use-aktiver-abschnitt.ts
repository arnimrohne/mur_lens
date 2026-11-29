'use client';

import { useEffect, useState } from 'react';

/**
 * Liefert die id des Abschnitts, in dem der Leser gerade ist: den letzten Abschnitt,
 * dessen Oberkante die Lesezeile (knapp unter der festen Leiste) erreicht hat.
 * Vor dem ersten Abschnitt ist kein Abschnitt aktiv; am Seitenende der letzte.
 */
export function useAktiverAbschnitt(ids: string[], versatz = 120): string | null {
  const [aktiv, setAktiv] = useState<string | null>(null);
  const schluessel = ids.join('|');

  useEffect(() => {
    if (typeof window === 'undefined' || ids.length === 0) return;
    let rahmen = 0;
    const pruefe = () => {
      rahmen = 0;
      let treffer: string | null = null;
      for (const id of ids) {
        const el = document.getElementById(id);
        if (el && el.getBoundingClientRect().top <= versatz) treffer = id;
      }
      const amEnde = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
      if (amEnde && treffer) {
        // Letzter Abschnitt ist zu kurz, um die Lesezeile zu erreichen: am Ende trotzdem markieren.
        const letzter = [...ids].reverse().find((id) => document.getElementById(id));
        if (letzter) treffer = letzter;
      }
      setAktiv(treffer);
    };
    const anstossen = () => {
      if (!rahmen) rahmen = window.requestAnimationFrame(pruefe);
    };
    pruefe();
    window.addEventListener('scroll', anstossen, { passive: true });
    window.addEventListener('resize', anstossen);
    return () => {
      window.removeEventListener('scroll', anstossen);
      window.removeEventListener('resize', anstossen);
      if (rahmen) window.cancelAnimationFrame(rahmen);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [schluessel, versatz]);

  return aktiv;
}
