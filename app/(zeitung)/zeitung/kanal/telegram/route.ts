import { NextResponse } from 'next/server';

import { sendeTagesbeitrag } from '@/lib/zeitung/telegram';

export const dynamic = 'force-dynamic';

/** Knopf „Jetzt an Telegram senden“ auf /kanal (Passwortschutz über die Middleware). */
export async function POST(anfrage: Request): Promise<NextResponse> {
  const ergebnis = await sendeTagesbeitrag();
  const status = ergebnis.gesendet ? 'gesendet' : ergebnis.grund;
  // Zurück zur aufrufenden Seite (gazet.morisyen.de/kanal oder /zeitung/kanal), nur auf demselben Host.
  const eigen = new URL(anfrage.url);
  let pfad = '/kanal';
  try {
    const herkunft = new URL(anfrage.headers.get('referer') ?? '');
    if (herkunft.host === eigen.host && /\/kanal$/.test(herkunft.pathname)) pfad = herkunft.pathname;
  } catch {
    // ohne Referer: /kanal
  }
  const zurueck = new URL(pfad, eigen);
  zurueck.searchParams.set('telegram', status);
  // Antwort von Telegram (enthält nie das Token) zur Fehlersuche anzeigen.
  if (!ergebnis.gesendet && ergebnis.grund === 'fehler') zurueck.searchParams.set('meldung', ergebnis.meldung.slice(0, 200));
  return NextResponse.redirect(zurueck, 303);
}
