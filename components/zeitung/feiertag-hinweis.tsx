import { dossierPfad } from '@/lib/zeitung/dossiers';
import { feiertagAm, feiertagAnker, FEIERTAGE_DOSSIER, tagInMauritius } from '@/lib/zeitung/feiertage';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Dossier, Sprache } from '@/lib/zeitung/types';

interface FeiertagHinweisProps {
  dossiers: Dossier[];
  jetzt: number;
  sprache: Sprache;
  texte: OberflaechenTexte;
}

/** Hinweis oben in der Ausgabe, wenn in Mauritius gerade Feiertag ist. */
export function FeiertagHinweis({ dossiers, jetzt, sprache, texte }: FeiertagHinweisProps) {
  const treffer = feiertagAm(dossiers, tagInMauritius(jetzt));
  if (!treffer) return null;
  const { feiertag, termin } = treffer;
  return (
    <aside className="gz-feiertag" aria-label={texte.feiertagHeute}>
      <span className="gz-feiertag-marke">{texte.feiertagHeute}</span>
      <strong className="gz-feiertag-name">
        {feiertag.name[sprache]}
        {termin.hinweis && <span className="gz-feiertag-zusatz"> · {termin.hinweis[sprache]}</span>}
      </strong>
      <p>{feiertag.text[sprache]}</p>
      <p className="gz-feiertag-geschlossen">{texte.feiertagGeschlossen}</p>
      <a href={`${dossierPfad(FEIERTAGE_DOSSIER)}#${feiertagAnker(feiertag.id)}`}>{texte.feiertagMehr} →</a>
    </aside>
  );
}
