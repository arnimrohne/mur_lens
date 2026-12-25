/**
 * Automatischer Beitrag im Telegram-Kanal über die offizielle Bot-Schnittstelle.
 * Benötigt TELEGRAM_BOT_TOKEN (geheim) und TELEGRAM_KANAL (z. B. @gazetmorisyen) in Vercel;
 * der Bot muss im Kanal Administrator mit dem Recht „Nachrichten senden“ sein.
 */

import { datenbank } from '@/lib/statistik/speicher';
import { mauritiusTag } from '@/lib/statistik/zaehlen';

import { kanalBeitrag } from './kanal';
import { ladeZeitung } from './lade-daten';

const GESENDET = (tag: string) => `gazet:telegram:gesendet:${tag}`;

export function telegramEinstellungen(): { token: string; kanal: string } | null {
  const token = process.env.TELEGRAM_BOT_TOKEN?.trim();
  const kanal = process.env.TELEGRAM_KANAL?.trim();
  return token && kanal ? { token, kanal } : null;
}

export type TelegramErgebnis =
  | { gesendet: true; themen: number }
  | { gesendet: false; grund: 'nicht_eingerichtet' | 'heute_schon' | 'keine_themen' }
  | { gesendet: false; grund: 'fehler'; meldung: string };

/** Ob heute (Mauritius-Tag) schon gesendet wurde; ohne Datenbank unbekannt (false). */
export async function heuteGesendet(jetzt = Date.now()): Promise<boolean> {
  const db = datenbank();
  return db ? (await db.exists(GESENDET(mauritiusTag(jetzt)))) === 1 : false;
}

/** Sendet den Beitrag des Tages höchstens einmal pro Mauritius-Tag. */
export async function sendeTagesbeitrag(jetzt = Date.now()): Promise<TelegramErgebnis> {
  const einstellungen = telegramEinstellungen();
  if (!einstellungen) return { gesendet: false, grund: 'nicht_eingerichtet' };

  const db = datenbank();
  const schluessel = GESENDET(mauritiusTag(jetzt));
  // Sperre vor dem Senden setzen, damit parallele Aufrufe nicht doppelt posten.
  if (db && (await db.set(schluessel, new Date(jetzt).toISOString(), { nx: true, ex: 3 * 86_400 })) === null) {
    return { gesendet: false, grund: 'heute_schon' };
  }

  try {
    const { text, themen } = kanalBeitrag(await ladeZeitung(), 'de', jetzt, 'telegram');
    if (themen.length === 0) {
      await db?.del(schluessel);
      return { gesendet: false, grund: 'keine_themen' };
    }
    const antwort = await fetch(`https://api.telegram.org/bot${einstellungen.token}/sendMessage`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({
        chat_id: einstellungen.kanal,
        text,
        parse_mode: 'HTML',
        link_preview_options: { is_disabled: true },
      }),
      cache: 'no-store',
    });
    const inhalt = (await antwort.json().catch(() => ({}))) as { ok?: boolean; description?: string };
    if (!antwort.ok || !inhalt.ok) throw new Error(inhalt.description ?? `HTTP ${antwort.status}`);
    return { gesendet: true, themen: themen.length };
  } catch (fehler) {
    await db?.del(schluessel);
    // Fehlermeldungen von Telegram enthalten nie das Token; sicherheitshalber trotzdem entfernen.
    const meldung = (fehler instanceof Error ? fehler.message : String(fehler)).replaceAll(einstellungen.token, '***');
    console.error('Telegram-Versand fehlgeschlagen', meldung);
    return { gesendet: false, grund: 'fehler', meldung };
  }
}
