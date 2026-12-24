import { rssFeed } from '@/lib/zeitung/feed';
import { ladeZeitung } from '@/lib/zeitung/lade-daten';
import { PRAEFIX_SPRACHEN } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';

export const revalidate = 600;
export const dynamicParams = false;

export function generateStaticParams(): { lang: string }[] {
  return PRAEFIX_SPRACHEN.map((lang) => ({ lang }));
}

/** RSS-Feed Französisch und Englisch (gazet.morisyen.de/fr/feed.xml, /en/feed.xml). */
export async function GET(_anfrage: Request, { params }: { params: Promise<{ lang: string }> }): Promise<Response> {
  const { lang } = await params;
  if (!(PRAEFIX_SPRACHEN as readonly string[]).includes(lang)) return new Response('Nicht gefunden', { status: 404 });
  return new Response(rssFeed(await ladeZeitung(), lang as Sprache), {
    headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' },
  });
}
