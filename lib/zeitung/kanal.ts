/**
 * Beitrag für die Kanäle: die wichtigsten Themen des Tages mit je einem Satz und Link.
 * WhatsApp bietet für Kanäle keine Schnittstelle; der Text wird auf /kanal kopiert und von Hand gepostet.
 * Telegram bekommt denselben Beitrag automatisch über den Bot (HTML-Format).
 */

import { istAktiv, istImTopBereich } from './ausgabe';
import { SEITEN_NAME, SEITEN_URL } from './seite';
import { mitSprache } from './sprach-pfade';
import { meldungText, tagLang } from './sprache';
import { themaPfad } from './teilen';
import type { RubrikId, Sprache, Thema, ZeitungDaten } from './types';

export type KanalFormat = 'whatsapp' | 'telegram';
export const KANAL_ANZAHL = 3;
const TEXT_MAX = 240;

const SYMBOL: Record<RubrikId, string> = {
  politik: '🏛️',
  wirtschaft: '💼',
  soziales: '👥',
  umwelt: '🌿',
  justiz: '⚖️',
  sport: '⚽',
  alltag: '🏝️',
};

const TEXTE: Record<Sprache, { einleitung: string; alle: string }> = {
  de: { einleitung: 'Das Wichtigste aus Mauritius:', alle: 'Alle Meldungen, Dossiers und die Sendung:' },
  fr: { einleitung: 'L’essentiel de Maurice :', alle: 'Toutes les infos, les dossiers et l’émission :' },
  en: { einleitung: 'Today’s top stories from Mauritius:', alle: 'All news, explainers and the show:' },
};

/** Öffentliche Adresse mit Kanal-Merkmal (?via=…), damit die eigene Statistik die Herkunft erkennt. */
export function kanalLink(pfad: string, sprache: Sprache, format: KanalFormat = 'whatsapp'): string {
  return `${SEITEN_URL}${mitSprache(pfad, sprache)}?via=${format}`;
}

const maskiereHtml = (text: string) => text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

/** Erster Satz (ein Punkt nach einer Zahl wie in „26. November“ beendet keinen Satz), höchstens TEXT_MAX Zeichen. */
export function ersterSatz(text: string): string {
  const sauber = text.replace(/\s+/g, ' ').trim();
  const ende = /(?<!\d)[.!?](?=\s+[A-ZÄÖÜÉÈÀÇ„"«])/.exec(sauber);
  const satz = ende ? sauber.slice(0, ende.index + 1) : sauber;
  if (satz.length <= TEXT_MAX) return satz;
  const kurz = satz.slice(0, TEXT_MAX);
  return `${kurz.slice(0, kurz.lastIndexOf(' ')).replace(/[,;:–-]+$/, '')} …`;
}

/** Top-Themen zuerst, dann die zuletzt aktualisierten aktiven Themen; notfalls die neuesten überhaupt. */
export function kanalThemen(daten: ZeitungDaten, jetzt: number, anzahl = KANAL_ANZAHL): Thema[] {
  const offen = daten.themen.filter((t) => t.status !== 'archiv' && t.updates.length > 0);
  const neueste = (a: Thema, b: Thema) => Date.parse(b.aktualisiert) - Date.parse(a.aktualisiert);
  const top = offen.filter((t) => istImTopBereich(t, jetzt)).sort((a, b) => Number(b.top) - Number(a.top) || neueste(a, b));
  const aktiv = offen.filter((t) => !top.includes(t) && istAktiv(t, jetzt)).sort(neueste);
  const rest = offen.filter((t) => !top.includes(t) && !aktiv.includes(t)).sort(neueste);
  return [...top, ...aktiv, ...rest].slice(0, anzahl);
}

/** Fertiger Beitragstext: WhatsApp mit *fett*, Telegram als HTML mit <b>. */
export function kanalBeitrag(
  daten: ZeitungDaten,
  sprache: Sprache,
  jetzt: number,
  format: KanalFormat = 'whatsapp',
): { text: string; themen: Thema[] } {
  const themen = kanalThemen(daten, jetzt);
  const t = TEXTE[sprache];
  const roh = format === 'telegram' ? maskiereHtml : (x: string) => x;
  const fett = (x: string) => (format === 'telegram' ? `<b>${maskiereHtml(x)}</b>` : `*${x}*`);
  const link = (pfad: string) => kanalLink(pfad, sprache, format);
  const zeilen = [`${fett(SEITEN_NAME)} · ${tagLang(jetzt, sprache)}`, ''];
  if (daten.ticker) {
    const stufe = daten.ticker.warnstufe ? ` – ${daten.ticker.warnstufe[sprache] || daten.ticker.warnstufe.de}` : '';
    zeilen.push(`⚠️ ${fett(`${daten.ticker.anlass[sprache] || daten.ticker.anlass.de}${stufe}`)}`, link('/'), '');
  }
  zeilen.push(roh(t.einleitung), '');
  for (const thema of themen) {
    const meldung = thema.updates[0];
    zeilen.push(
      `${SYMBOL[thema.rubrik] ?? '▪️'} ${fett(meldungText(meldung, 'titel', sprache) || thema.titel)}`,
      roh(ersterSatz(meldungText(meldung, 'text', sprache))),
      link(themaPfad(thema.id)),
      '',
    );
  }
  zeilen.push(roh(t.alle), link('/'));
  return { text: zeilen.join('\n'), themen };
}
