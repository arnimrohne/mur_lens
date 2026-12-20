import Image from 'next/image';

import { dossierZiel } from '@/lib/zeitung/dossiers';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import type { Dossier, Sprache } from '@/lib/zeitung/types';

import { ErklaerSpur } from './erklaer-spur';

const TITEL: Record<Sprache, string> = { de: 'Gazet Morisyen erklärt', fr: 'Gazet Morisyen explique', en: 'Gazet Morisyen explains' };
const BLAETTERN: Record<Sprache, { zurueck: string; weiter: string }> = {
  de: { zurueck: 'Zurück', weiter: 'Weiter' },
  fr: { zurueck: 'Précédent', weiter: 'Suivant' },
  en: { zurueck: 'Back', weiter: 'Next' },
};
const UNTER: Record<Sprache, string> = {
  de: 'Hintergründe in wenigen Minuten – als Video',
  fr: "Le contexte en quelques minutes – en vidéo",
  en: 'The background in a few minutes – on video',
};

/** Unsere Lernvideos als Leiste mit eigenen Vorschaubildern; Klick öffnet das Dossier beim Video. */
export function ErklaerVideos({ dossiers, sprache }: { dossiers: Dossier[]; sprache: Sprache }) {
  const mitVideo = dossiers
    .filter((d) => d.video?.youtube?.[sprache] || d.video?.youtube?.de)
    .sort((a, b) => Date.parse(b.stand) - Date.parse(a.stand));
  if (mitVideo.length === 0) return null;
  return (
    <section className="gz-erklaer" aria-labelledby="h-erklaer">
      <div className="gz-erklaer-kopf">
        <h2 id="h-erklaer" className="gz-abschnitt-titel">{TITEL[sprache]}</h2>
        <span className="gz-erklaer-unter">{UNTER[sprache]}</span>
      </div>
      <ErklaerSpur zurueck={BLAETTERN[sprache].zurueck} weiter={BLAETTERN[sprache].weiter}>
        {mitVideo.map((d) => {
          const bild = d.video?.vorschau?.[sprache] ?? d.video?.vorschau?.de;
          return (
            <a key={d.id} className="gz-erklaer-karte" href={mitSprache(dossierZiel(d), sprache)}>
              <span className="gz-erklaer-bild">
                {bild ? (
                  <Image src={bild} alt="" width={640} height={360} sizes="(max-width: 760px) 78vw, 340px" />
                ) : (
                  <span className={`gz-erklaer-platzhalter gz-farbe-${d.rubrik}`} />
                )}
                <span className="gz-play-gross" aria-hidden="true" />
              </span>
              <strong>{d.titel[sprache] || d.titel.de}</strong>
            </a>
          );
        })}
      </ErklaerSpur>
    </section>
  );
}
