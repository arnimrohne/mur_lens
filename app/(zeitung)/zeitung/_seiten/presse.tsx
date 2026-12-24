import type { Metadata } from 'next';
import Image from 'next/image';

import { TextBlock } from '@/components/zeitung/text-block';
import { IMPRESSUM, SEITEN_HOST, SEITEN_NAME, YOUTUBE_KANAL } from '@/lib/zeitung/seite';
import { mitSprache, sprachUrl } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';
import { vorschauPfad } from '@/lib/zeitung/vorschau';

import { sprachMetadaten, SprachRahmen } from './gemeinsam';
import { SO_ARBEITEN_WIR_PFAD } from './so-arbeiten-wir';

export const PRESSE_PFAD = '/presse';

/** Logo in 1024 × 1024 Pixeln, freigestellt; liegt unter /icons, damit die Middleware es unverändert ausliefert. */
const LOGOS = { dunkel: '/icons/presse/gazet-morisyen-logo-dunkel.png', weiss: '/icons/presse/gazet-morisyen-logo-weiss.png' } as const;

interface PresseTexte {
  titel: string;
  beschreibung: string;
  einleitung: string;
  kurztext: string;
  kurztextTitel: string;
  fakten: string;
  liste: (sprache: Sprache) => [string, React.ReactNode][];
  logo: string;
  logoHell: string;
  logoDunkel: string;
  herunterladen: string;
  logoRegel: string;
  zitieren: string;
  zitierRegel: string;
  kontakt: string;
  kontaktText: string;
  fehler: string;
  methode: string;
}

const mail = <a href={`mailto:${IMPRESSUM.email}`}>{IMPRESSUM.email}</a>;
const youtube = <a href={YOUTUBE_KANAL} rel="noopener">YouTube</a>;

const T: Record<Sprache, PresseTexte> = {
  de: {
    titel: 'Presse',
    beschreibung: `Informationen für Redaktionen und Partner: Kurzbeschreibung, Fakten, Logo und Kontakt von ${SEITEN_NAME}.`,
    einleitung: `Hier finden Redaktionen, Blogs und Partner alles, was sie für einen Bericht über ${SEITEN_NAME} brauchen.`,
    kurztextTitel: 'Kurzbeschreibung',
    kurztext: `${SEITEN_NAME} ist eine unabhängige, privat betriebene Online-Zeitung über Mauritius und Rodrigues. Sie fasst Meldungen mauritischer Medien und Behörden auf Deutsch, Französisch und Englisch zusammen und verlinkt jede Quelle. Die Texte entstehen mit künstlicher Intelligenz nach festen redaktionellen Regeln. Dossiers und Lernvideos erklären die Hintergründe.`,
    fakten: 'Fakten',
    liste: (s) => [
      ['Name', SEITEN_NAME],
      ['Adresse', <a key="a" href={sprachUrl('/', s)}>{SEITEN_HOST}</a>],
      ['Online seit', 'November 2026'],
      ['Herausgeber', IMPRESSUM.name],
      ['Sprachen', 'Deutsch, Französisch, Englisch'],
      ['Erscheinungsweise', 'mehrmals täglich aktualisiert'],
      ['Video', <>Nachrichtensendung mittwochs und freitags auf {youtube}</>],
    ],
    logo: 'Logo',
    logoHell: 'Für helle Hintergründe',
    logoDunkel: 'Für dunkle Hintergründe',
    herunterladen: 'PNG herunterladen',
    logoRegel: `Das Logo darf für Berichte über ${SEITEN_NAME} kostenlos verwendet werden. Bitte nicht verändern und etwas Abstand zu anderen Elementen lassen.`,
    zitieren: 'Zitieren und verlinken',
    zitierRegel: `Kurze Zitate mit Nennung von „${SEITEN_NAME}“ und einem Link auf die jeweilige Seite sind willkommen. Unsere Meldungen fassen andere Quellen zusammen: Bitte nennen Sie bei Fakten auch das verlinkte Original.`,
    kontakt: 'Kontakt',
    kontaktText: 'Fragen, Interviewwünsche und Ideen für eine Zusammenarbeit:',
    fehler: 'Einen Fehler in einer Meldung können Sie an dieselbe Adresse melden.',
    methode: 'Wie die Meldungen entstehen und was Menschen prüfen',
  },
  fr: {
    titel: 'Presse',
    beschreibung: `Informations pour les rédactions et les partenaires : présentation, faits, logo et contact de ${SEITEN_NAME}.`,
    einleitung: `Rédactions, blogs et partenaires trouvent ici tout ce qu’il faut pour parler de ${SEITEN_NAME}.`,
    kurztextTitel: 'Présentation',
    kurztext: `${SEITEN_NAME} est un journal en ligne indépendant et privé consacré à Maurice et à Rodrigues. Il résume en allemand, en français et en anglais les informations des médias et des autorités de Maurice, avec un lien vers chaque source. Les textes sont produits à l’aide de l’intelligence artificielle selon des règles éditoriales fixes. Des dossiers et des vidéos expliquent le contexte.`,
    fakten: 'Faits',
    liste: (s) => [
      ['Nom', SEITEN_NAME],
      ['Adresse', <a key="a" href={sprachUrl('/', s)}>{SEITEN_HOST}</a>],
      ['En ligne depuis', 'novembre 2026'],
      ['Éditeur', IMPRESSUM.name],
      ['Langues', 'allemand, français, anglais'],
      ['Parution', 'mise à jour plusieurs fois par jour'],
      ['Vidéo', <>journal vidéo le mercredi et le vendredi sur {youtube}</>],
    ],
    logo: 'Logo',
    logoHell: 'Pour fonds clairs',
    logoDunkel: 'Pour fonds foncés',
    herunterladen: 'Télécharger le PNG',
    logoRegel: `Le logo peut être utilisé gratuitement dans les articles sur ${SEITEN_NAME}. Merci de ne pas le modifier et de laisser un peu d’espace autour.`,
    zitieren: 'Citer et créer un lien',
    zitierRegel: `Les courtes citations sont les bienvenues, avec la mention « ${SEITEN_NAME} » et un lien vers la page concernée. Nos brèves résument d’autres sources : pour les faits, merci de citer aussi l’original indiqué en lien.`,
    kontakt: 'Contact',
    kontaktText: 'Questions, demandes d’interview et idées de collaboration :',
    fehler: 'Vous pouvez signaler une erreur dans une brève à la même adresse.',
    methode: 'Comment naissent les brèves et ce que des personnes vérifient',
  },
  en: {
    titel: 'Press',
    beschreibung: `Information for newsrooms and partners: short description, facts, logo and contact for ${SEITEN_NAME}.`,
    einleitung: `Newsrooms, blogs and partners will find everything they need here for a report on ${SEITEN_NAME}.`,
    kurztextTitel: 'Short description',
    kurztext: `${SEITEN_NAME} is an independent, privately run online newspaper covering Mauritius and Rodrigues. It summarises reports from Mauritian media and authorities in German, French and English and links every source. The texts are produced with artificial intelligence according to fixed editorial rules. Dossiers and explainer videos provide the background.`,
    fakten: 'Facts',
    liste: (s) => [
      ['Name', SEITEN_NAME],
      ['Address', <a key="a" href={sprachUrl('/', s)}>{SEITEN_HOST}</a>],
      ['Online since', 'November 2026'],
      ['Publisher', IMPRESSUM.name],
      ['Languages', 'German, French, English'],
      ['Publication', 'updated several times a day'],
      ['Video', <>news programme on Wednesdays and Fridays on {youtube}</>],
    ],
    logo: 'Logo',
    logoHell: 'For light backgrounds',
    logoDunkel: 'For dark backgrounds',
    herunterladen: 'Download PNG',
    logoRegel: `The logo may be used free of charge in reports about ${SEITEN_NAME}. Please do not alter it and leave some space around it.`,
    zitieren: 'Quoting and linking',
    zitierRegel: `Short quotes are welcome, with a mention of “${SEITEN_NAME}” and a link to the page in question. Our stories summarise other sources: for facts, please also credit the linked original.`,
    kontakt: 'Contact',
    kontaktText: 'Questions, interview requests and ideas for working together:',
    fehler: 'You can report a mistake in a story to the same address.',
    methode: 'How the stories are produced and what humans check',
  },
};

export function presseMetadaten(sprache: Sprache): Metadata {
  return sprachMetadaten({
    sprache,
    pfad: PRESSE_PFAD,
    titel: T[sprache].titel,
    beschreibung: T[sprache].beschreibung,
    bild: vorschauPfad('seite', 'start', sprache),
  });
}

export function PresseSeite({ sprache }: { sprache: Sprache }) {
  const t = T[sprache];
  return (
    <SprachRahmen sprache={sprache}>
      <main className="gz-rahmen gz-rechtstext gz-presse">
        <p><a href={mitSprache('/', sprache)}>← {SEITEN_NAME}</a></p>
        <h1>{t.titel}</h1>
        <p>{t.einleitung}</p>

        <h2>{t.kurztextTitel}</h2>
        <TextBlock text={t.kurztext} sprache={sprache} />

        <h2>{t.fakten}</h2>
        <dl className="gz-presse-fakten">
          {t.liste(sprache).map(([name, wert]) => (
            <div key={name}>
              <dt>{name}</dt>
              <dd>{wert}</dd>
            </div>
          ))}
        </dl>

        <h2>{t.logo}</h2>
        <div className="gz-presse-logos">
          {(['dunkel', 'weiss'] as const).map((art) => {
            const text = art === 'dunkel' ? t.logoHell : t.logoDunkel;
            return (
              <figure key={art}>
                <div className={`gz-presse-flaeche gz-presse-${art}`}>
                  <Image src={LOGOS[art]} alt={`${SEITEN_NAME}: ${t.logo}`} width={160} height={160} />
                </div>
                <figcaption>
                  <span>{text}</span>
                  <a href={LOGOS[art]} download aria-label={`${t.herunterladen}: ${text}`}>{t.herunterladen}</a>
                </figcaption>
              </figure>
            );
          })}
        </div>
        <p>{t.logoRegel}</p>

        <h2>{t.zitieren}</h2>
        <p>{t.zitierRegel}</p>
        <p><a href={mitSprache(SO_ARBEITEN_WIR_PFAD, sprache)}>{t.methode}</a></p>

        <h2>{t.kontakt}</h2>
        <p>{t.kontaktText} {mail}</p>
        <p>{t.fehler}</p>
      </main>
    </SprachRahmen>
  );
}
