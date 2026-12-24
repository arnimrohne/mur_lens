'use client';

import { useId, useMemo, useState } from 'react';

import { inselForm } from '@/lib/zeitung/karte';
import { auseinander, beschriftung } from '@/lib/zeitung/karten-meldungen';
import type { KartenMeldungen, KartenPunkt } from '@/lib/zeitung/karten-meldungen';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import { meldungText, tagKurz } from '@/lib/zeitung/sprache';
import { themaPfad } from '@/lib/zeitung/teilen';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { InselId, Sprache } from '@/lib/zeitung/types';

interface KartenTexte {
  titel: string;
  landesweit: (n: number) => string;
  meldungen: (n: number) => string;
  bilanz: (meldungen: number, orte: number, tage: number) => string;
  inseln: Record<InselId, string>;
  entfernung: Record<'rodrigues' | 'reunion', string>;
  mehr: (n: number) => string;
}

const T: Record<Sprache, KartenTexte> = {
  de: {
    titel: 'Wo es passiert',
    landesweit: (n) => `Dazu ${n} ${n === 1 ? 'Thema' : 'Themen'}, die das ganze Land betreffen.`,
    meldungen: (n) => `${n} ${n === 1 ? 'Meldung' : 'Meldungen'}`,
    bilanz: (m, o, tage) => `${m} ${m === 1 ? 'Meldung' : 'Meldungen'} an ${o} ${o === 1 ? 'Ort' : 'Orten'} in den letzten ${tage} Tagen`,
    inseln: { mauritius: 'Mauritius', rodrigues: 'Rodrigues', reunion: 'La Réunion' },
    entfernung: { rodrigues: 'rund 560 km östlich', reunion: 'rund 175 km südwestlich' },
    mehr: (n) => `und ${n} weitere`,
  },
  fr: {
    titel: 'Où ça se passe',
    landesweit: (n) => `Et ${n} ${n === 1 ? 'sujet qui concerne' : 'sujets qui concernent'} tout le pays.`,
    meldungen: (n) => `${n} ${n === 1 ? 'info' : 'infos'}`,
    bilanz: (m, o, tage) => `${m} ${m === 1 ? 'info' : 'infos'} dans ${o} ${o === 1 ? 'lieu' : 'lieux'} ces ${tage} derniers jours`,
    inseln: { mauritius: 'Maurice', rodrigues: 'Rodrigues', reunion: 'La Réunion' },
    entfernung: { rodrigues: 'à env. 560 km à l’est', reunion: 'à env. 175 km au sud-ouest' },
    mehr: (n) => `et ${n} de plus`,
  },
  en: {
    titel: 'Where it happens',
    landesweit: (n) => `Plus ${n} ${n === 1 ? 'story' : 'stories'} affecting the whole country.`,
    meldungen: (n) => `${n} ${n === 1 ? 'story' : 'stories'}`,
    bilanz: (m, o, tage) => `${m} ${m === 1 ? 'story' : 'stories'} in ${o} ${o === 1 ? 'place' : 'places'} in the last ${tage} days`,
    inseln: { mauritius: 'Mauritius', rodrigues: 'Rodrigues', reunion: 'Réunion' },
    entfernung: { rodrigues: 'about 560 km east', reunion: 'about 175 km south-west' },
    mehr: (n) => `and ${n} more`,
  },
};

/** Umriss mit Lagune und Höhenlinien; die Meldungen liegen als Knöpfe darüber. */
function Insel({ insel, punkte, name, gewaehlt, waehle, klein = false }: {
  insel: InselId;
  punkte: KartenPunkt[];
  name: (punkt: KartenPunkt) => string;
  gewaehlt?: string;
  waehle: (s: string) => void;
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
    klein ? 26 : 11,
  );
  const seiten = beschriftung(lagen, punkte.map(name));
  const ring = (s: number) => `translate(${mitte.x} ${mitte.y}) scale(${s}) translate(${-mitte.x} ${-mitte.y})`;

  return (
    <div className={klein ? 'gz-mk-insel gz-mk-klein' : 'gz-mk-insel'} style={{ aspectRatio: `${form.breite} / ${form.hoehe}` }}>
      <svg viewBox={`0 0 ${form.breite.toFixed(1)} ${form.hoehe.toFixed(1)}`} aria-hidden="true">
        <defs>
          <clipPath id={`clip-${id}`}>
            <path d={form.pfad} />
          </clipPath>
        </defs>
        <path className="gz-mk-lagune" d={form.pfad} strokeWidth={klein ? 26 : 11} />
        <path className="gz-mk-lagune gz-mk-lagune-innen" d={form.pfad} strokeWidth={klein ? 13 : 5.5} />
        <path className="gz-mk-land" d={form.pfad} strokeWidth={klein ? 1.4 : 0.5} />
        <g clipPath={`url(#clip-${id})`} className="gz-mk-hoehen">
          {[0.78, 0.56, 0.34].map((s) => (
            <path key={s} d={form.pfad} transform={ring(s)} strokeWidth={klein ? 1 : 0.35} />
          ))}
        </g>
      </svg>
      {punkte.map((p, i) => {
        const aktiv = gewaehlt === p.schluessel;
        const anzahl = p.themen.length;
        return (
          <button
            key={p.schluessel}
            type="button"
            className={`gz-mk-punkt${anzahl > 1 ? ' gz-mk-mehrere' : ''}`}
            style={{ left: `${Math.min(97, Math.max(3, lagen[i].x))}%`, top: `${Math.min(97, Math.max(3, lagen[i].y / verhaeltnis))}%` }}
            aria-pressed={aktiv}
            aria-label={`${name(p)}: ${anzahl}`}
            onClick={() => waehle(p.schluessel)}
          >
            <span className="gz-mk-kreis">{anzahl > 1 ? anzahl : ''}</span>
            {!klein && seiten[i] && <span className={`gz-mk-name gz-mk-${seiten[i]}`} aria-hidden="true">{name(p)}</span>}
          </button>
        );
      })}
    </div>
  );
}

/** Meldungen nach Ort: helle Karte über die ganze Breite, im dunklen Design des Geräts dunkel. */
export function MeldungsKarte({ karte, sprache, texte }: { karte: KartenMeldungen; sprache: Sprache; texte: OberflaechenTexte }) {
  const t = T[sprache];
  // Ort mit den meisten Meldungen zuerst, bei Gleichstand der neueste.
  const sortiert = useMemo(
    () => [...karte.punkte].sort((a, b) => b.themen.length - a.themen.length || Date.parse(b.themen[0].aktualisiert) - Date.parse(a.themen[0].aktualisiert)),
    [karte.punkte],
  );
  const [gewaehlt, setzeGewaehlt] = useState<string | undefined>();
  if (sortiert.length === 0) return null;
  const punkt = sortiert.find((p) => p.schluessel === gewaehlt) ?? sortiert[0];
  const aufInsel = (insel: InselId) => sortiert.filter((p) => p.insel === insel);
  const name = (p: KartenPunkt) => (p.nadel ? p.name : t.inseln[p.insel]);
  const meldungen = sortiert.reduce((summe, p) => summe + p.themen.length, 0);

  return (
    <section className="gz-mk" aria-labelledby="h-karte">
      <div className="gz-titelzeile">
        <h2 id="h-karte">{t.titel}</h2>
        <span>{t.bilanz(meldungen, sortiert.length, karte.tage)}</span>
      </div>
      <div className="gz-mk-raster">
        <div className="gz-mk-haupt">
          <Insel insel="mauritius" punkte={aufInsel('mauritius')} name={name} gewaehlt={punkt.schluessel} waehle={setzeGewaehlt} />
        </div>
        <div className="gz-mk-nebeninseln">
          {(['rodrigues', 'reunion'] as const).map((insel) => (
            <figure key={insel}>
              <Insel insel={insel} punkte={aufInsel(insel)} name={name} gewaehlt={punkt.schluessel} waehle={setzeGewaehlt} klein />
              <figcaption>
                <strong>{t.inseln[insel]}</strong>
                <span>{t.entfernung[insel]}</span>
              </figcaption>
            </figure>
          ))}
        </div>
        <div className="gz-mk-liste" aria-live="polite">
          <h3>
            {name(punkt)}
            <small>{t.meldungen(punkt.themen.length)}</small>
          </h3>
          <ul>
            {punkt.themen.slice(0, 5).map((thema) => (
              <li key={thema.id}>
                <div className={`gz-themenzeile gz-t-${thema.rubrik}`}>
                  <strong>{texte.rubriken[thema.rubrik].kurz}</strong>
                  <time dateTime={thema.aktualisiert}>{tagKurz(Date.parse(thema.aktualisiert), sprache)}</time>
                </div>
                <a href={mitSprache(themaPfad(thema.id), sprache)}>{meldungText(thema.updates[0], 'titel', sprache)}</a>
              </li>
            ))}
          </ul>
          <p>
            {punkt.themen.length > 5 && `${t.mehr(punkt.themen.length - 5)}. `}
            {karte.landesweit > 0 && t.landesweit(karte.landesweit)}
          </p>
        </div>
      </div>
    </section>
  );
}
