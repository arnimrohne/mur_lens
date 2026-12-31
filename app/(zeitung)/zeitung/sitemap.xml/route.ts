import { ladeArchivListe, ladeDossiers, ladeZeitung } from '@/lib/zeitung/lade-daten';
import { sitemapXml } from '@/lib/zeitung/sitemap';

export const revalidate = 600;

/** Sitemap für gazet.morisyen.de (per Middleware unter /sitemap.xml erreichbar), je Seite alle Sprachfassungen. */
export async function GET(): Promise<Response> {
  const [daten, dossiers, archiv] = await Promise.all([ladeZeitung(), ladeDossiers(), ladeArchivListe()]);
  return new Response(sitemapXml(daten, dossiers, archiv), { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
