/**
 * Meldungen auf der Mauritius-Karte: Themen der letzten Tage, gruppiert nach Ort.
 * Ort = thema.ort / thema.koordinaten (von der Redaktion gesetzt), sonst ein bekannter Ort, der im Titel oder
 * Text der neuesten Meldung genannt wird. Themen ohne Ort zählen als „landesweit“.
 */

import { kartenort, ORTSNAMEN, ortNachName } from './karte';
import type { Kartenort } from './karte';
import type { InselId, Thema, ZeitungDaten } from './types';

export interface KartenPunkt {
  schluessel: string;
  name: string;
  insel: InselId;
  /** Lage im Insel-Piktogramm (0–100), fehlt bei „ganze Insel“. */
  nadel?: { x: number; y: number };
  themen: Thema[];
}

export interface KartenMeldungen {
  punkte: KartenPunkt[];
  landesweit: number;
  tage: number;
}

const TAG_MS = 86_400_000;

function ortImText(thema: Thema): Kartenort | undefined {
  const u = thema.updates[0];
  const text = `${u.titel} ${u.text}`;
  for (const name of ORTSNAMEN) {
    const muster = new RegExp(`(?<![\\p{L}-])${name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![\\p{L}-])`, 'u');
    if (muster.test(text)) return ortNachName(name);
  }
  return undefined;
}

export function kartenMeldungen(daten: ZeitungDaten, jetzt: number, tage = 14): KartenMeldungen {
  const grenze = jetzt - tage * TAG_MS;
  const themen = daten.themen
    .filter((t) => Date.parse(t.aktualisiert) >= grenze)
    .sort((a, b) => Date.parse(b.aktualisiert) - Date.parse(a.aktualisiert));
  const punkte = new Map<string, KartenPunkt>();
  let landesweit = 0;
  for (const thema of themen) {
    const ort = kartenort(thema) ?? ortImText(thema);
    if (!ort) {
      landesweit += 1;
      continue;
    }
    // Insel ohne Ort (z. B. „Mauritius“) gilt als landesweit; Rodrigues/Réunion als eigener Punkt.
    if (!ort.nadel && ort.insel === 'mauritius') {
      landesweit += 1;
      continue;
    }
    const name = ort.name ?? ort.insel;
    const schluessel = ort.nadel ? `${ort.insel}:${ort.nadel.x.toFixed(0)}:${ort.nadel.y.toFixed(0)}` : ort.insel;
    const punkt = punkte.get(schluessel) ?? { schluessel, name, insel: ort.insel, nadel: ort.nadel, themen: [] };
    punkt.themen.push(thema);
    punkte.set(schluessel, punkt);
  }
  return { punkte: [...punkte.values()], landesweit, tage };
}

/**
 * Schiebt dicht liegende Nadeln auseinander (in Prozent der Kartenfläche), damit jede antippbar bleibt.
 * Wenige Durchgänge gegenseitiger Abstoßung genügen für die paar Punkte einer Insel.
 */
export function auseinander(lagen: { x: number; y: number }[], abstand: number): { x: number; y: number }[] {
  const p = lagen.map((l) => ({ ...l }));
  for (let runde = 0; runde < 40; runde += 1) {
    let bewegt = false;
    for (let i = 0; i < p.length; i += 1) {
      for (let j = i + 1; j < p.length; j += 1) {
        let dx = p[j].x - p[i].x;
        let dy = p[j].y - p[i].y;
        let d = Math.hypot(dx, dy);
        if (d >= abstand) continue;
        if (d < 1e-6) [dx, dy, d] = [Math.cos(j), Math.sin(j), 1];
        const schub = (abstand - d) / 2 + 0.01;
        p[i].x -= (dx / d) * schub; p[i].y -= (dy / d) * schub;
        p[j].x += (dx / d) * schub; p[j].y += (dy / d) * schub;
        bewegt = true;
      }
    }
    if (!bewegt) break;
  }
  return p;
}

export type Seite = 'links' | 'rechts';

/** Geschätzte Schriftmaße in Prozent der Kartenbreite (14 px auf einer Handy-Karte mit rund 260 px). */
const ZEICHEN = 2.9;
const ZEILE = 7;
const ABSTAND = 7;

/**
 * Ortsnamen neben den Punkten: Westküste links (über dem Meer), sonst rechts. Überdeckt ein Name einen anderen
 * oder einen Punkt, wechselt er die Seite; passt er nirgends, bleibt er weg (undefined). Der erste Punkt hat Vorrang.
 */
export function beschriftung(lagen: { x: number; y: number }[], namen: string[]): (Seite | undefined)[] {
  const felder: { x1: number; x2: number; y: number }[] = [];
  return lagen.map(({ x, y }, i) => {
    const breite = namen[i].length * ZEICHEN;
    const wahl: Seite[] = x < 45 ? ['links', 'rechts'] : ['rechts', 'links'];
    for (const seite of wahl) {
      const x1 = seite === 'links' ? x - ABSTAND - breite : x + ABSTAND;
      const feld = { x1, x2: x1 + breite, y };
      const frei =
        felder.every((f) => Math.abs(f.y - y) >= ZEILE || f.x2 <= feld.x1 || f.x1 >= feld.x2) &&
        lagen.every((l, j) => j === i || Math.abs(l.y - y) >= ZEILE || l.x + 4 <= feld.x1 || l.x - 4 >= feld.x2);
      if (frei) {
        felder.push(feld);
        return seite;
      }
    }
    return undefined;
  });
}
