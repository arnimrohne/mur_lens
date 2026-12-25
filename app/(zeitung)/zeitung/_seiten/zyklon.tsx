import type { Metadata } from 'next';

import { TickerBand } from '@/components/zeitung/ticker-band';
import { ladeZeitung } from '@/lib/zeitung/lade-daten';
import { SEITEN_NAME } from '@/lib/zeitung/seite';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import { meldungText, tagLang, uhrzeit } from '@/lib/zeitung/sprache';
import { themaPfad } from '@/lib/zeitung/teilen';
import { TEXTE } from '@/lib/zeitung/texte';
import type { Sprache } from '@/lib/zeitung/types';
import { vorschauPfad } from '@/lib/zeitung/vorschau';
import { ZYKLON_PFAD, zyklonThemen } from '@/lib/zeitung/zyklon';

import { sprachMetadaten, SprachRahmen } from './gemeinsam';

const MMS = 'http://metservice.intnet.mu';
const METEO_FRANCE = 'https://meteofrance.re';

const DATUM: Record<Sprache, Intl.DateTimeFormat> = Object.fromEntries(
  (['de', 'fr', 'en'] as const).map((s) => [
    s,
    new Intl.DateTimeFormat({ de: 'de-DE', fr: 'fr-FR', en: 'en-GB' }[s], { day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'Indian/Mauritius' }),
  ]),
) as Record<Sprache, Intl.DateTimeFormat>;

interface Texte {
  titel: string;
  beschreibung: string;
  einleitung: string;
  lage: string;
  keineLage: (stand: string) => string;
  meldungen: string;
  keineMeldungen: string;
  stufen: string;
  stufenListe: [string, string][];
  stufenHinweis: string;
  quellen: string;
  quellenListe: [string, string, string][];
  quellenNachweis: string;
  hinweis: string;
}

const TEXTE_ZYKLON: Record<Sprache, Texte> = {
  de: {
    titel: 'Zyklon-Lage Mauritius',
    beschreibung:
      'Zyklone und tropische Stürme bei Mauritius und Rodrigues: aktuelle Lage, unsere Meldungen, die Warnstufen I bis IV erklärt und die offiziellen Quellen.',
    einleitung:
      'Die Zyklonsaison im Südwesten des Indischen Ozeans dauert etwa von November bis Mai. Hier finden Sie die aktuelle Lage, unsere Meldungen zu Zyklonen und Stürmen, die Warnstufen erklärt und die offiziellen Quellen.',
    lage: 'Aktuelle Lage',
    keineLage: (stand) => `Uns liegt derzeit keine laufende Warnlage vor (Stand ${stand}). Verbindlich sind die Bulletins des Wetterdienstes.`,
    meldungen: 'Unsere Meldungen zu Zyklonen und Stürmen',
    keineMeldungen: 'In den letzten Monaten gab es keine Meldungen zu Zyklonen oder tropischen Stürmen.',
    stufen: 'Die Zyklon-Warnstufen in Mauritius',
    stufenListe: [
      ['Klasse I', 'wird etwa 36 bis 48 Stunden ausgegeben, bevor Böen von 120 km/h auftreten können.'],
      ['Klasse II', 'wird so ausgegeben, dass möglichst noch 12 Stunden Tageslicht bleiben, bevor solche Böen erwartet werden.'],
      ['Klasse III', 'wird so ausgegeben, dass möglichst noch 6 Stunden Tageslicht bleiben, bevor solche Böen erwartet werden.'],
      ['Klasse IV', 'gilt, wenn Böen von 120 km/h an einigen Orten bereits gemessen wurden und voraussichtlich anhalten.'],
      ['Aufhebung', 'Eine Warnung der Klasse III oder IV wird mit einem Sicherheitsbulletin aufgehoben; danach folgt ein Bulletin zum Ende der Warnung.'],
    ],
    stufenHinweis:
      'Die Stufen folgen nicht immer nacheinander: Eine Warnung kann früh aufgehoben werden, wenn der Sturm abdreht, oder direkt höher springen. Für Rodrigues gibt der Wetterdienst eigene Warnungen heraus.',
    quellen: 'Offizielle Quellen',
    quellenListe: [
      ['Mauritius Meteorological Services (MMS)', MMS, 'amtliche Warnungen und Bulletins für Mauritius und Rodrigues'],
      ['Météo-France La Réunion', METEO_FRANCE, 'regionales Zentrum für tropische Wirbelstürme im Südwesten des Indischen Ozeans'],
    ],
    quellenNachweis: 'Beschreibung der Warnstufen nach den Regeln des Wetterdienstes, wie sie mauritische Medien und Behörden wiedergeben.',
    hinweis: 'Diese Seite ersetzt keine amtliche Warnung. Bei einer Warnung gelten allein die Anweisungen der Behörden.',
  },
  fr: {
    titel: 'Cyclones à Maurice',
    beschreibung:
      'Cyclones et tempêtes tropicales à Maurice et Rodrigues : situation actuelle, nos brèves, les avis de classe I à IV expliqués et les sources officielles.',
    einleitung:
      'La saison cyclonique dans le sud-ouest de l’océan Indien s’étend environ de novembre à mai. Vous trouverez ici la situation actuelle, nos brèves sur les cyclones et tempêtes, les avis expliqués et les sources officielles.',
    lage: 'Situation actuelle',
    keineLage: (stand) => `Aucune alerte en cours à notre connaissance (état au ${stand}). Seuls les bulletins de la météo font foi.`,
    meldungen: 'Nos brèves sur les cyclones et tempêtes',
    keineMeldungen: 'Aucune brève sur des cyclones ou tempêtes tropicales ces derniers mois.',
    stufen: 'Les avis de cyclone à Maurice',
    stufenListe: [
      ['Classe I', 'émis environ 36 à 48 heures avant que des rafales de 120 km/h puissent se produire.'],
      ['Classe II', 'émis de façon à laisser, autant que possible, 12 heures de jour avant les rafales attendues.'],
      ['Classe III', 'émis de façon à laisser, autant que possible, 6 heures de jour avant les rafales attendues.'],
      ['Classe IV', 'en vigueur lorsque des rafales de 120 km/h ont déjà été enregistrées par endroits et devraient se poursuivre.'],
      ['Levée', 'Un avis de classe III ou IV est levé par un bulletin de sécurité, suivi d’un bulletin de fin d’alerte.'],
    ],
    stufenHinweis:
      'Les classes ne se suivent pas toujours : un avis peut être levé tôt si le système s’éloigne, ou passer directement à une classe supérieure. Rodrigues fait l’objet d’avis distincts.',
    quellen: 'Sources officielles',
    quellenListe: [
      ['Mauritius Meteorological Services (MMS)', MMS, 'avis et bulletins officiels pour Maurice et Rodrigues'],
      ['Météo-France La Réunion', METEO_FRANCE, 'centre régional pour les cyclones tropicaux du sud-ouest de l’océan Indien'],
    ],
    quellenNachweis: 'Description des classes d’après les règles des services météorologiques, telles que reprises par les médias et autorités mauriciens.',
    hinweis: 'Cette page ne remplace pas un avis officiel. En cas d’alerte, seules les consignes des autorités s’appliquent.',
  },
  en: {
    titel: 'Cyclone watch Mauritius',
    beschreibung:
      'Cyclones and tropical storms near Mauritius and Rodrigues: current situation, our stories, warning classes I to IV explained and the official sources.',
    einleitung:
      'The cyclone season in the south-west Indian Ocean runs roughly from November to May. Here you will find the current situation, our stories on cyclones and storms, the warning classes explained and the official sources.',
    lage: 'Current situation',
    keineLage: (stand) => `We are not aware of any warning in force (as of ${stand}). Only the weather service’s bulletins are authoritative.`,
    meldungen: 'Our stories on cyclones and storms',
    keineMeldungen: 'No stories on cyclones or tropical storms in recent months.',
    stufen: 'Cyclone warning classes in Mauritius',
    stufenListe: [
      ['Class I', 'issued about 36 to 48 hours before gusts of 120 km/h may occur.'],
      ['Class II', 'issued so as to allow, as far as practicable, 12 hours of daylight before such gusts are expected.'],
      ['Class III', 'issued so as to allow, as far as practicable, 6 hours of daylight before such gusts are expected.'],
      ['Class IV', 'in force once gusts of 120 km/h have been recorded in some places and are expected to continue.'],
      ['Lifting', 'A class III or IV warning is lifted by a safety bulletin, followed by a termination bulletin.'],
    ],
    stufenHinweis:
      'Classes do not always follow one another: a warning can be lifted early if the system moves away, or jump straight to a higher class. Rodrigues has its own warnings.',
    quellen: 'Official sources',
    quellenListe: [
      ['Mauritius Meteorological Services (MMS)', MMS, 'official warnings and bulletins for Mauritius and Rodrigues'],
      ['Météo-France La Réunion', METEO_FRANCE, 'regional centre for tropical cyclones in the south-west Indian Ocean'],
    ],
    quellenNachweis: 'Warning classes as defined by the weather service’s rules, as reported by Mauritian media and authorities.',
    hinweis: 'This page does not replace an official warning. During a warning, only the authorities’ instructions apply.',
  },
};

export function zyklonMetadaten(sprache: Sprache): Metadata {
  const t = TEXTE_ZYKLON[sprache];
  return sprachMetadaten({
    sprache,
    pfad: ZYKLON_PFAD,
    titel: t.titel,
    beschreibung: t.beschreibung,
    bild: vorschauPfad('seite', 'start', sprache),
  });
}

export async function ZyklonSeite({ sprache }: { sprache: Sprache }) {
  const t = TEXTE_ZYKLON[sprache];
  const daten = await ladeZeitung();
  const themen = zyklonThemen(daten);
  const stand = Date.parse(daten.stand);
  const standText = Number.isNaN(stand) ? '–' : `${tagLang(stand, sprache)}, ${uhrzeit(daten.stand, sprache)}`;

  return (
    <SprachRahmen sprache={sprache}>
      <main className="gz-rahmen gz-rechtstext gz-zyklon">
        <p><a href={mitSprache('/', sprache)}>← {SEITEN_NAME}</a></p>
        <h1>{t.titel}</h1>
        <p>{t.einleitung}</p>

        <h2>{t.lage}</h2>
        {daten.ticker ? (
          <TickerBand ticker={daten.ticker} sprache={sprache} texte={TEXTE[sprache]} />
        ) : (
          <p className="gz-zyklon-ruhig">{t.keineLage(standText)}</p>
        )}

        <h2>{t.meldungen}</h2>
        {themen.length === 0 ? (
          <p>{t.keineMeldungen}</p>
        ) : (
          <ul className="gz-zyklon-meldungen">
            {themen.map((thema) => (
              <li key={thema.id}>
                <time dateTime={thema.aktualisiert}>{DATUM[sprache].format(new Date(thema.aktualisiert))}</time>{' '}
                <a href={mitSprache(themaPfad(thema.id), sprache)}>{meldungText(thema.updates[0], 'titel', sprache) || thema.titel}</a>
              </li>
            ))}
          </ul>
        )}

        <h2>{t.stufen}</h2>
        <dl className="gz-zyklon-stufen">
          {t.stufenListe.map(([stufe, text]) => (
            <div key={stufe}>
              <dt>{stufe}</dt>
              <dd>{text}</dd>
            </div>
          ))}
        </dl>
        <p>{t.stufenHinweis}</p>

        <h2>{t.quellen}</h2>
        <ul>
          {t.quellenListe.map(([name, url, text]) => (
            <li key={url}>
              <a href={url} rel="noopener">{name}</a> – {text}
            </li>
          ))}
        </ul>
        <p className="gz-zyklon-klein">{t.quellenNachweis}</p>
        <p className="gz-zyklon-hinweis">{t.hinweis}</p>
      </main>
    </SprachRahmen>
  );
}
