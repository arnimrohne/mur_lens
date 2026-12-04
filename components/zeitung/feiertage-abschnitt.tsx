'use client';

import { useEffect, useState } from 'react';

import { FeiertagVideo } from './dossier-video';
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
              {f.video && <FeiertagVideo video={f.video} sprache={sprache} texte={texte} name={f.name[sprache]} />}
              {f.hintergrund ? (
                f.hintergrund[sprache].split(/\n\s*\n/).map((absatz) => <p key={absatz.slice(0, 40)}>{absatz.trim()}</p>)
              ) : (
                <p>{f.text[sprache]}</p>
              )}
              <dl className="gz-feiertag-fakten">
                {f.wer && (
                  <div>
                    <dt>{texte.feiertagWer}</dt>
                    <dd>{f.wer[sprache]}</dd>
                  </div>
                )}
                {f.wo && (
                  <div>
                    <dt>{texte.feiertagWo}</dt>
                    <dd>{f.wo[sprache]}</dd>
                  </div>
                )}
                {f.traeger && (
                  <div>
                    <dt>{texte.feiertagTraeger}</dt>
                    <dd>{f.traeger[sprache]}</dd>
                  </div>
                )}
              </dl>
              <p className="gz-feiertag-quellen">
                {texte.feiertagQuellen}:{' '}
                {[...(f.quelle ? [{ name: new URL(f.quelle).hostname.replace(/^www\./, ''), url: f.quelle }] : []), ...(f.quellen ?? [])].map((q, i) => (
                  <span key={q.url}>
                    {i > 0 && ' · '}
                    <a href={q.url} target="_blank" rel="noopener noreferrer">{q.name}</a>
                  </span>
                ))}
              </p>
            </article>
          ))}
        </div>
      </section>
    </>
  );
}
