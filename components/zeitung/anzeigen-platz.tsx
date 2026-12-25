'use client';

import Image from 'next/image';
import { useEffect, useRef, useState } from 'react';

import { mauritiusTag } from '@/lib/statistik/zaehlen';
import { anzeigeFuer, WERBUNG_PFAD } from '@/lib/zeitung/anzeigen';
import type { Anzeige, Werbeplatz } from '@/lib/zeitung/anzeigen';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';

const T: Record<Sprache, { anzeige: string; frei: string; freiText: string; mehr: string }> = {
  de: { anzeige: 'Anzeige', frei: 'Hier könnte Ihre Anzeige stehen', freiText: 'Ein fester Platz für Ihr Unternehmen, ohne Tracking.', mehr: 'Werbeplatz buchen' },
  fr: { anzeige: 'Publicité', frei: 'Votre annonce pourrait être ici', freiText: 'Un emplacement fixe pour votre entreprise, sans pistage.', mehr: 'Réserver l’emplacement' },
  en: { anzeige: 'Advertisement', frei: 'Your ad could be here', freiText: 'A fixed spot for your business, without tracking.', mehr: 'Book this space' },
};

/** Ab dieser sichtbaren Fläche und Dauer gilt eine Anzeige als gesehen (üblicher Maßstab: halbe Fläche, eine Sekunde). */
const SICHTBAR_ANTEIL = 0.5;
const SICHTBAR_MS = 1000;

function melde(platz: Werbeplatz, ereignis: 'gesehen' | 'klick', id: string): void {
  try {
    navigator.sendBeacon?.('/api/zaehler', JSON.stringify({ a: platz, e: ereignis, i: id }));
  } catch {
    // Zählen ist nie wichtiger als die Seite.
  }
}

export function AnzeigenKarte({ anzeige, sprache, klick }: { anzeige: Omit<Anzeige, 'id' | 'plaetze' | 'von' | 'bis'>; sprache: Sprache; klick?: () => void }) {
  return (
    <>
      <span className="gz-anzeige-marke">{T[sprache].anzeige}</span>
      <a className="gz-anzeige-link" href={anzeige.url} target="_blank" rel="sponsored noopener" onClick={klick}>
        {anzeige.bild && <Image src={anzeige.bild.src} alt={anzeige.bild.alt[sprache]} width={300} height={200} />}
        <span className="gz-anzeige-text">
          <strong>{anzeige.titel[sprache]}</strong>
          <span>{anzeige.text[sprache]}</span>
          <span className="gz-anzeige-kunde">{anzeige.kunde}</span>
        </span>
      </a>
    </>
  );
}

/** Ruhige Werbefläche: gebuchte Anzeige oder Hinweis auf den freien Platz. `stand` sorgt für dieselbe Auswahl auf Server und Gerät. */
export function AnzeigenPlatz({ platz, sprache, stand }: { platz: Werbeplatz; sprache: Sprache; stand: string }) {
  const [tag, setTag] = useState(stand.slice(0, 10));
  const ref = useRef<HTMLElement>(null);
  const anzeige = anzeigeFuer(platz, tag);
  const id = anzeige?.id ?? 'frei';

  useEffect(() => setTag(mauritiusTag(Date.now())), []);

  useEffect(() => {
    const flaeche = ref.current;
    if (!flaeche || typeof IntersectionObserver === 'undefined') return;
    let uhr: number | undefined;
    const beobachter = new IntersectionObserver(
      ([eintrag]) => {
        window.clearTimeout(uhr);
        if (eintrag.intersectionRatio < SICHTBAR_ANTEIL) return;
        uhr = window.setTimeout(() => {
          beobachter.disconnect();
          melde(platz, 'gesehen', id);
        }, SICHTBAR_MS);
      },
      { threshold: [0, SICHTBAR_ANTEIL] },
    );
    beobachter.observe(flaeche);
    return () => {
      window.clearTimeout(uhr);
      beobachter.disconnect();
    };
  }, [platz, id]);

  const t = T[sprache];
  return (
    <aside ref={ref} className={anzeige ? 'gz-anzeige' : 'gz-anzeige gz-anzeige-frei'} aria-label={t.anzeige}>
      {anzeige ? (
        <AnzeigenKarte anzeige={anzeige} sprache={sprache} klick={() => melde(platz, 'klick', id)} />
      ) : (
        <>
          <span className="gz-anzeige-marke">{t.anzeige}</span>
          <a className="gz-anzeige-link" href={mitSprache(WERBUNG_PFAD, sprache)} onClick={() => melde(platz, 'klick', id)}>
            <span className="gz-anzeige-text">
              <strong>{t.frei}</strong>
              <span>{t.freiText}</span>
            </span>
            <span className="gz-anzeige-mehr">{t.mehr}</span>
          </a>
        </>
      )}
    </aside>
  );
}
