/**
 * Strukturierte Daten (schema.org, JSON-LD) für Suchmaschinen.
 */

import { baueAusgabe } from './ausgabe';
import { dossierPfad } from './dossiers';
import { SEITEN_BESCHREIBUNG, SEITEN_NAME, SEITEN_URL, YOUTUBE_KANAL } from './seite';
import { themaUrl } from './teilen';
import type { Dossier, Sprache, Thema, ZeitungDaten } from './types';
import { vorschauPfad } from './vorschau';

/** Herausgeber (Nachrichtenorganisation) mit Logo – Google nutzt das für Nachrichtenergebnisse. */
export const HERAUSGEBER = {
  '@type': 'NewsMediaOrganization',
  '@id': `${SEITEN_URL}/#herausgeber`,
  name: SEITEN_NAME,
  url: SEITEN_URL,
  logo: { '@type': 'ImageObject', url: `${SEITEN_URL}/icons/gazet-logo.png`, width: 256, height: 256 },
  sameAs: YOUTUBE_KANAL ? [YOUTUBE_KANAL] : [],
  publishingPrinciples: `${SEITEN_URL}/nutzungsbedingungen`,
};
const HERAUSGEBER_VERWEIS = { '@id': `${SEITEN_URL}/#herausgeber` };

const MAX_ARTIKEL = 30;

function artikel(thema: Thema) {
  const neueste = thema.updates[0];
  return {
    '@type': 'NewsArticle',
    headline: neueste.titel.slice(0, 110),
    description: neueste.text.slice(0, 300),
    datePublished: thema.erstellt,
    dateModified: thema.aktualisiert,
    inLanguage: 'de',
    url: themaUrl(thema.id),
    mainEntityOfPage: themaUrl(thema.id),
    isBasedOn: neueste.quellen.map((quelle) => quelle.url),
    image: [`${SEITEN_URL}${vorschauPfad('thema', thema.id)}`],
    author: HERAUSGEBER_VERWEIS,
    publisher: HERAUSGEBER,
    contentLocation: { '@type': 'Place', name: thema.ort ?? 'Mauritius' },
  };
}

/** NewsArticle für die Seite eines einzelnen Themas. */
export function artikelDaten(thema: Thema) {
  return { '@context': 'https://schema.org', ...artikel(thema) };
}

export function strukturierteDaten(daten: ZeitungDaten, jetzt: number) {
  const ausgabe = baueAusgabe(daten, jetzt);
  const aktuell = [
    ...ausgabe.topThemen,
    ...ausgabe.rubriken.flatMap((block) => [...block.heute, ...block.vortage]),
  ].slice(0, MAX_ARTIKEL);

  return {
    '@context': 'https://schema.org',
    '@graph': [
      HERAUSGEBER,
      {
        '@type': 'WebSite',
        '@id': `${SEITEN_URL}/#website`,
        name: SEITEN_NAME,
        url: SEITEN_URL,
        description: SEITEN_BESCHREIBUNG,
        inLanguage: ['de', 'fr', 'en'],
        publisher: HERAUSGEBER_VERWEIS,
      },
      {
        '@type': 'CollectionPage',
        '@id': `${SEITEN_URL}/#ausgabe`,
        url: SEITEN_URL,
        name: `${SEITEN_NAME} – Nachrichten aus Mauritius`,
        isPartOf: { '@id': `${SEITEN_URL}/#website` },
        dateModified: daten.stand || undefined,
        about: { '@type': 'Country', name: 'Mauritius' },
        mainEntity: {
          '@type': 'ItemList',
          itemListElement: aktuell.map((thema, index) => ({
            '@type': 'ListItem',
            position: index + 1,
            item: artikel(thema),
          })),
        },
      },
    ],
  };
}

const SPRACHNAME: Record<Sprache, string> = { de: 'Deutsch', fr: 'Français', en: 'English' };

/** Article für ein Dossier, dazu je Sprachfassung des Lernvideos ein VideoObject. */
export function dossierDaten(dossier: Dossier) {
  const url = `${SEITEN_URL}${dossierPfad(dossier.id)}`;
  const videos = Object.entries(dossier.video?.youtube ?? {}).flatMap(([sprache, id]) => {
    if (!id) return [];
    const s = sprache as Sprache;
    const vorschau = dossier.video?.vorschau?.[s];
    return [{
      '@type': 'VideoObject',
      name: `${dossier.titel[s] ?? dossier.titel.de} – Gazet Morisyen erklärt (${SPRACHNAME[s]})`,
      description: (dossier.kurz[s] ?? dossier.kurz.de).slice(0, 300),
      inLanguage: s,
      thumbnailUrl: [vorschau ? `${SEITEN_URL}${vorschau}` : `https://i.ytimg.com/vi/${id}/hqdefault.jpg`],
      uploadDate: dossier.stand,
      embedUrl: `https://www.youtube-nocookie.com/embed/${id}`,
      url: `https://www.youtube.com/watch?v=${id}`,
      publisher: HERAUSGEBER_VERWEIS,
    }];
  });
  return {
    '@context': 'https://schema.org',
    '@graph': [
      HERAUSGEBER,
      {
        '@type': 'Article',
        headline: dossier.titel.de.slice(0, 110),
        description: dossier.kurz.de,
        dateModified: dossier.stand,
        inLanguage: 'de',
        url,
        mainEntityOfPage: url,
        image: [`${SEITEN_URL}${vorschauPfad('dossier', dossier.id)}`],
        author: HERAUSGEBER_VERWEIS,
        publisher: HERAUSGEBER_VERWEIS,
        ...(videos.length ? { video: videos } : {}),
      },
    ],
  };
}

/** JSON für ein <script>-Tag: `<` wird maskiert, damit nichts das Tag beendet. */
export function alsSkriptJson(wert: unknown): string {
  return JSON.stringify(wert).replace(/</g, '\\u003c');
}
