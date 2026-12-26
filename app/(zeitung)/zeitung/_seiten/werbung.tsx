import type { Metadata } from 'next';

import { AnzeigenKarte } from '@/components/zeitung/anzeigen-platz';
import { MAX_TEXT, MAX_TITEL, PREISE, WERBUNG_PFAD } from '@/lib/zeitung/anzeigen';
import { IMPRESSUM, SEITEN_NAME, SEITEN_URL } from '@/lib/zeitung/seite';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';
import { vorschauPfad } from '@/lib/zeitung/vorschau';

import { sprachMetadaten, SprachRahmen } from './gemeinsam';

interface WerbungTexte {
  titel: string;
  beschreibung: string;
  einleitung: string;
  beispiel: string;
  beispielTitel: string;
  beispielText: string;
  beispielKunde: string;
  preise: string;
  plaetze: Record<keyof typeof PREISE, { name: string; text: string }>;
  proMonat: string;
  preisHinweis: string;
  steuer: string;
  leistung: string;
  leistungen: string[];
  unterlagen: string;
  unterlagenListe: string[];
  regeln: string;
  regelnText: string;
  buchen: string;
  buchenText: string;
  knopf: string;
  betreff: string;
}

const T: Record<Sprache, WerbungTexte> = {
  de: {
    titel: 'Werben',
    beschreibung: `Werbeplatz bei ${SEITEN_NAME}: feste Fläche auf der Startseite oder in den Dossiers, zum Pauschalpreis pro Monat.`,
    einleitung: `${SEITEN_NAME} richtet sich an Menschen, die sich für Mauritius interessieren: Auswanderer, Reisende und Familien mit Verbindung zur Insel. Es gibt nur zwei Werbeplätze und auf jedem immer nur eine Anzeige.`,
    beispiel: 'So sieht eine Anzeige aus',
    beispielTitel: 'Ihr Angebot in einem kurzen Satz',
    beispielText: 'Hier stehen ein bis zwei Sätze zu Ihrem Unternehmen. Ein Klick führt auf Ihre Website.',
    beispielKunde: 'Ihr Unternehmen',
    preise: 'Plätze und Preise',
    plaetze: {
      start: { name: 'Startseite', text: 'Unter den Videos, vor den Rubriken' },
      dossier: { name: 'Dossiers', text: 'In allen Hintergrund-Dossiers, mitten im Text' },
      beide: { name: 'Beide Plätze', text: 'Startseite und alle Dossiers zusammen' },
    },
    proMonat: 'pro Monat',
    steuer: 'Das Angebot richtet sich an Unternehmen. Alle Preise sind Nettopreise, die gesetzliche Umsatzsteuer kommt hinzu, soweit sie anfällt.',
    preisHinweis: 'Einführungspreise, unabhängig von Aufrufen und Klicks. Die Laufzeit beträgt mindestens einen Monat und endet von selbst.',
    leistung: 'Das ist enthalten',
    leistungen: [
      'Anzeige auf Deutsch, Französisch und Englisch, die Übersetzung übernehmen wir',
      'direkter Link auf Ihre Website',
      'am Monatsende eine Auswertung: wie oft die Anzeige gesehen und angeklickt wurde',
      'kein Tracking der Leser, keine Cookies, keine fremden Werbenetze',
    ],
    unterlagen: 'Das brauchen wir von Ihnen',
    unterlagenListe: [
      `Überschrift mit höchstens ${MAX_TITEL} Zeichen und Text mit höchstens ${MAX_TEXT} Zeichen`,
      'Bild oder Logo im Querformat 3:2, mindestens 900 × 600 Pixel (JPG oder PNG)',
      'Adresse der Zielseite und den gewünschten Zeitraum',
    ],
    regeln: 'Unsere Regeln',
    regelnText: 'Jede Werbefläche ist als „Anzeige“ gekennzeichnet. Werbekunden haben keinen Einfluss auf Meldungen und Dossiers. Wir nehmen keine Werbung für Parteien, Glücksspiel, Tabak und unseriöse Geldangebote an und können Anzeigen ablehnen.',
    buchen: 'Anfragen',
    buchenText: 'Schreiben Sie uns kurz, welcher Platz und welcher Zeitraum Sie interessieren. Sie bekommen die aktuellen Leserzahlen und erfahren, ob der Platz frei ist. Die Anfrage ist unverbindlich.',
    knopf: 'Werbeplatz anfragen',
    betreff: `Werbeplatz bei ${SEITEN_NAME}`,
  },
  fr: {
    titel: 'Publicité',
    beschreibung: `Annoncer sur ${SEITEN_NAME} : un emplacement fixe en page d’accueil ou dans les dossiers, à prix forfaitaire par mois.`,
    einleitung: `${SEITEN_NAME} s’adresse aux personnes qui s’intéressent à Maurice : expatriés, voyageurs, familles liées à l’île. Il n’y a que deux emplacements, avec une seule annonce à la fois sur chacun.`,
    beispiel: 'À quoi ressemble une annonce',
    beispielTitel: 'Votre offre en une courte phrase',
    beispielText: 'Une à deux phrases sur votre entreprise. Un clic mène à votre site.',
    beispielKunde: 'Votre entreprise',
    preise: 'Emplacements et prix',
    plaetze: {
      start: { name: 'Page d’accueil', text: 'Sous les vidéos, avant les rubriques' },
      dossier: { name: 'Dossiers', text: 'Dans tous les dossiers, au milieu du texte' },
      beide: { name: 'Les deux', text: 'Page d’accueil et tous les dossiers' },
    },
    proMonat: 'par mois',
    steuer: 'Cette offre s’adresse aux entreprises. Tous les prix s’entendent hors taxes ; la TVA légale s’ajoute lorsqu’elle est due.',
    preisHinweis: 'Prix de lancement, indépendants du nombre de vues et de clics. La durée minimale est d’un mois et l’annonce prend fin automatiquement.',
    leistung: 'Ce qui est compris',
    leistungen: [
      'annonce en allemand, en français et en anglais, traduction comprise',
      'lien direct vers votre site',
      'un bilan en fin de mois : combien de fois l’annonce a été vue et cliquée',
      'aucun pistage des lecteurs, aucun cookie, aucune régie externe',
    ],
    unterlagen: 'Ce qu’il nous faut',
    unterlagenListe: [
      `un titre de ${MAX_TITEL} caractères au plus et un texte de ${MAX_TEXT} caractères au plus`,
      'une image ou un logo au format paysage 3:2, au moins 900 × 600 pixels (JPG ou PNG)',
      'l’adresse de la page visée et la période souhaitée',
    ],
    regeln: 'Nos règles',
    regelnText: 'Chaque espace est signalé par la mention « Publicité ». Les annonceurs n’ont aucune influence sur les articles et les dossiers. Nous n’acceptons pas de publicité pour les partis, les jeux d’argent, le tabac ou les offres financières douteuses et pouvons refuser une annonce.',
    buchen: 'Nous contacter',
    buchenText: 'Indiquez-nous l’emplacement et la période qui vous intéressent. Vous recevrez les chiffres d’audience actuels et saurez si l’emplacement est libre. La demande est sans engagement.',
    knopf: 'Demander un emplacement',
    betreff: `Publicité sur ${SEITEN_NAME}`,
  },
  en: {
    titel: 'Advertise',
    beschreibung: `Advertise on ${SEITEN_NAME}: a fixed space on the home page or in the dossiers, at a flat monthly price.`,
    einleitung: `${SEITEN_NAME} is made for people with an interest in Mauritius: expats, travellers and families with ties to the island. There are only two ad spaces, and each carries just one ad at a time.`,
    beispiel: 'What an ad looks like',
    beispielTitel: 'Your offer in one short sentence',
    beispielText: 'One or two sentences about your business go here. A click leads to your website.',
    beispielKunde: 'Your business',
    preise: 'Spaces and prices',
    plaetze: {
      start: { name: 'Home page', text: 'Below the videos, above the news sections' },
      dossier: { name: 'Dossiers', text: 'In all background dossiers, within the text' },
      beide: { name: 'Both spaces', text: 'Home page and all dossiers together' },
    },
    proMonat: 'per month',
    steuer: 'This offer is for businesses. All prices are net; statutory VAT is added where applicable.',
    preisHinweis: 'Introductory prices, regardless of views and clicks. The minimum period is one month, and the ad ends automatically.',
    leistung: 'What is included',
    leistungen: [
      'ad in German, French and English, translation included',
      'direct link to your website',
      'a report at the end of the month: how often the ad was seen and clicked',
      'no tracking of readers, no cookies, no third-party ad networks',
    ],
    unterlagen: 'What we need from you',
    unterlagenListe: [
      `a headline of up to ${MAX_TITEL} characters and a text of up to ${MAX_TEXT} characters`,
      'a picture or logo in 3:2 landscape format, at least 900 × 600 pixels (JPG or PNG)',
      'the address of the target page and the dates you would like',
    ],
    regeln: 'Our rules',
    regelnText: 'Every ad space is labelled “Advertisement”. Advertisers have no influence on stories or dossiers. We do not accept advertising for political parties, gambling, tobacco or dubious financial offers, and we may decline ads.',
    buchen: 'Get in touch',
    buchenText: 'Tell us briefly which space and dates you are interested in. We will send you the current reader figures and let you know whether the space is free. There is no obligation.',
    knopf: 'Ask about an ad space',
    betreff: `Advertising on ${SEITEN_NAME}`,
  },
};

const GEBIET: Record<Sprache, string> = { de: 'de-DE', fr: 'fr-FR', en: 'en-GB' };

function euro(n: number, sprache: Sprache): string {
  return new Intl.NumberFormat(GEBIET[sprache], { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 }).format(n);
}

export function werbungMetadaten(sprache: Sprache): Metadata {
  return sprachMetadaten({
    sprache,
    pfad: WERBUNG_PFAD,
    titel: T[sprache].titel,
    beschreibung: T[sprache].beschreibung,
    bild: vorschauPfad('seite', 'start', sprache),
  });
}

const BEISPIEL_BILD = { src: '/icons/anzeigen/beispiel.svg', alt: { de: 'Platz für Ihr Bild', fr: 'Emplacement de votre image', en: 'Space for your picture' } };

export function WerbungSeite({ sprache }: { sprache: Sprache }) {
  const t = T[sprache];
  const alle = (s: string) => ({ de: s, fr: s, en: s });
  return (
    <SprachRahmen sprache={sprache}>
      <main className="gz-rahmen gz-rechtstext gz-werbung">
        <p><a href={mitSprache('/', sprache)}>← {SEITEN_NAME}</a></p>
        <h1>{t.titel}</h1>
        <p>{t.einleitung}</p>

        <h2>{t.beispiel}</h2>
        <div className="gz-anzeige">
          <AnzeigenKarte
            sprache={sprache}
            anzeige={{ kunde: t.beispielKunde, url: `${SEITEN_URL}${mitSprache(WERBUNG_PFAD, sprache)}`, titel: alle(t.beispielTitel), text: alle(t.beispielText), bild: BEISPIEL_BILD }}
          />
        </div>

        <h2>{t.preise}</h2>
        <ul className="gz-werbung-preise">
          {(['start', 'dossier', 'beide'] as const).map((p) => (
            <li key={p}>
              <span className="gz-werbung-platz"><strong>{t.plaetze[p].name}</strong><span>{t.plaetze[p].text}</span></span>
              <span className="gz-werbung-preis"><strong>{euro(PREISE[p].eur, sprache)}</strong><span>Rs {PREISE[p].mur.toLocaleString(GEBIET[sprache])} · {t.proMonat}</span></span>
            </li>
          ))}
        </ul>
        <p>{t.preisHinweis}</p>
        <p>{t.steuer}</p>

        <h2>{t.leistung}</h2>
        <ul>{t.leistungen.map((l) => <li key={l}>{l}</li>)}</ul>

        <h2>{t.unterlagen}</h2>
        <ul>{t.unterlagenListe.map((l) => <li key={l}>{l}</li>)}</ul>

        <h2>{t.regeln}</h2>
        <p>{t.regelnText}</p>

        <h2>{t.buchen}</h2>
        <p>{t.buchenText}</p>
        <p><a className="gz-werbung-knopf" href={`mailto:${IMPRESSUM.email}?subject=${encodeURIComponent(t.betreff)}`}>{t.knopf}</a></p>
        <p><a href={`mailto:${IMPRESSUM.email}`}>{IMPRESSUM.email}</a></p>
      </main>
    </SprachRahmen>
  );
}
