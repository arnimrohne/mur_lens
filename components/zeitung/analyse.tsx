'use client';

import { Analytics } from '@vercel/analytics/next';
import { usePathname } from 'next/navigation';
import { useEffect, useRef } from 'react';

/** Früher: Einwilligung zu Google Analytics im localStorage. */
const ALTER_SCHLUESSEL = 'gazet-analyse';

/** Räumt Reste der früheren Google-Analytics-Messung auf (Cookies _ga, _ga_…, _gid und die gespeicherte Wahl). */
function raeumeGoogleAnalyticsAuf(): void {
  try {
    window.localStorage.removeItem(ALTER_SCHLUESSEL);
  } catch {
    // Speicher gesperrt: nichts zu tun.
  }
  const namen = document.cookie
    .split(';')
    .map((c) => c.split('=')[0].trim())
    .filter((n) => n === '_ga' || n.startsWith('_ga_') || n === '_gid');
  if (namen.length === 0) return;
  const host = window.location.hostname;
  const domains = ['', host, `.${host}`, `.${host.split('.').slice(-2).join('.')}`];
  for (const name of namen) {
    for (const domain of domains) {
      document.cookie = `${name}=; Max-Age=0; path=/${domain ? `; domain=${domain}` : ''}`;
    }
  }
}

/**
 * Reichweitenmessung mit Vercel Web Analytics: ohne Cookies und ohne Speicherung auf dem Gerät,
 * daher ohne Einwilligungsbanner.
 */
export function Analyse() {
  useEffect(raeumeGoogleAnalyticsAuf, []);
  useEigeneZaehlung();
  return <Analytics />;
}

/**
 * Eigene Zählung je Seitenaufruf (Tageszähler auf unserem Server, siehe /api/zaehler).
 * Gesendet werden nur Pfad und verweisende Seite; nichts wird auf dem Gerät gespeichert.
 */
function useEigeneZaehlung() {
  const pfad = usePathname();
  const erster = useRef(true);
  useEffect(() => {
    // Beim ersten Aufruf zählt die verweisende Seite; danach ist es ein Wechsel innerhalb der Gazet.
    const r = erster.current ? document.referrer : window.location.origin;
    // Links aus eigenen Kanälen tragen ?via=… (z. B. WhatsApp-Apps senden keinen Referrer).
    const v = erster.current ? new URLSearchParams(window.location.search).get('via') ?? '' : '';
    erster.current = false;
    const daten = JSON.stringify({ p: window.location.pathname, r, v });
    try {
      if (!navigator.sendBeacon?.('/api/zaehler', daten)) {
        void fetch('/api/zaehler', { method: 'POST', body: daten, keepalive: true }).catch(() => undefined);
      }
    } catch {
      // Zählen ist nie wichtiger als die Seite.
    }
  }, [pfad]);
}
