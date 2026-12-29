import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

import { zaehleAnzeige, zaehleAufruf } from '@/lib/statistik/speicher';
import { anzeigenFeld, EIGENES_GERAET, geraet, herkunft, herkunftAusVia, istBot, land, mauritiusTag, stadt, seiteUndSprache } from '@/lib/statistik/zaehlen';
import { ANZEIGEN } from '@/lib/zeitung/anzeigen';
import { SEITEN_HOST } from '@/lib/zeitung/seite';

export const dynamic = 'force-dynamic';

/**
 * Nimmt einen Seitenaufruf entgegen (per navigator.sendBeacon, Text mit JSON {p: Pfad, r: Referrer})
 * oder das Signal einer Werbefläche ({a: Platz, e: gesehen/klick, i: Anzeige}) und erhöht die Tageszähler. Es wird nichts über die Person gespeichert.
 */
export async function POST(anfrage: NextRequest): Promise<Response> {
  const ua = anfrage.headers.get('user-agent') ?? '';
  const host = (anfrage.headers.get('host') ?? '').split(':')[0].toLowerCase();
  if (istBot(ua) || host !== SEITEN_HOST || anfrage.cookies.has(EIGENES_GERAET)) return new NextResponse(null, { status: 204 });
  try {
    const roh = JSON.parse((await anfrage.text()).slice(0, 2000)) as { p?: unknown; r?: unknown; v?: unknown; a?: unknown; e?: unknown; i?: unknown };
    if (roh.a !== undefined) {
      const feld = anzeigenFeld(roh.a, roh.e, roh.i, ANZEIGEN.map((a) => a.id));
      if (feld) await zaehleAnzeige(mauritiusTag(Date.now()), feld);
      return new NextResponse(null, { status: 204 });
    }
    const pfad = typeof roh.p === 'string' ? roh.p : '/';
    const { seite, sprache } = seiteUndSprache(pfad);
    const via = herkunftAusVia(roh.v);
    const quelle = via ? { herkunft: via, intern: false } : herkunft(typeof roh.r === 'string' ? roh.r : '', SEITEN_HOST);
    const landCode = land(anfrage.headers.get('x-vercel-ip-country'));
    await zaehleAufruf({
      tag: mauritiusTag(Date.now()),
      besuch: !quelle.intern,
      seite,
      sprache,
      herkunft: quelle.herkunft,
      land: landCode,
      stadt: stadt(landCode, anfrage.headers.get('x-vercel-ip-city')),
      geraet: geraet(ua),
    });
  } catch (fehler) {
    console.warn('Statistik: Aufruf nicht gezählt', fehler);
  }
  return new NextResponse(null, { status: 204 });
}
