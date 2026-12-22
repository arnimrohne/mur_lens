import { alsCsv, bereich, istDatum } from '@/lib/statistik/auswertung';
import { ladeTage } from '@/lib/statistik/speicher';
import { mauritiusTag } from '@/lib/statistik/zaehlen';

export const dynamic = 'force-dynamic';

/** Tageszahlen als CSV, optional für einen Zeitbereich (?von=JJJJ-MM-TT&bis=JJJJ-MM-TT; Passwortschutz in der Middleware). */
export async function GET(request: Request): Promise<Response> {
  const url = new URL(request.url);
  const von = url.searchParams.get('von') ?? undefined;
  const bis = url.searchParams.get('bis') ?? undefined;
  const heute = mauritiusTag(Date.now());
  const zeitraum = istDatum(von) && istDatum(bis) ? 'eigen' : 'alle';
  const b = bereich(zeitraum, heute, von, bis);
  const tage = (await ladeTage(b.von)).filter((t) => t.tag <= b.bis);
  const csv = alsCsv(tage);
  return new Response(`\uFEFF${csv}`, {
    headers: {
      'Content-Type': 'text/csv; charset=utf-8',
      'Content-Disposition': 'attachment; filename="gazet-statistik.csv"',
      'Cache-Control': 'no-store',
      'X-Robots-Tag': 'noindex',
    },
  });
}
