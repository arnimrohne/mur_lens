'use client';

import Image from 'next/image';
import { useState } from 'react';

import { dossierZiel } from '@/lib/zeitung/dossiers';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import type { Dossier, Sprache } from '@/lib/zeitung/types';

const TITEL: Record<Sprache, string> = { de: 'Gazet Morisyen erklärt', fr: 'Gazet Morisyen explique', en: 'Gazet Morisyen explains' };
const ALLE: Record<Sprache, (n: number) => string> = {
  de: (n) => `Alle ${n} Erklärvideos zeigen`,
  fr: (n) => `Voir les ${n} vidéos`,
  en: (n) => `Show all ${n} videos`,
};
const ZUERST = 3;

/** Unsere Lernvideos als Liste neben der Sendung; Klick öffnet das Dossier beim Video. */
export function ErklaerVideos({ dossiers, sprache }: { dossiers: Dossier[]; sprache: Sprache }) {
  const [alle, setzeAlle] = useState(false);
  const mitVideo = dossiers
    .filter((d) => d.video?.youtube?.[sprache] || d.video?.youtube?.de)
    .sort((a, b) => Date.parse(b.stand) - Date.parse(a.stand));
  if (mitVideo.length === 0) return null;
  return (
    <section className="gz-erklaer" aria-labelledby="h-erklaer">
      <h2 id="h-erklaer">{TITEL[sprache]}</h2>
      <ul>
        {(alle ? mitVideo : mitVideo.slice(0, ZUERST)).map((d) => {
          const bild = d.video?.vorschau?.[sprache] ?? d.video?.vorschau?.de;
          return (
            <li key={d.id}>
              <a className="gz-erklaer-karte" href={mitSprache(dossierZiel(d), sprache)}>
                <span className="gz-erklaer-bild">
                  {bild && <Image src={bild} alt="" width={320} height={180} sizes="160px" />}
                </span>
                <strong>{d.titel[sprache] || d.titel.de}</strong>
              </a>
            </li>
          );
        })}
      </ul>
      {!alle && mitVideo.length > ZUERST && (
        <button type="button" className="gz-textknopf" onClick={() => setzeAlle(true)}>{ALLE[sprache](mitVideo.length)}</button>
      )}
    </section>
  );
}
