import { dossierPfad } from '@/lib/zeitung/dossiers';
import { feiertagAnker, FEIERTAGE_DOSSIER, feiertagHeuteOderMorgen } from '@/lib/zeitung/feiertage';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Dossier, Sprache } from '@/lib/zeitung/types';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';

interface FeiertagHinweisProps {
  dossiers: Dossier[];
  jetzt: number;
  sprache: Sprache;
  texte: OberflaechenTexte;
}

/** Hinweis oben in der Ausgabe, wenn in Mauritius heute oder morgen Feiertag ist. */
export function FeiertagHinweis({ dossiers, jetzt, sprache, texte }: FeiertagHinweisProps) {
  const hinweis = feiertagHeuteOderMorgen(dossiers, jetzt);
  if (!hinweis) return null;
  const { feiertag, termin, wann } = hinweis;
  const marke = wann === 'heute' ? texte.feiertagHeute : texte.feiertagMorgen;
  return (
    <aside className="gz-feiertag" aria-label={marke}>
      <p>
        <strong>
          {marke}{sprache === 'fr' ? '\u00a0: ' : ': '}{feiertag.name[sprache]}
          {termin.hinweis && ` (${termin.hinweis[sprache]})`}.
        </strong>{' '}
        {wann === 'heute' ? texte.feiertagGeschlossen : texte.feiertagGeschlossenMorgen}{' '}
        <a href={`${mitSprache(dossierPfad(FEIERTAGE_DOSSIER), sprache)}#${feiertagAnker(feiertag.id)}`}>{texte.feiertagMehr}</a>
      </p>
    </aside>
  );
}
