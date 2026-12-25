import { rssFeed } from '@/lib/zeitung/feed';
import { ladeZeitung } from '@/lib/zeitung/lade-daten';

export const revalidate = 600;

/** RSS-Feed Deutsch (per Middleware unter gazet.morisyen.de/feed.xml). */
export async function GET(): Promise<Response> {
  return new Response(rssFeed(await ladeZeitung(), 'de'), {
    headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' },
  });
}
