'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import type { KeyboardEvent, RefObject } from 'react';

const ABSTAND_PX = 24;

type Messung = () => (() => void) | undefined;
let warteschlange: Messung[] = [];
let geplant = false;

/** Messungen aller Stapel in einem Frame: zuerst alle lesen, dann alle schreiben. */
function planeLayout(messung: Messung) {
  warteschlange.push(messung);
  if (geplant) return;
  geplant = true;
  requestAnimationFrame(() => {
    const aktuell = warteschlange;
    warteschlange = [];
    geplant = false;
    const schreiben = aktuell.map((m) => m());
    for (const s of schreiben) s?.();
  });
}

interface WischStapel {
  spurRef: RefObject<HTMLDivElement | null>;
  position: number;
  blaettern: (richtung: -1 | 1) => void;
  beiTaste: (ereignis: KeyboardEvent<HTMLDivElement>) => void;
}

/**
 * Horizontaler Stapel von Meldungen: ältere links, neueste rechts.
 * Startet beim neuesten Stand, auch wenn der Stapel erst später sichtbar
 * wird (z. B. in einem zugeklappten Thema).
 */
export function useWischStapel(anzahl: number): WischStapel {
  const spurRef = useRef<HTMLDivElement | null>(null);
  const [position, setzePosition] = useState(anzahl - 1);
  const angefasst = useRef(false);

  useEffect(() => {
    const spur = spurRef.current;
    if (!spur) return undefined;

    const aktuellePosition = () => {
      const breite = Math.max(1, spur.clientWidth + ABSTAND_PX);
      return Math.min(anzahl - 1, Math.max(0, Math.round(spur.scrollLeft / breite)));
    };
    // Höhe folgt der sichtbaren Meldung, damit unter kurzen Meldungen keine Lücke bleibt.
    const hoeheVon = (index: number) => {
      const folie = spur.children[index];
      return folie instanceof HTMLElement ? folie.offsetHeight : 0;
    };
    const setzeHoehe = (hoehe: number) => {
      if (hoehe > 0) spur.style.height = `${hoehe}px`;
    };
    // Erst messen, dann schreiben – gebündelt mit allen anderen Stapeln der Seite (kein erzwungener Umbruch je Karte).
    const zumNeuesten = () =>
      planeLayout(() => {
        if (spur.clientWidth === 0) return undefined;
        const ziel = angefasst.current ? null : spur.scrollWidth;
        const hoehe = hoeheVon(angefasst.current ? aktuellePosition() : anzahl - 1);
        return () => {
          if (ziel !== null) spur.scrollLeft = ziel;
          setzeHoehe(hoehe);
        };
      });
    // Nur echte Eingaben zählen als Blättern: Beim Umsortieren der Seite setzt der Browser die Spur auch selbst zurück.
    const beiEingabe = () => {
      angefasst.current = true;
    };
    const beiRad = (ereignis: WheelEvent) => {
      if (ereignis.shiftKey || Math.abs(ereignis.deltaX) > Math.abs(ereignis.deltaY)) beiEingabe();
    };
    const beiScroll = () => {
      const neu = aktuellePosition();
      if (!angefasst.current && neu !== anzahl - 1) {
        zumNeuesten();
        return;
      }
      const hoehe = hoeheVon(neu);
      setzePosition(neu);
      setzeHoehe(hoehe);
    };

    // Der ResizeObserver meldet sich auch gleich nach dem Einhängen; das ersetzt den ersten Aufruf.
    const beobachter = new ResizeObserver(zumNeuesten);
    beobachter.observe(spur);
    spur.addEventListener('scroll', beiScroll, { passive: true });
    spur.addEventListener('pointerdown', beiEingabe, { passive: true });
    spur.addEventListener('wheel', beiRad, { passive: true });
    return () => {
      beobachter.disconnect();
      spur.removeEventListener('scroll', beiScroll);
      spur.removeEventListener('pointerdown', beiEingabe);
      spur.removeEventListener('wheel', beiRad);
    };
  }, [anzahl]);

  const blaettern = useCallback((richtung: -1 | 1) => {
    const spur = spurRef.current;
    if (!spur) return;
    angefasst.current = true;
    const ruhig = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    spur.scrollBy({ left: richtung * (spur.clientWidth + ABSTAND_PX), behavior: ruhig ? 'auto' : 'smooth' });
  }, []);

  const beiTaste = useCallback(
    (ereignis: KeyboardEvent<HTMLDivElement>) => {
      if (ereignis.key === 'ArrowLeft') {
        blaettern(-1);
        ereignis.preventDefault();
      } else if (ereignis.key === 'ArrowRight') {
        blaettern(1);
        ereignis.preventDefault();
      }
    },
    [blaettern],
  );

  return { spurRef, position, blaettern, beiTaste };
}
