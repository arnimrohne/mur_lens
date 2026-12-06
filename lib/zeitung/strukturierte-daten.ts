/**
 * Strukturierte Daten (schema.org, JSON-LD) für Suchmaschinen.
 */

import { baueAusgabe } from './ausgabe';
import { dossierPfad } from './dossiers';
import { SEITEN_BESCHREIBUNGEN, SEITEN_NAME, SEITEN_TITEL, SEITEN_URL, YOUTUBE_KANAL } from './seite';
import { mitSprache, sprachUrl } from './sprach-pfade';
import { meldungText } from './sprache';
import { themaPfad } from './teilen';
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

function artikel(thema: Thema, sprache: Sprache) {
  const neueste = thema.updates[0];
  const url = sprachUrl(themaPfad(thema.id), sprache);
  return {
    '@type': 'NewsArticle',
    headline: meldungText(neueste, 'titel', sprache).slice(0, 110),
    description: meldungText(neueste, 'text', sprache).slice(0, 300),
    datePublished: thema.erstellt,
    dateModified: thema.aktualisiert,
    inLanguage: sprache,
    url,
    mainEntityOfPage: url,
    isBasedOn: neueste.quellen.map((quelle) => quelle.url),
    image: [`${SEITEN_URL}${vorschauPfad('thema', thema.id, sprache)}`],
    author: HERAUSGEBER_VERWEIS,
    publisher: HERAUSGEBER,
    contentLocation: { '@type': 'Place', name: thema.ort ?? 'Mauritius' },
  };
}

/** NewsArticle für die Seite eines einzelnen Themas. */
export function artikelDaten(thema: Thema, sprache: Sprache = 'de') {
  return { '@context': 'https://schema.org', ...artikel(thema, sprache) };
}

export function strukturierteDaten(daten: ZeitungDaten, jetzt: number, sprache: Sprache = 'de') {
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
        description: SEITEN_BESCHREIBUNGEN[sprache],
        inLanguage: ['de', 'fr', 'en'],
        publisher: HERAUSGEBER_VERWEIS,
      },
      {
        '@type': 'CollectionPage',
        '@id': `${SEITEN_URL}${mitSprache('/', sprache)}#ausgabe`,
        url: sprachUrl('/', sprache),
        name: SEITEN_TITEL[sprache],
        inLanguage: sprache,
        isPartOf: { '@id': `${SEITEN_URL}/#website` },
        dateModified: daten.stand || undefined,
        about: { '@type': 'Country', name: 'Mauritius' },
        mainEntity: {
          '@type': 'ItemList',
          itemListElement: aktuell.map((thema, index) => ({
            '@type': 'ListItem',
            position: index + 1,
            item: artikel(thema, sprache),
          })),
        },
      },
    ],
  };
}

const SPRACHNAME: Record<Sprache, string> = { de: 'Deutsch', fr: 'Français', en: 'English' };

/** Article für ein Dossier, dazu je Sprachfassung des Lernvideos ein VideoObject. */
export function dossierDaten(dossier: Dossier, sprache: Sprache = 'de') {
  const url = sprachUrl(dossierPfad(dossier.id), sprache);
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
        headline: (dossier.titel[sprache] || dossier.titel.de).slice(0, 110),
        description: dossier.kurz[sprache] || dossier.kurz.de,
        dateModified: dossier.stand,
        inLanguage: sprache,
        url,
        mainEntityOfPage: url,
        image: [`${SEITEN_URL}${vorschauPfad('dossier', dossier.id, sprache)}`],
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
