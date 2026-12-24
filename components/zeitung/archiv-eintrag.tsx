import { meldungText, meldungZeit } from '@/lib/zeitung/sprache';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import { themaPfad } from '@/lib/zeitung/teilen';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Sprache, Thema } from '@/lib/zeitung/types';

/** Ein Thema im Archiv: Datum und Schlagzeile als Link auf die Themenseite (dort stehen alle Meldungen). */
export function ArchivEintrag({ thema, sprache, texte }: { thema: Thema; sprache: Sprache; texte: OberflaechenTexte }) {
  const neueste = thema.updates[0];
  if (!neueste) return null;
  return (
    <li className="gz-archiv-eintrag">
      <span className="gz-zu-datum">{meldungZeit(neueste, sprache)}</span>
      <a className="gz-zu-titel" href={mitSprache(themaPfad(thema.id), sprache)}>
        {thema.warTop && <span className="gz-marke gz-marke-top">{texte.aufmacher}</span>}
        {meldungText(neueste, 'titel', sprache)}
      </a>
    </li>
  );
}
