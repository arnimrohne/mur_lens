'use client';

import { useMemo, useState } from 'react';

import { inselForm } from '@/lib/zeitung/karte';
import { auseinander } from '@/lib/zeitung/karten-meldungen';
import type { KartenMeldungen, KartenPunkt } from '@/lib/zeitung/karten-meldungen';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import { meldungText, tagLang } from '@/lib/zeitung/sprache';
import { themaPfad } from '@/lib/zeitung/teilen';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { InselId, Sprache } from '@/lib/zeitung/types';

const T: Record<Sprache, { titel: string; unter: (tage: number) => string; landesweit: (n: number) => string; meldungen: (n: number) => string; inseln: Record<InselId, string> }> = {
  de: {
    titel: 'Wo es passiert',
    unter: (tage) => `Meldungen der letzten ${tage} Tage – Ort antippen`,
    landesweit: (n) => `Dazu ${n} ${n === 1 ? 'Thema' : 'Themen'}, die das ganze Land betreffen.`,
    meldungen: (n) => `${n} ${n === 1 ? 'Meldung' : 'Meldungen'}`,
    inseln: { mauritius: 'Mauritius', rodrigues: 'Rodrigues', reunion: 'La Réunion' },
  },
  fr: {
    titel: 'Où ça se passe',
    unter: (tage) => `Les infos des ${tage} derniers jours – touchez un lieu`,
    landesweit: (n) => `Et ${n} ${n === 1 ? 'sujet qui concerne' : 'sujets qui concernent'} tout le pays.`,
    meldungen: (n) => `${n} ${n === 1 ? 'info' : 'infos'}`,
    inseln: { mauritius: 'Maurice', rodrigues: 'Rodrigues', reunion: 'La Réunion' },
  },
  en: {
    titel: 'Where it happens',
    unter: (tage) => `Stories from the last ${tage} days – tap a place`,
    landesweit: (n) => `Plus ${n} ${n === 1 ? 'story' : 'stories'} affecting the whole country.`,
    meldungen: (n) => `${n} ${n === 1 ? 'story' : 'stories'}`,
    inseln: { mauritius: 'Mauritius', rodrigues: 'Rodrigues', reunion: 'Réunion' },
  },
};

const TAG_MS = 86_400_000;

function Insel({ insel, punkte, gewaehlt, waehle, jetzt, klein = false }: {
  insel: InselId;
  punkte: KartenPunkt[];
  gewaehlt?: string;
  waehle: (s: string) => void;
  jetzt: number;
  klein?: boolean;
}) {
  const form = inselForm(insel);
  // Abstand in Prozent der Breite; auf der Höhe nach Seitenverhältnis umgerechnet, damit er rund bleibt.
  const verhaeltnis = form.hoehe / form.breite;
  const lagen = auseinander(
    punkte.map((p) => ({
      x: p.nadel ? (p.nadel.x / form.breite) * 100 : 50,
      y: p.nadel ? (p.nadel.y / form.hoehe) * 100 * verhaeltnis : 50 * verhaeltnis,
    })),
    klein ? 16 : 10,
  ).map((l) => ({ x: Math.min(97, Math.max(3, l.x)), y: Math.min(97, Math.max(3, l.y / verhaeltnis)) }));
  return (
    <div className={klein ? 'gz-mk-insel gz-mk-klein' : 'gz-mk-insel'} style={{ aspectRatio: `${form.breite} / ${form.hoehe}` }}>
      <svg viewBox={`0 0 ${form.breite.toFixed(1)} ${form.hoehe.toFixed(1)}`} aria-hidden="true">
        <path className="gz-mk-land" d={form.pfad} />
      </svg>
      {punkte.map((p, i) => {
        const { x, y } = lagen[i];
        const neu = jetzt - Date.parse(p.themen[0].aktualisiert) < TAG_MS;
        return (
          <button
            key={p.schluessel}
            type="button"
            className={`gz-mk-punkt gz-mk-${p.themen[0].rubrik}${gewaehlt === p.schluessel ? ' gz-mk-aktiv' : ''}${neu ? ' gz-mk-neu' : ''}`}
            style={{ left: `${x}%`, top: `${y}%`, '--groesse': `${Math.min(40, 22 + (p.themen.length - 1) * 5)}px` } as React.CSSProperties}
            aria-pressed={gewaehlt === p.schluessel}
            aria-label={`${p.name}: ${p.themen.length}`}
            onClick={() => waehle(p.schluessel)}
          >
            {p.themen.length > 1 ? p.themen.length : ''}
          </button>
        );
      })}
    </div>
  );
}

export function MeldungsKarte({ karte, sprache, texte, jetzt }: { karte: KartenMeldungen; sprache: Sprache; texte: OberflaechenTexte; jetzt: number }) {
  const t = T[sprache];
  const sortiert = useMemo(
    () => [...karte.punkte].sort((a, b) => Date.parse(b.themen[0].aktualisiert) - Date.parse(a.themen[0].aktualisiert)),
    [karte.punkte],
  );
  const [gewaehlt, setzeGewaehlt] = useState<string | undefined>(sortiert[0]?.schluessel);
  if (sortiert.length === 0) return null;
  const punkt = sortiert.find((p) => p.schluessel === gewaehlt) ?? sortiert[0];
  const aufInsel = (insel: InselId) => sortiert.filter((p) => p.insel === insel);

  return (
    <section className="gz-mk" aria-labelledby="h-karte">
      <div className="gz-erklaer-kopf">
        <h2 id="h-karte" className="gz-abschnitt-titel">{t.titel}</h2>
        <span className="gz-erklaer-unter">{t.unter(karte.tage)}</span>
      </div>
      <div className="gz-mk-raster">
        <div className="gz-mk-karten">
          <Insel insel="mauritius" punkte={aufInsel('mauritius')} gewaehlt={punkt.schluessel} waehle={setzeGewaehlt} jetzt={jetzt} />
          <div className="gz-mk-nebeninseln">
            {(['rodrigues', 'reunion'] as const).map((insel) => (
              <figure key={insel}>
                <Insel insel={insel} punkte={aufInsel(insel)} gewaehlt={punkt.schluessel} waehle={setzeGewaehlt} jetzt={jetzt} klein />
                <figcaption>{t.inseln[insel]}</figcaption>
              </figure>
            ))}
          </div>
        </div>
        <div className="gz-mk-liste" aria-live="polite">
          <h3>
            {punkt.name}
            <span>{t.meldungen(punkt.themen.length)}</span>
          </h3>
          <ul>
            {punkt.themen.slice(0, 6).map((thema) => (
              <li key={thema.id}>
                <span className={`gz-farbe gz-farbe-${thema.rubrik}`} aria-hidden="true" />
                <span>
                  <time dateTime={thema.aktualisiert}>
                    {tagLang(Date.parse(thema.aktualisiert), sprache)} · {texte.rubriken[thema.rubrik].kurz}
                  </time>
                  <a href={mitSprache(themaPfad(thema.id), sprache)}>{meldungText(thema.updates[0], 'titel', sprache)}</a>
                </span>
              </li>
            ))}
          </ul>
          {karte.landesweit > 0 && <p className="gz-mk-landesweit">{t.landesweit(karte.landesweit)}</p>}
        </div>
      </div>
    </section>
  );
}
