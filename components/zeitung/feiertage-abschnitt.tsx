'use client';

import { useEffect, useState } from 'react';

import { feiertagAnker, tagInMauritius, terminZeitpunkt } from '@/lib/zeitung/feiertage';
import { tagLang } from '@/lib/zeitung/sprache';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Dossier, Sprache } from '@/lib/zeitung/types';

interface FeiertageAbschnittProps {
  dossier: Dossier;
  sprache: Sprache;
  texte: OberflaechenTexte;
}

/** Feiertags-Dossier: die nächsten Termine und alle Feiertage mit Hintergrund. */
export function FeiertageAbschnitt({ dossier, sprache, texte }: FeiertageAbschnittProps) {
  // Erst mit dem Stand des Dossiers rechnen (gleiches HTML auf Server und Browser), dann mit dem heutigen Tag.
  const [heute, setzeHeute] = useState(() => tagInMauritius(Date.parse(dossier.stand) || 0));
  useEffect(() => setzeHeute(tagInMauritius(Date.now())), []);

  const feiertage = dossier.feiertage ?? [];
  const name = new Map(feiertage.map((f) => [f.id, f.name[sprache]]));
  const kommende = (dossier.termine ?? []).filter((t) => t.datum >= heute).slice(0, 18);
  if (feiertage.length === 0) return null;

  return (
    <>
      {kommende.length > 0 && (
        <section className="gz-dossier-abschnitt" id="termine">
          <h2>{texte.feiertageTermine}</h2>
          <ol className="gz-termine">
            {kommende.map((t) => (
              <li key={t.datum} className={t.datum === heute ? 'gz-termin-heute' : undefined}>
                <time dateTime={t.datum}>{tagLang(terminZeitpunkt(t.datum), sprache)}</time>
                <a href={`#${feiertagAnker(t.feiertag)}`}>{name.get(t.feiertag)}</a>
                {t.hinweis && <span className="gz-termin-zusatz">{t.hinweis[sprache]}</span>}
                {t.vorlaeufig && <span className="gz-termin-vorlaeufig">{texte.feiertagVorlaeufig}</span>}
              </li>
            ))}
          </ol>
        </section>
      )}
      <section className="gz-dossier-abschnitt">
        <h2>{texte.feiertageAlle}</h2>
        <div className="gz-feiertage">
          {feiertage.map((f) => (
            <article key={f.id} id={feiertagAnker(f.id)} className={`gz-feiertag-eintrag gz-feiertag-${f.gruppe}`}>
              <h3>{f.name[sprache]}</h3>
              <p className="gz-feiertag-meta">
                <span className="gz-feiertag-gruppe">{texte.feiertagGruppen[f.gruppe]}</span>
                {f.kalender && <span>{f.kalender[sprache]}</span>}
              </p>
              {f.hintergrund ? (
                f.hintergrund[sprache].split(/\n\s*\n/).map((absatz) => <p key={absatz.slice(0, 40)}>{absatz.trim()}</p>)
              ) : (
                <p>{f.text[sprache]}</p>
              )}
              {f.wer && (
                <p className="gz-feiertag-wer">
                  <strong>{texte.feiertagWer}:</strong> {f.wer[sprache]}
                </p>
              )}
              {f.quelle && (
                <a className="gz-dossier-quelle" href={f.quelle} target="_blank" rel="noopener noreferrer">
                  {texte.quelleLink}
                </a>
              )}
            </article>
          ))}
        </div>
      </section>
    </>
  );
}
