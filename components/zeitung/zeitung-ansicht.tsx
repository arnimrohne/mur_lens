'use client';

import Image from 'next/image';
import { useEffect, useMemo, useRef, useState } from 'react';

import { RubrikAbschnitt } from './rubrik-abschnitt';
import { AktuelleSendung } from './aktuelle-sendung';
import { Aufmacher } from './aufmacher';
import { AnzeigenPlatz } from './anzeigen-platz';
import { FolgenLeiste } from './folgen-leiste';
import { ErklaerVideos } from './erklaer-videos';
import { KennzahlLeiste } from './kennzahl-leiste';
import { MeldungsKarte } from './meldungs-karte';
import { kartenMeldungen } from '@/lib/zeitung/karten-meldungen';
import { kennzahlen } from '@/lib/zeitung/kennzahlen';
import { AnmeldeFormular } from '@/components/newsletter/anmelde-formular';
import { ShopBanner } from './shop-banner';
import { TickerBand } from './ticker-band';
import { istZyklonSaison, istZyklonTicker, ZYKLON_NAV, ZYKLON_PFAD, ZYKLON_VERWEIS } from '@/lib/zeitung/zyklon';
import { WetterLeiste } from './wetter-leiste';
import { VideoAbschnitt } from './video-abschnitt';
import { DossierKontext } from './dossier-kontext';
import { FeiertagHinweis } from './feiertag-hinweis';
import { FussLinks } from './fuss-links';
import { LOGO_PFAD, ZeitungKopf } from './zeitung-kopf';
import { ArchivEintrag } from './archiv-eintrag';
import { useAktiverAbschnitt } from '@/hooks/use-aktiver-abschnitt';
import { useJetzt } from '@/hooks/use-jetzt';
import { useZeitungSprache } from '@/hooks/use-zeitung-sprache';
import { baueAusgabe, weitereThemen } from '@/lib/zeitung/ausgabe';
import { DOSSIERS_PFAD } from '@/lib/zeitung/dossiers';
import { SEITEN_NAME } from '@/lib/zeitung/seite';
import { TEXTE } from '@/lib/zeitung/texte';
import type { Dossier, Sendung, ZeitungDaten } from '@/lib/zeitung/types';
import type { Wetter } from '@/lib/zeitung/wetter';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';

interface ZeitungAnsichtProps {
  daten: ZeitungDaten;
  /** Fehlt, wenn der Wetterdienst nicht erreichbar war. */
  wetter?: Wetter;
  /** Newsletter-Anmeldung freigeschaltet (Brevo und Impressum eingerichtet). */
  newsletterBereit?: boolean;
  dossiers?: Dossier[];
  /** Neueste Nachrichtensendung (fehlt, solange keine eingetragen ist). */
  sendung?: Sendung;
}

export function ZeitungAnsicht({ daten, wetter, newsletterBereit = false, dossiers = [], sendung }: ZeitungAnsichtProps) {
  const [sprache, waehleSprache] = useZeitungSprache();
  const { jetzt, zeitzone } = useJetzt(Date.parse(daten.stand) || 0);
  const ausgabe = useMemo(() => baueAusgabe(daten, jetzt, zeitzone), [daten, jetzt, zeitzone]);
  const texte = TEXTE[sprache];
  const { topThemen } = ausgabe;
  const weitere = useMemo(() => weitereThemen(ausgabe, 4 - topThemen.length), [ausgabe, topThemen.length]);
  const kopfWetter = wetter && `Port-Louis ${Math.round(wetter.aktuell.temperatur)}°, ${texte.wetter.arten[wetter.aktuell.art]}`;
  const zahlen = useMemo(() => kennzahlen(daten, dossiers, jetzt), [daten, dossiers, jetzt]);
  const karte = useMemo(() => kartenMeldungen(daten, jetzt), [daten, jetzt]);
  const zyklonLage = istZyklonTicker(daten.ticker);

  // Sobald der Kopf aus dem Bild ist, erscheint das Logo klein in der Rubrikleiste.
  const kopfRef = useRef<HTMLDivElement>(null);
  const [kopfWeg, setKopfWeg] = useState(false);
  useEffect(() => {
    const kopf = kopfRef.current;
    if (!kopf || typeof IntersectionObserver === 'undefined') return;
    const beobachter = new IntersectionObserver(([eintrag]) => setKopfWeg(!eintrag.isIntersecting));
    beobachter.observe(kopf);
    return () => beobachter.disconnect();
  }, []);

  // Rubrik-Knopf markieren, sobald der Leser die Rubrik per Scrollen erreicht.
  const abschnitte = useMemo(
    () => [
      ...ausgabe.rubriken.map((block) => block.rubrik as string),
      ...(daten.videos.length > 0 ? ['videos'] : []),
      ...(ausgabe.archiv.length > 0 ? ['archiv'] : []),
    ],
    [ausgabe.rubriken, ausgabe.archiv.length, daten.videos.length],
  );
  const aktiv = useAktiverAbschnitt(abschnitte);
  const navListeRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    // Auf schmalen Bildschirmen die Leiste so verschieben, dass der markierte Knopf sichtbar ist.
    const liste = navListeRef.current;
    const knopf = aktiv ? liste?.querySelector<HTMLElement>(`a[href="#${aktiv}"]`) : null;
    if (!liste || !knopf) return;
    const links = knopf.offsetLeft - liste.offsetLeft;
    const rechts = links + knopf.offsetWidth;
    if (links < liste.scrollLeft + 8 || rechts > liste.scrollLeft + liste.clientWidth - 8) {
      liste.scrollTo({ left: Math.max(0, links - 24), behavior: 'smooth' });
    }
  }, [aktiv]);
  const navLink = (id: string, text: string) => (
    <a key={id} href={`#${id}`} className={aktiv === id ? 'gz-nav-aktiv' : undefined} aria-current={aktiv === id ? 'location' : undefined}>
      {text}
    </a>
  );

  return (
    <DossierKontext.Provider value={dossiers}>
      <div className="gz-flagge" aria-hidden="true">
        <span /><span /><span /><span />
      </div>
      <div className="gz-rahmen" ref={kopfRef}>
        <ZeitungKopf stand={daten.stand} sprache={sprache} texte={texte} waehleSprache={waehleSprache} hauptTitel heute={jetzt} wetter={kopfWetter} />
      </div>

      <nav className={kopfWeg ? 'gz-nav gz-nav-mit-logo' : 'gz-nav'} aria-label={texte.rubrikenLabel}>
        <div className="gz-rahmen gz-nav-liste" ref={navListeRef}>
          <a className="gz-nav-logo" href="#" aria-label={SEITEN_NAME} tabIndex={kopfWeg ? 0 : -1} aria-hidden={!kopfWeg}>
            <Image className="gz-logo" src={LOGO_PFAD} alt="" width={64} height={64} />
          </a>
          {zyklonLage && (
            <a className="gz-nav-zyklon gz-nav-zyklon-warnung" href={mitSprache(ZYKLON_PFAD, sprache)}>
              <span className="gz-ticker-punkt" aria-hidden="true" />
              {ZYKLON_NAV[sprache]}
            </a>
          )}
          {ausgabe.rubriken.map((block) => navLink(block.rubrik, texte.rubriken[block.rubrik].kurz))}
          {daten.videos.length > 0 && navLink('videos', texte.videos)}
          {ausgabe.archiv.length > 0 && navLink('archiv', texte.archiv)}
          {dossiers.length > 0 && <a className="gz-nav-dossiers" href={mitSprache(DOSSIERS_PFAD, sprache)}>{texte.dossiers}</a>}
          {!zyklonLage && istZyklonSaison(jetzt) && (
            <a className="gz-nav-zyklon" href={mitSprache(ZYKLON_PFAD, sprache)}>{ZYKLON_NAV[sprache]}</a>
          )}
        </div>
      </nav>

      <main className="gz-rahmen gz-start">
        <FeiertagHinweis dossiers={dossiers} jetzt={jetzt} sprache={sprache} texte={texte} />
        {daten.ticker && (
          <TickerBand
            ticker={daten.ticker}
            sprache={sprache}
            texte={texte}
            mehr={zyklonLage ? { href: mitSprache(ZYKLON_PFAD, sprache), text: ZYKLON_VERWEIS[sprache] } : undefined}
          />
        )}
        {topThemen.length === 0 && ausgabe.archiv.length === 0 && <p className="gz-notiz">{texte.leer}</p>}
        {topThemen.length > 0 && <Aufmacher themen={topThemen} weitere={weitere} sprache={sprache} texte={texte} />}
        <FolgenLeiste sprache={sprache} newsletter={newsletterBereit} />
        <KennzahlLeiste zahlen={zahlen} sprache={sprache} />
        <MeldungsKarte karte={karte} sprache={sprache} texte={texte} />
        <div className="gz-filme">
          <AktuelleSendung sendung={sendung} sprache={sprache} texte={texte} />
          <ErklaerVideos dossiers={dossiers} sprache={sprache} />
        </div>
        <AnzeigenPlatz platz="start" sprache={sprache} stand={daten.stand} />
        {ausgabe.rubriken.map((block) => (
          <RubrikAbschnitt key={block.rubrik} block={block} sprache={sprache} texte={texte} jetzt={jetzt} />
        ))}
        {wetter && <WetterLeiste wetter={wetter} sprache={sprache} texte={texte} jetzt={jetzt} />}
        <VideoAbschnitt videos={daten.videos} sprache={sprache} texte={texte} />
        {ausgabe.archiv.length > 0 && (
          <section className="gz-archiv" id="archiv">
            <details>
              <summary>
                <span>{texte.archiv}</span>
                <span className="gz-anzahl">{texte.archivHinweis(ausgabe.archiv.length)}</span>
              </summary>
              <ul className="gz-zuliste gz-archiv-liste">
                {ausgabe.archiv.map((thema) => (
                  <ArchivEintrag key={thema.id} thema={thema} sprache={sprache} texte={texte} />
                ))}
              </ul>
            </details>
          </section>
        )}
      </main>

      {newsletterBereit && (
        <div className="gz-rahmen">
          <AnmeldeFormular sprache={sprache} bereit />
        </div>
      )}

      <ShopBanner texte={texte} />

      <footer className="gz-rahmen gz-fuss">
        {texte.fussnoten.map((absatz) => (
          <p key={absatz}>{absatz}</p>
        ))}
        <FussLinks texte={texte} newsletter={newsletterBereit} sprache={sprache} />
      </footer>
    </DossierKontext.Provider>
  );
}
