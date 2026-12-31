import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import { tagLang } from '@/lib/zeitung/sprache';
import { themaPfad } from '@/lib/zeitung/teilen';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Sprache } from '@/lib/zeitung/types';
import type { VerwandtesThema } from '@/lib/zeitung/verwandt';

type Art = 'verwandt' | 'neueste';

const TITEL: Record<Art, Record<Sprache, string>> = {
  verwandt: { de: 'Mehr zum Thema', fr: 'À lire aussi', en: 'Related stories' },
  neueste: { de: 'Neueste Themen', fr: 'Derniers sujets', en: 'Latest stories' },
};

interface VerwandteThemenProps {
  themen: VerwandtesThema[];
  sprache: Sprache;
  texte: OberflaechenTexte;
  art?: Art;
}

export function VerwandteThemen({ themen, sprache, texte, art = 'verwandt' }: VerwandteThemenProps) {
  if (themen.length === 0) return null;
  return (
    <section className="gz-verwandt" aria-labelledby={`h-${art}`}>
      <h2 id={`h-${art}`} className="gz-abschnitt-titel">{TITEL[art][sprache]}</h2>
      <ul>
        {themen.map((t) => (
          <li key={t.id} className={`gz-verwandt-${t.rubrik}`}>
            <span className="gz-verwandt-marke">
              {texte.rubriken[t.rubrik].kurz}
              {t.ort ? ` · ${t.ort}` : ''} · <time dateTime={t.aktualisiert}>{tagLang(Date.parse(t.aktualisiert), sprache)}</time>
            </span>
            <a href={mitSprache(themaPfad(t.id), sprache)}>{t.titel}</a>
          </li>
        ))}
      </ul>
    </section>
  );
}
