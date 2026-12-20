import { alsCsv } from '@/lib/statistik/auswertung';
import { ladeTage } from '@/lib/statistik/speicher';

export const dynamic = 'force-dynamic';

/** Alle Tageszahlen als CSV (Passwortschutz in der Middleware). */
export async function GET(): Promise<Response> {
  const csv = alsCsv(await ladeTage());
  return new Response(`\uFEFF${csv}`, {
    headers: {
      'Content-Type': 'text/csv; charset=utf-8',
      'Content-Disposition': 'attachment; filename="gazet-statistik.csv"',
      'Cache-Control': 'no-store',
      'X-Robots-Tag': 'noindex',
    },
  });
}
