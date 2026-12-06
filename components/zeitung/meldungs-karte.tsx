'use client';

import { useId, useMemo, useState } from 'react';

import { inselForm, projiziere } from '@/lib/zeitung/karte';
import { auseinander } from '@/lib/zeitung/karten-meldungen';
import type { KartenMeldungen, KartenPunkt } from '@/lib/zeitung/karten-meldungen';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import { meldungText, tagLang } from '@/lib/zeitung/sprache';
import { themaPfad } from '@/lib/zeitung/teilen';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { InselId, RubrikId, Sprache } from '@/lib/zeitung/types';

interface KartenTexte {
  titel: string;
  unter: (tage: number) => string;
  landesweit: (n: number) => string;
  meldungen: (n: number) => string;
  bilanz: (meldungen: number, orte: number) => string;
  inseln: Record<InselId, string>;
  entfernung: Record<'rodrigues' | 'reunion', string>;
  mehr: (n: number) => string;
}

const T: Record<Sprache, KartenTexte> = {
  de: {
    titel: 'Wo es passiert',
    unter: (tage) => `Meldungen der letzten ${tage} Tage – Ort antippen`,
    landesweit: (n) => `Dazu ${n} ${n === 1 ? 'Thema' : 'Themen'}, die das ganze Land betreffen.`,
    meldungen: (n) => `${n} ${n === 1 ? 'Meldung' : 'Meldungen'}`,
    bilanz: (m, o) => `${m} ${m === 1 ? 'Meldung' : 'Meldungen'} an ${o} ${o === 1 ? 'Ort' : 'Orten'}`,
    inseln: { mauritius: 'Mauritius', rodrigues: 'Rodrigues', reunion: 'La Réunion' },
    entfernung: { rodrigues: 'rund 560 km östlich', reunion: 'rund 175 km südwestlich' },
    mehr: (n) => `und ${n} weitere`,
  },
  fr: {
    titel: 'Où ça se passe',
    unter: (tage) => `Les infos des ${tage} derniers jours – touchez un lieu`,
    landesweit: (n) => `Et ${n} ${n === 1 ? 'sujet qui concerne' : 'sujets qui concernent'} tout le pays.`,
    meldungen: (n) => `${n} ${n === 1 ? 'info' : 'infos'}`,
    bilanz: (m, o) => `${m} ${m === 1 ? 'info' : 'infos'} dans ${o} ${o === 1 ? 'lieu' : 'lieux'}`,
    inseln: { mauritius: 'Maurice', rodrigues: 'Rodrigues', reunion: 'La Réunion' },
    entfernung: { rodrigues: 'à env. 560 km à l’est', reunion: 'à env. 175 km au sud-ouest' },
    mehr: (n) => `et ${n} de plus`,
  },
  en: {
    titel: 'Where it happens',
    unter: (tage) => `Stories from the last ${tage} days – tap a place`,
    landesweit: (n) => `Plus ${n} ${n === 1 ? 'story' : 'stories'} affecting the whole country.`,
    meldungen: (n) => `${n} ${n === 1 ? 'story' : 'stories'}`,
    bilanz: (m, o) => `${m} ${m === 1 ? 'story' : 'stories'} in ${o} ${o === 1 ? 'place' : 'places'}`,
    inseln: { mauritius: 'Mauritius', rodrigues: 'Rodrigues', reunion: 'Réunion' },
    entfernung: { rodrigues: 'about 560 km east', reunion: 'about 175 km south-west' },
    mehr: (n) => `and ${n} more`,
  },
};

/** Orientierungs-Orte (nur Beschriftung) je Insel: Name, Länge, Breite, Ausrichtung der Schrift. */
const ORIENTIERUNG: Record<InselId, [string, number, number, 'start' | 'end'][]> = {
  mauritius: [
    ['Port-Louis', 57.5012, -20.1609, 'end'],
    ['Grand-Baie', 57.5807, -20.013, 'start'],
    ['Curepipe', 57.5259, -20.3163, 'start'],
    ['Mahébourg', 57.7, -20.4081, 'end'],
    ['Le Morne', 57.314, -20.456, 'start'],
  ],
  rodrigues: [['Port-Mathurin', 63.4167, -19.6833, 'start']],
  reunion: [['Saint-Denis', 55.4481, -20.8789, 'start'], ['Saint-Pierre', 55.4781, -21.3393, 'start']],
};

/** Gradnetz der Hauptinsel (nur Mauritius). */
const BREITEN = [-20.0, -20.25, -20.5];
const LAENGEN = [57.4, 57.6, 57.8];

const TAG_MS = 86_400_000;

function grad(wert: number, pos: string, neg: string) {
  const a = Math.abs(wert);
  const g = Math.floor(a);
  const m = Math.round((a - g) * 60);
  return `${g}°${m ? `${String(m).padStart(2, '0')}′` : ''}${wert < 0 ? neg : pos}`;
}

function Insel({ insel, punkte, gewaehlt, waehle, jetzt, klein = false }: {
  insel: InselId;
  punkte: KartenPunkt[];
  gewaehlt?: string;
  waehle: (s: string) => void;
  jetzt: number;
  klein?: boolean;
}) {
  const id = useId().replace(/:/g, '');
  const form = inselForm(insel);
  const mitte = { x: form.breite / 2, y: form.hoehe / 2 };
  const verhaeltnis = form.hoehe / form.breite;
  // Abstand in Prozent der Breite; auf der Höhe nach Seitenverhältnis umgerechnet, damit er rund bleibt.
  const lagen = auseinander(
    punkte.map((p) => ({
      x: p.nadel ? (p.nadel.x / form.breite) * 100 : 50,
      y: p.nadel ? (p.nadel.y / form.hoehe) * 100 * verhaeltnis : 50 * verhaeltnis,
    })),
    klein ? 16 : 10,
  ).map((l) => ({ x: Math.min(97, Math.max(3, l.x)), y: Math.min(97, Math.max(3, l.y / verhaeltnis)) }));
  const ring = (s: number) => `translate(${mitte.x} ${mitte.y}) scale(${s}) translate(${-mitte.x} ${-mitte.y})`;
  const schrift = klein ? 7 : 2.7;
  // Orientierungs-Orte nur auf der Hauptinsel und nur, wo keine Nadel sie verdeckt.
  const nadeln = lagen.map((l) => ({ x: (l.x / 100) * form.breite, y: (l.y / 100) * form.hoehe }));
  const orte = klein
    ? []
    : ORIENTIERUNG[insel]
        .map(([name, lon, lat, anker]) => [name, projiziere(insel, lon, lat), anker] as const)
        .filter(([, p]) => nadeln.every((n) => Math.hypot(n.x - p.x, n.y - p.y) > 7));

  return (
    <div className={klein ? 'gz-mk-insel gz-mk-klein' : 'gz-mk-insel'} style={{ aspectRatio: `${form.breite} / ${form.hoehe}` }}>
      <svg viewBox={`0 0 ${form.breite.toFixed(1)} ${form.hoehe.toFixed(1)}`} aria-hidden="true">
        <defs>
          <linearGradient id={`land-${id}`} x1="0" y1="0" x2="0.4" y2="1">
            <stop offset="0" stopColor="var(--mk-land-hell)" />
            <stop offset="1" stopColor="var(--mk-land-dunkel)" />
          </linearGradient>
          <clipPath id={`clip-${id}`}>
            <path d={form.pfad} />
          </clipPath>
        </defs>
        {!klein && (
          <g className="gz-mk-gradnetz">
            {BREITEN.map((lat) => {
              const y = projiziere(insel, 57.5, lat).y;
              return (
                <g key={lat}>
                  <line x1={-50} x2={form.breite + 50} y1={y} y2={y} />
                  <text x={form.breite + 7} y={y - 0.8} textAnchor="end">{grad(lat, 'N', 'S')}</text>
                </g>
              );
            })}
            {LAENGEN.map((lon) => {
              const x = projiziere(insel, lon, -20.2).x;
              return (
                <g key={lon}>
                  <line y1={-50} y2={form.hoehe + 50} x1={x} x2={x} />
                  <text x={x + 0.8} y={form.hoehe + 1.5}>{grad(lon, 'E', 'W')}</text>
                </g>
              );
            })}
          </g>
        )}
        {/* Lagune und Riff: weiche Säume um die Küste, gestrichelte Riffkante */}
        <path className="gz-mk-lagune" d={form.pfad} strokeWidth={klein ? 22 : 9} />
        <path className="gz-mk-lagune gz-mk-lagune-innen" d={form.pfad} strokeWidth={klein ? 11 : 4.5} />
        <path className="gz-mk-riff" d={form.pfad} transform={ring(klein ? 1.14 : 1.06)} strokeWidth={klein ? 1.2 : 0.45} />
        <path className="gz-mk-land" d={form.pfad} fill={`url(#land-${id})`} />
        {/* Höhenlinien: verkleinerte Umrisse zur Inselmitte */}
        <g clipPath={`url(#clip-${id})`} className="gz-mk-hoehen">
          {[0.78, 0.56, 0.34].map((s) => (
            <path key={s} d={form.pfad} transform={ring(s)} strokeWidth={klein ? 1 : 0.35} />
          ))}
        </g>
        <path className="gz-mk-kueste" d={form.pfad} strokeWidth={klein ? 1.6 : 0.6} />
        <g className="gz-mk-orte" fontSize={schrift}>
          {orte.map(([name, p, anker]) => {
            return (
              <g key={name}>
                <circle cx={p.x} cy={p.y} r={klein ? 1.6 : 0.6} />
                <text x={p.x + (anker === 'start' ? 1.6 : -1.6) * (klein ? 2.4 : 1)} y={p.y + schrift * 0.35} textAnchor={anker}>
                  {name}
                </text>
              </g>
            );
          })}
        </g>
      </svg>
      {punkte.map((p, i) => {
        const { x, y } = lagen[i];
        const neu = jetzt - Date.parse(p.themen[0].aktualisiert) < TAG_MS;
        const aktiv = gewaehlt === p.schluessel;
        return (
          <button
            key={p.schluessel}
            type="button"
            className={`gz-mk-punkt gz-mk-${p.themen[0].rubrik}${aktiv ? ' gz-mk-aktiv' : ''}${neu ? ' gz-mk-neu' : ''}`}
            style={{ left: `${x}%`, top: `${y}%`, '--groesse': `${Math.min(42, 22 + (p.themen.length - 1) * 5)}px`, '--verzug': `${i * 70}ms` } as React.CSSProperties}
            aria-pressed={aktiv}
            aria-label={`${p.name}: ${p.themen.length}`}
            onClick={() => waehle(p.schluessel)}
          >
            {p.themen.length > 1 ? p.themen.length : ''}
            {aktiv && !klein && <span className="gz-mk-schild" aria-hidden="true">{p.name}</span>}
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
  const rubriken = useMemo(() => {
    const zaehler = new Map<RubrikId, number>();
    for (const p of karte.punkte) for (const th of p.themen) zaehler.set(th.rubrik, (zaehler.get(th.rubrik) ?? 0) + 1);
    return [...zaehler.entries()].sort((a, b) => b[1] - a[1]);
  }, [karte.punkte]);
  if (sortiert.length === 0) return null;
  const punkt = sortiert.find((p) => p.schluessel === gewaehlt) ?? sortiert[0];
  const aufInsel = (insel: InselId) => sortiert.filter((p) => p.insel === insel);
  const meldungen = sortiert.reduce((summe, p) => summe + p.themen.length, 0);

  return (
    <section className="gz-mk" aria-labelledby="h-karte">
      <div className="gz-erklaer-kopf">
        <h2 id="h-karte" className="gz-abschnitt-titel">{t.titel}</h2>
        <span className="gz-erklaer-unter">{t.unter(karte.tage)}</span>
      </div>
      <div className="gz-mk-buehne">
        <div className="gz-mk-leiste">
          <strong>{t.bilanz(meldungen, sortiert.length)}</strong>
          <ul className="gz-mk-legende">
            {rubriken.map(([rubrik, n]) => (
              <li key={rubrik} className={`gz-mk-${rubrik}`}>
                <span aria-hidden="true" />
                {texte.rubriken[rubrik].kurz} <em>{n}</em>
              </li>
            ))}
          </ul>
        </div>
        <div className="gz-mk-raster">
          <div className="gz-mk-meer">
            <span className="gz-mk-nord" aria-hidden="true">N</span>
            <Insel insel="mauritius" punkte={aufInsel('mauritius')} gewaehlt={punkt.schluessel} waehle={setzeGewaehlt} jetzt={jetzt} />
          </div>
          <div className="gz-mk-nebeninseln">
            {(['rodrigues', 'reunion'] as const).map((insel) => (
              <figure key={insel} className="gz-mk-meer">
                <Insel insel={insel} punkte={aufInsel(insel)} gewaehlt={punkt.schluessel} waehle={setzeGewaehlt} jetzt={jetzt} klein />
                <figcaption>
                  <strong>{t.inseln[insel]}</strong>
                  <span>{t.entfernung[insel]}</span>
                </figcaption>
              </figure>
            ))}
          </div>
          <div className="gz-mk-liste" aria-live="polite">
            <h3>
              <span className={`gz-mk-ortpunkt gz-mk-${punkt.themen[0].rubrik}`} aria-hidden="true" />
              {punkt.name}
              <small>{t.meldungen(punkt.themen.length)}</small>
            </h3>
            <ul>
              {punkt.themen.slice(0, 5).map((thema) => (
                <li key={thema.id} className={`gz-mk-${thema.rubrik}`}>
                  <time dateTime={thema.aktualisiert}>
                    {tagLang(Date.parse(thema.aktualisiert), sprache)} · {texte.rubriken[thema.rubrik].kurz}
                  </time>
                  <a href={mitSprache(themaPfad(thema.id), sprache)}>{meldungText(thema.updates[0], 'titel', sprache)}</a>
                </li>
              ))}
            </ul>
            {punkt.themen.length > 5 && <p className="gz-mk-mehr">{t.mehr(punkt.themen.length - 5)}</p>}
            {karte.landesweit > 0 && <p className="gz-mk-landesweit">{t.landesweit(karte.landesweit)}</p>}
          </div>
        </div>
      </div>
    </section>
  );
}
