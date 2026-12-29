import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

import { EIGENES_GERAET } from '@/lib/statistik/zaehlen';
import { SEITEN_HOST } from '@/lib/zeitung/seite';

const ZEITUNG_PFAD = '/zeitung';

/**
 * Auf gazet.morisyen.de wird direkt die Zeitung ausgeliefert:
 *   /             → /zeitung
 *   /impressum    → /zeitung/impressum
 *   /robots.txt   → /zeitung/robots.txt
 * Aufrufe von /zeitung/… werden auf die kurze Adresse umgeleitet.
 * Alle anderen Hosts (MUR Lens) bleiben unverändert.
 */
export function middleware(anfrage: NextRequest): NextResponse {
  // Statistik und Kanal-Beitrag nur mit Passwort (auf jedem Host, auch unter /zeitung/…).
  if (/^\/(zeitung\/)?(statistik|kanal)(\/|$)/.test(anfrage.nextUrl.pathname)) {
    const gesperrt = statistikGesperrt(anfrage);
    if (gesperrt) return gesperrt;
    // Wer das Passwort kennt, gehört zur Redaktion: Dieses Gerät zählt in der Statistik nicht mehr mit.
    const antwort = weiterleiten(anfrage);
    antwort.cookies.set(EIGENES_GERAET, '1', { path: '/', maxAge: 400 * 86400, httpOnly: true, sameSite: 'lax', secure: anfrage.nextUrl.protocol === 'https:' });
    return antwort;
  }
  return weiterleiten(anfrage);
}

function weiterleiten(anfrage: NextRequest): NextResponse {
  const host = (anfrage.headers.get('host') ?? '').split(':')[0].toLowerCase();
  if (host !== SEITEN_HOST) return NextResponse.next();

  const { pathname } = anfrage.nextUrl;

  // Icons der Zeitung (Dodo) direkt ausliefern, nicht auf die Wurzel umleiten.
  if (/^\/zeitung\/(icon|apple-icon)/.test(pathname)) return NextResponse.next();

  if (pathname === ZEITUNG_PFAD || pathname.startsWith(`${ZEITUNG_PFAD}/`)) {
    const ziel = anfrage.nextUrl.clone();
    ziel.pathname = pathname.slice(ZEITUNG_PFAD.length) || '/';
    return NextResponse.redirect(ziel, 308);
  }

  const ziel = anfrage.nextUrl.clone();
  ziel.pathname = pathname === '/' ? ZEITUNG_PFAD : `${ZEITUNG_PFAD}${pathname}`;
  return NextResponse.rewrite(ziel);
}

/** Basic-Auth mit STATISTIK_PASSWORT (Benutzername beliebig); ohne Passwort gibt es die Seite nicht. */
function statistikGesperrt(anfrage: NextRequest): NextResponse | null {
  const passwort = process.env.STATISTIK_PASSWORT;
  if (!passwort) return new NextResponse('Nicht gefunden', { status: 404 });
  const kopf = anfrage.headers.get('authorization') ?? '';
  if (kopf.startsWith('Basic ')) {
    try {
      const klar = atob(kopf.slice(6));
      if (klar.slice(klar.indexOf(':') + 1) === passwort) return null;
    } catch {
      // ungültige Kodierung: wie falsches Passwort
    }
  }
  return new NextResponse('Anmeldung erforderlich', {
    status: 401,
    headers: { 'WWW-Authenticate': 'Basic realm="Gazet Morisyen Statistik", charset="UTF-8"', 'Cache-Control': 'no-store' },
  });
}

export const config = {
  // Next.js-Interna, API-Routen und App-Dateien auslassen.
  matcher: ['/((?!_next/|_vercel/|api/|favicon\\.ico|icon|apple-icon|manifest\\.json|icons/|bilder/).*)'],
};
