'use client';

import Image from 'next/image';

import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import { tagLang, zeitKurz } from '@/lib/zeitung/sprache';
import { SEITEN_NAME } from '@/lib/zeitung/seite';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import { SPRACHEN } from '@/lib/zeitung/types';
import type { Sprache } from '@/lib/zeitung/types';

/** Monogramm „GM“ mit den Farben der Flagge (ohne Schriftzug). */
export const LOGO_PFAD = '/icons/gazet-logo.png';

interface ZeitungKopfProps {
  stand: string;
  sprache: Sprache;
  texte: OberflaechenTexte;
  waehleSprache: (sprache: Sprache) => void;
  /** Nur auf der Startseite ist der Zeitungsname die Hauptüberschrift; auf Unterseiten ist es deren Titel. */
  hauptTitel?: boolean;
  /** Heutiges Datum (Startseite); ohne Angabe gilt der Tag des Stands. */
  heute?: number;
  /** Kurzes Wetter neben dem Datum, z. B. „Port-Louis 27°, Heiter“. */
  wetter?: string;
}

export function ZeitungKopf({ stand, sprache, texte, waehleSprache, hauptTitel = false, heute, wetter }: ZeitungKopfProps) {
  const Marke = hauptTitel ? 'h1' : 'p';
  const standZeit = Date.parse(stand);

  return (
    <header className="gz-kopf">
      {/* Großes Logo mit Namen führt immer zur Startseite (das kleine Logo in der Rubrikleiste springt nach oben). */}
      <a className="gz-marke-kopf" href={mitSprache('/', sprache)}>
        <Image className="gz-logo" src={LOGO_PFAD} alt="" width={256} height={256} priority />
        <Marke className="gz-kopf-titel">
          {SEITEN_NAME}
          <small>{texte.untertitel}</small>
        </Marke>
      </a>
      <div className="gz-kopf-rechts">
        <div className="gz-sprachen" role="group" aria-label="Sprache / Langue / Language">
          {SPRACHEN.map((kuerzel) => (
            <button
              key={kuerzel}
              type="button"
              lang={kuerzel}
              aria-pressed={kuerzel === sprache}
              onClick={() => waehleSprache(kuerzel)}
            >
              {kuerzel.toUpperCase()}
            </button>
          ))}
        </div>
        <div className="gz-datumszeile">
          {Number.isNaN(standZeit) ? (
            texte.keineAusgabe
          ) : (
            <>
              <b>{tagLang(heute ?? standZeit, sprache)}</b>
              {wetter && <span className="gz-kopf-wetter">{wetter}</span>}
              <br />
              <time dateTime={stand}>{texte.stand(zeitKurz(standZeit, sprache))}</time>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
