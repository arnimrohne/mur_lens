import { ladeZeitung } from '@/lib/zeitung/lade-daten';
import { SEITEN_NAME } from '@/lib/zeitung/seite';
import { SPRACHEN } from '@/lib/zeitung/sprach-pfade';
import { meldungText } from '@/lib/zeitung/sprache';
import { themaUrl } from '@/lib/zeitung/teilen';

export const revalidate = 600;

/** Höchstens so alt dürfen Einträge einer Google-News-Sitemap sein. */
const ZWEI_TAGE_MS = 48 * 3600 * 1000;

function xml(text: string): string {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/** Google-News-Sitemap: Themen mit einer Meldung in den letzten 48 Stunden (per Middleware unter /news-sitemap.xml). */
export async function GET(): Promise<Response> {
  const daten = await ladeZeitung();
  const grenze = Date.now() - ZWEI_TAGE_MS;
  const neu = daten.themen
    .filter((t) => Date.parse(t.aktualisiert) >= grenze)
    .sort((a, b) => Date.parse(b.aktualisiert) - Date.parse(a.aktualisiert))
    .slice(0, 330); // Google: höchstens 1000 Einträge je News-Sitemap (3 Sprachen)
  // Jede Sprachfassung ist ein eigener Eintrag mit Titel und Sprache.
  const eintraege = neu.flatMap((t) =>
    SPRACHEN.map(
      (sprache) =>
        '  <url>' +
        `<loc>${xml(themaUrl(t.id, sprache))}</loc>` +
        '<news:news><news:publication>' +
        `<news:name>${xml(SEITEN_NAME)}</news:name><news:language>${sprache}</news:language>` +
        '</news:publication>' +
        `<news:publication_date>${new Date(t.aktualisiert).toISOString()}</news:publication_date>` +
        `<news:title>${xml(meldungText(t.updates[0], 'titel', sprache))}</news:title>` +
        '</news:news></url>',
    ),
  );
  const text = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">',
    ...eintraege,
    '</urlset>',
  ].join('\n');
  return new Response(text, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
