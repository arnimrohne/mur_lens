/**
 * Beitrag für den WhatsApp-Kanal: die wichtigsten Themen des Tages mit je einem Satz und Link.
 * WhatsApp bietet für Kanäle keine Schnittstelle; der Text wird auf /kanal kopiert und von Hand gepostet.
 */

import { istAktiv, istImTopBereich } from './ausgabe';
import { SEITEN_URL } from './seite';
import { mitSprache } from './sprach-pfade';
import { meldungText, tagLang } from './sprache';
import { themaPfad } from './teilen';
import type { RubrikId, Sprache, Thema, ZeitungDaten } from './types';

/** Merkmal in den Links, damit die eigene Statistik Besucher aus dem Kanal als „WhatsApp“ zählt. */
export const KANAL_VIA = 'whatsapp';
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

/** Öffentliche Adresse mit Kanal-Merkmal. */
export function kanalLink(pfad: string, sprache: Sprache): string {
  return `${SEITEN_URL}${mitSprache(pfad, sprache)}?via=${KANAL_VIA}`;
}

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

/** Fertiger Beitragstext im WhatsApp-Format (*fett*). */
export function kanalBeitrag(daten: ZeitungDaten, sprache: Sprache, jetzt: number): { text: string; themen: Thema[] } {
  const themen = kanalThemen(daten, jetzt);
  const t = TEXTE[sprache];
  const zeilen = [`*Gazet Morisyen* · ${tagLang(jetzt, sprache)}`, ''];
  if (daten.ticker) {
    const stufe = daten.ticker.warnstufe ? ` – ${daten.ticker.warnstufe[sprache] || daten.ticker.warnstufe.de}` : '';
    zeilen.push(`⚠️ *${daten.ticker.anlass[sprache] || daten.ticker.anlass.de}${stufe}*`, kanalLink('/', sprache), '');
  }
  zeilen.push(t.einleitung, '');
  for (const thema of themen) {
    const meldung = thema.updates[0];
    zeilen.push(
      `${SYMBOL[thema.rubrik] ?? '▪️'} *${meldungText(meldung, 'titel', sprache) || thema.titel}*`,
      ersterSatz(meldungText(meldung, 'text', sprache)),
      kanalLink(themaPfad(thema.id), sprache),
      '',
    );
  }
  zeilen.push(t.alle, kanalLink('/', sprache));
  return { text: zeilen.join('\n'), themen };
}
