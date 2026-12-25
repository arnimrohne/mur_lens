/**
 * RSS-Feed je Sprache: die neuesten Meldungen (jede Meldung eines Themas ein Eintrag) mit Text und Quellen.
 * Adressen: /feed.xml (Deutsch), /fr/feed.xml, /en/feed.xml.
 */

import { SEITEN_BESCHREIBUNGEN, SEITEN_TITEL, SEITEN_URL } from './seite';
import { mitSprache, sprachUrl } from './sprach-pfade';
import { meldungText } from './sprache';
import { themaPfad } from './teilen';
import type { Sprache, ZeitungDaten } from './types';

export const FEED_PFAD = '/feed.xml';
export const FEED_EINTRAEGE = 40;
const FEED_TAGE = 14;

const QUELLEN: Record<Sprache, string> = { de: 'Quellen', fr: 'Sources', en: 'Sources' };

function xml(text: string): string {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/** Link mit Kennzeichen für die eigene Statistik (Feedreader senden keinen Referrer). */
function eintragLink(themaId: string, sprache: Sprache): string {
  return `${sprachUrl(themaPfad(themaId), sprache)}?via=rss`;
}

export function rssFeed(daten: ZeitungDaten, sprache: Sprache, jetzt = Date.now()): string {
  const grenze = jetzt - FEED_TAGE * 86_400_000;
  const meldungen = daten.themen
    .flatMap((thema) => thema.updates.map((meldung) => ({ thema, meldung, zeit: Date.parse(meldung.zeit) })))
    .filter((e) => Number.isFinite(e.zeit) && e.zeit >= grenze && e.zeit <= jetzt + 3_600_000)
    .sort((a, b) => b.zeit - a.zeit)
    .slice(0, FEED_EINTRAEGE);

  const eintraege = meldungen.map(({ thema, meldung, zeit }) => {
    const titel = meldungText(meldung, 'titel', sprache) || thema.titel;
    const text = meldungText(meldung, 'text', sprache);
    const quellen = meldung.quellen.filter((q) => q.name && q.url);
    const html =
      `<p>${xml(text)}</p>` +
      (quellen.length
        ? `<p>${QUELLEN[sprache]}: ${quellen.map((q) => `<a href="${xml(q.url)}">${xml(q.name)}</a>`).join(' · ')}</p>`
        : '');
    return [
      '    <item>',
      `      <title>${xml(titel)}</title>`,
      `      <link>${xml(eintragLink(thema.id, sprache))}</link>`,
      `      <guid isPermaLink="false">${xml(`${SEITEN_URL}${themaPfad(thema.id)}#${new Date(zeit).toISOString()}`)}</guid>`,
      `      <pubDate>${new Date(zeit).toUTCString()}</pubDate>`,
      `      <category>${xml(thema.rubrik)}</category>`,
      `      <description>${xml(html)}</description>`,
      '    </item>',
    ].join('\n');
  });

  const selbst = sprachUrl(FEED_PFAD, sprache);
  const neueste = meldungen[0]?.zeit ?? Date.parse(daten.stand);
  return [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
    '  <channel>',
    `    <title>${xml(SEITEN_TITEL[sprache])}</title>`,
    `    <link>${xml(sprachUrl('/', sprache))}</link>`,
    `    <description>${xml(SEITEN_BESCHREIBUNGEN[sprache])}</description>`,
    `    <language>${sprache}</language>`,
    `    <atom:link href="${xml(selbst)}" rel="self" type="application/rss+xml"/>`,
    ...(Number.isFinite(neueste) ? [`    <lastBuildDate>${new Date(neueste).toUTCString()}</lastBuildDate>`] : []),
    '    <ttl>60</ttl>',
    `    <image><url>${SEITEN_URL}/icons/gazet-logo.png</url><title>${xml(SEITEN_TITEL[sprache])}</title><link>${xml(sprachUrl('/', sprache))}</link></image>`,
    ...eintraege,
    '  </channel>',
    '</rss>',
  ].join('\n');
}

/** Pfad des Feeds in einer Sprache (für <link rel="alternate">). */
export function feedPfad(sprache: Sprache): string {
  return mitSprache(FEED_PFAD, sprache);
}
