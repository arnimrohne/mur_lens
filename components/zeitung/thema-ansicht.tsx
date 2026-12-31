'use client';

import { DossierKontext } from './dossier-kontext';
import { FussLinks } from './fuss-links';
import { ShopBanner } from './shop-banner';
import { ThemenKarte } from './themen-karte';
import { VerwandteThemen } from './verwandte-themen';
import { ZeitungKopf } from './zeitung-kopf';
import { useJetzt } from '@/hooks/use-jetzt';
import { useZeitungSprache } from '@/hooks/use-zeitung-sprache';
import { TEXTE } from '@/lib/zeitung/texte';
import type { Dossier, Thema } from '@/lib/zeitung/types';
import type { VerwandtesThema } from '@/lib/zeitung/verwandt';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';

interface ThemaAnsichtProps {
  thema: Thema;
  stand: string;
  dossiers?: Dossier[];
  /** Verwandte Themen (serverseitig ausgewählt). */
  verwandt?: VerwandtesThema[];
  /** Zuletzt aktualisierte Themen (serverseitig ausgewählt). */
  neueste?: VerwandtesThema[];
}

/** Einzelnes Thema, z. B. aus einem geteilten Link. */
export function ThemaAnsicht({ thema, stand, dossiers = [], verwandt = [], neueste = [] }: ThemaAnsichtProps) {
  const [sprache, waehleSprache] = useZeitungSprache();
  const { jetzt } = useJetzt(Date.parse(stand) || 0);
  const texte = TEXTE[sprache];

  return (
    <DossierKontext.Provider value={dossiers}>
      <div className="gz-flagge" aria-hidden="true">
        <span /><span /><span /><span />
      </div>
      <div className="gz-rahmen">
        <ZeitungKopf stand={stand} sprache={sprache} texte={texte} waehleSprache={waehleSprache} />
      </div>
      <main className="gz-rahmen gz-einzel">
        <p className="gz-zurueck">
          <a href={mitSprache('/', sprache)}>{texte.zurAusgabe}</a>
        </p>
        <section className={`gz-aufmacher gz-t-${thema.rubrik}`}>
          <ThemenKarte
            thema={thema}
            sprache={sprache}
            texte={texte}
            jetzt={jetzt}
            liste
            oberzeile={texte.rubriken[thema.rubrik].lang + (thema.ort ? ` · ${thema.ort}` : '')}
          />
        </section>
        <VerwandteThemen themen={verwandt} sprache={sprache} texte={texte} />
        <VerwandteThemen themen={neueste} sprache={sprache} texte={texte} art="neueste" />
      </main>
      <ShopBanner texte={texte} />
      <footer className="gz-rahmen gz-fuss">
        <p>{texte.fussnoten[1]}</p>
        <FussLinks texte={texte} sprache={sprache} />
      </footer>
    </DossierKontext.Provider>
  );
}
