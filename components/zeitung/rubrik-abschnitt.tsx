'use client';

import { ThemenKarte } from './themen-karte';
import { ZugeklapptesThema } from './zugeklapptes-thema';
import type { RubrikBlock } from '@/lib/zeitung/ausgabe';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Sprache } from '@/lib/zeitung/types';

interface RubrikAbschnittProps {
  block: RubrikBlock;
  sprache: Sprache;
  texte: OberflaechenTexte;
  jetzt: number;
}

export function RubrikAbschnitt({ block, sprache, texte, jetzt }: RubrikAbschnittProps) {
  const anzahl = block.heute.length + block.vortage.length;
  // Links das erste Thema groß, rechts die nächsten zwei, danach abwechselnd: keine Lücken bei ungleicher Länge.
  const istLinks = (i: number) => i === 0 || (i > 2 && i % 2 === 1);
  const links = block.heute.filter((_, i) => istLinks(i));
  const rechts = block.heute.filter((_, i) => !istLinks(i));

  return (
    <section className={`gz-rubrik gz-t-${block.rubrik}`} id={block.rubrik} aria-labelledby={`h-${block.rubrik}`}>
      <div className="gz-rubrik-kopf">
        <h2 id={`h-${block.rubrik}`}>{texte.rubriken[block.rubrik].lang}</h2>
        <span className="gz-anzahl">{texte.themen(anzahl)}</span>
      </div>
      {block.heute.length > 0 && (
        <div className="gz-raster">
          {[links, rechts].map((spalte, s) => spalte.length > 0 && (
            <div key={s ? 'rechts' : 'links'} className="gz-spalte">
              {spalte.map((thema) => (
                <div key={thema.id} style={{ order: block.heute.indexOf(thema) }}>
                  <ThemenKarte thema={thema} sprache={sprache} texte={texte} jetzt={jetzt} />
                </div>
              ))}
            </div>
          ))}
        </div>
      )}
      {block.vortage.length > 0 && (
        <div className="gz-zuliste">
          <div className="gz-zuliste-kopf">{texte.vortage}</div>
          {block.vortage.map((thema) => (
            <ZugeklapptesThema key={thema.id} thema={thema} sprache={sprache} texte={texte} jetzt={jetzt} />
          ))}
        </div>
      )}
    </section>
  );
}
