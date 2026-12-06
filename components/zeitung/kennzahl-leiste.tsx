'use client';

import { useEffect, useRef, useState } from 'react';

import { KennzahlSymbol } from './kennzahl-symbol';
import { kennzahlSymbol } from '@/lib/zeitung/kennzahl-symbol';
import type { Kennzahl } from '@/lib/zeitung/kennzahlen';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';

const TITEL: Record<Sprache, string> = { de: 'Mauritius in Zahlen', fr: 'Maurice en chiffres', en: 'Mauritius in numbers' };
const ART: Record<Kennzahl['art'], Record<Sprache, string>> = {
  aktuell: { de: 'Aktuell', fr: 'Actualité', en: 'Latest' },
  feiertag: { de: 'Nächster Feiertag', fr: 'Prochain jour férié', en: 'Next public holiday' },
  dossier: { de: 'Hintergrund', fr: 'Contexte', en: 'Background' },
};

/** Erste Zahl in einem Text („42,9 %“, „2.150 km“) als Wert, Nachkommastellen und Teile davor/danach. */
function zerlege(text: string, sprache: Sprache) {
  const m = /\d[\d.,   ]*\d|\d/.exec(text);
  if (!m) return null;
  const roh = m[0];
  const dezimal = sprache === 'en' ? '.' : ',';
  const ohneTausender = roh.replace(sprache === 'en' ? /,/g : /[.   ]/g, '');
  const teile = ohneTausender.split(dezimal);
  const wert = Number(teile.join('.'));
  if (!Number.isFinite(wert)) return null;
  return { vor: text.slice(0, m.index), nach: text.slice(m.index + roh.length), wert, stellen: teile[1]?.length ?? 0 };
}

/** Zahl zählt beim ersten Sichtbarwerden hoch (ohne Animation bei „Bewegung reduzieren“); Ende = Originaltext. */
function ZaehlWert({ text, sprache }: { text: string; sprache: Sprache }) {
  const ref = useRef<HTMLSpanElement>(null);
  const [anzeige, setzeAnzeige] = useState(text);
  useEffect(() => {
    const teile = zerlege(text, sprache);
    const el = ref.current;
    if (!teile || !el || typeof IntersectionObserver === 'undefined') return;
    if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return;
    const format = new Intl.NumberFormat(sprache === 'en' ? 'en-GB' : sprache, {
      minimumFractionDigits: teile.stellen,
      maximumFractionDigits: teile.stellen,
    });
    let rahmen = 0;
    const beobachter = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      beobachter.disconnect();
      const start = performance.now();
      const dauer = 1100;
      const schritt = (t: number) => {
        const p = Math.min(1, (t - start) / dauer);
        const weich = 1 - (1 - p) ** 3;
        setzeAnzeige(p < 1 ? `${teile.vor}${format.format(teile.wert * weich)}${teile.nach}` : text);
        if (p < 1) rahmen = requestAnimationFrame(schritt);
      };
      rahmen = requestAnimationFrame(schritt);
    }, { threshold: 0.4 });
    beobachter.observe(el);
    return () => {
      beobachter.disconnect();
      cancelAnimationFrame(rahmen);
    };
  }, [text, sprache]);
  return <span ref={ref}>{anzeige}</span>;
}

export function KennzahlLeiste({ zahlen, sprache }: { zahlen: Kennzahl[]; sprache: Sprache }) {
  if (zahlen.length === 0) return null;
  return (
    <section className="gz-zahlen" aria-labelledby="h-zahlen">
      <h2 id="h-zahlen" className="gz-abschnitt-titel">{TITEL[sprache]}</h2>
      <div className="gz-zahlen-raster">
        {zahlen.map((k) => (
          <a key={k.pfad + k.wert.de} className={`gz-zahl gz-zahl-${k.rubrik}`} href={mitSprache(k.pfad, sprache)}>
            <KennzahlSymbol art={kennzahlSymbol(k)} />
            <span className="gz-zahl-art">{ART[k.art][sprache]}</span>
            <strong className="gz-zahl-wert"><ZaehlWert text={k.wert[sprache] || k.wert.de} sprache={sprache} /></strong>
            <span className="gz-zahl-text">{k.text[sprache] || k.text.de}</span>
          </a>
        ))}
      </div>
    </section>
  );
}
