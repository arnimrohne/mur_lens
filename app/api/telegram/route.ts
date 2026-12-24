import { NextResponse } from 'next/server';

import { mitGeheimnisBerechtigt } from '@/lib/newsletter/berechtigung';
import { sendeTagesbeitrag } from '@/lib/zeitung/telegram';

export const dynamic = 'force-dynamic';

/**
 * Täglicher Telegram-Beitrag, ausgelöst vom Vercel-Cron (vercel.json). Vercel schickt dabei
 * `Authorization: Bearer <CRON_SECRET>`; ohne CRON_SECRET wird nichts gesendet.
 */
export async function GET(anfrage: Request): Promise<NextResponse> {
  const geheimnis = process.env.CRON_SECRET;
  if (!geheimnis || !mitGeheimnisBerechtigt(anfrage, geheimnis)) {
    return NextResponse.json({ fehler: 'nicht_berechtigt' }, { status: 401 });
  }
  const ergebnis = await sendeTagesbeitrag();
  return NextResponse.json(ergebnis, { status: ergebnis.gesendet || ergebnis.grund !== 'fehler' ? 200 : 502 });
}
