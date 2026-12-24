'use client';

import { useDossiers } from './dossier-kontext';
import { TeilenLeiste } from './teilen-leiste';
import { dossierFuerThema, dossierZiel } from '@/lib/zeitung/dossiers';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import { meldungText, meldungZeit } from '@/lib/zeitung/sprache';
import { themaPfad } from '@/lib/zeitung/teilen';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Sprache, Thema } from '@/lib/zeitung/types';

interface AufmacherProps {
  /** Top-Themen, das aktuelle zuerst. */
  themen: Thema[];
  /** Weitere Themen daneben, falls es weniger als drei andere Top-Themen gibt. */
  weitere: Thema[];
  sprache: Sprache;
  texte: OberflaechenTexte;
}

function Meta({ thema, sprache, texte }: { thema: Thema; sprache: Sprache; texte: OberflaechenTexte }) {
  const neueste = thema.updates[0];
  return (
    <div className={`gz-themenzeile gz-t-${thema.rubrik}`}>
      <strong>{texte.rubriken[thema.rubrik].kurz}</strong>
      <time dateTime={neueste.zeit}>{meldungZeit(neueste, sprache)}</time>
    </div>
  );
}

/** Aufmacher groß, daneben drei weitere Themen. */
export function Aufmacher({ themen, weitere, sprache, texte }: AufmacherProps) {
  const [erstes, ...andere] = themen;
  const dossier = dossierFuerThema(erstes, useDossiers());
  const neueste = erstes.updates[0];
  const titel = meldungText(neueste, 'titel', sprache);
  const anriss = meldungText(neueste, 'text', sprache).split(/\n\s*\n/)[0] ?? '';
  const pfad = mitSprache(themaPfad(erstes.id), sprache);
  const anzahl = erstes.updates.length;

  return (
    <section className="gz-auf" aria-labelledby="h-top">
      <h2 id="h-top" className="gz-nur-vorlesen">{texte.topThemen}</h2>
      <article className="gz-auf-haupt" id={`thema-${erstes.id}`}>
        <Meta thema={erstes} sprache={sprache} texte={texte} />
        <h3><a href={pfad}>{titel}</a></h3>
        <p>{anriss}</p>
        <div className="gz-auf-links">
          <a href={pfad}>{texte.weiterlesen.replace(/\s*→$/, '')}{anzahl > 1 && ` (${texte.staende(anzahl)})`}</a>
          {dossier && (
            <a href={mitSprache(dossierZiel(dossier), sprache)}>
              {dossier.video ? texte.hintergrundVideo : texte.hintergrund}: {dossier.titel[sprache]}
            </a>
          )}
        </div>
        <TeilenLeiste themaId={erstes.id} titel={titel} sprache={sprache} texte={texte} />
      </article>
      {andere.length + weitere.length > 0 && (
        <div className="gz-auf-neben">
          {[...andere, ...weitere].map((thema) => (
            // Nur Top-Themen tragen hier den Anker; die übrigen stehen weiter unten in ihrer Rubrik.
            <article key={thema.id} id={andere.includes(thema) ? `thema-${thema.id}` : undefined}>
              <Meta thema={thema} sprache={sprache} texte={texte} />
              <h3><a href={mitSprache(themaPfad(thema.id), sprache)}>{meldungText(thema.updates[0], 'titel', sprache)}</a></h3>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
