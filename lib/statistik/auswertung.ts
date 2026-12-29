import type { TagesZahlen } from './speicher';
import { ANDERE } from './zaehlen';
import type { Merkmal } from './zaehlen';

/** Voreinstellungen plus frei gewählter Bereich („eigen“). */
export type Zeitraum = 'tag' | 'woche' | '30' | '365' | 'alle' | 'eigen';

export interface Bereich {
  /** Erster Tag (JJJJ-MM-TT); leer = ohne Beginn. */
  von: string;
  /** Letzter Tag (JJJJ-MM-TT), einschließlich. */
  bis: string;
}

export interface Punkt {
  /** Tag (JJJJ-MM-TT) oder Monat (JJJJ-MM). */
  schluessel: string;
  aufrufe: number;
  besuche: number;
}

const TAG_MS = 864e5;
/** Bis zu dieser Zahl an Tagen gibt es einen Punkt je Tag, sonst je Monat. */
const MAX_TAGE_JE_TAG = 62;

const DATUM = /^\d{4}-\d{2}-\d{2}$/;

/** Gültiges Datum im Format JJJJ-MM-TT (keine Überläufe wie 2026-02-31). */
export function istDatum(s: string | undefined): s is string {
  if (!s || !DATUM.test(s)) return false;
  return new Date(`${s}T00:00:00Z`).toISOString().slice(0, 10) === s;
}

/** Verschiebt einen Tag (JJJJ-MM-TT) um n Tage. */
export function addTage(tag: string, n: number): string {
  return new Date(Date.parse(`${tag}T00:00:00Z`) + n * TAG_MS).toISOString().slice(0, 10);
}

/** Anzahl Tage von `von` bis `bis`, beide eingeschlossen. */
export function tageZwischen(von: string, bis: string): number {
  return Math.round((Date.parse(`${bis}T00:00:00Z`) - Date.parse(`${von}T00:00:00Z`)) / TAG_MS) + 1;
}

const TAGE_JE_ZEITRAUM = { tag: 1, woche: 7, '30': 30, '365': 365 } as const;

/**
 * Der gewählte Zeitraum. „eigen“ braucht zwei gültige Tage (die Reihenfolge wird getauscht, falls nötig);
 * fehlt etwas, gilt der Vorgabewert „30“. Die festen Zeiträume enden heute oder, beim Zurückblättern, am Tag `bis`.
 */
export function bereich(zeitraum: Zeitraum, heute: string, von?: string, bis?: string): Bereich {
  if (zeitraum === 'alle') return { von: '', bis: heute };
  if (zeitraum === 'eigen') {
    if (istDatum(von) && istDatum(bis)) return von <= bis ? { von, bis } : { von: bis, bis: von };
    return bereich('30', heute);
  }
  const ende = istDatum(bis) && bis < heute ? bis : heute;
  return { von: addTage(ende, 1 - TAGE_JE_ZEITRAUM[zeitraum]), bis: ende };
}

/**
 * Der gleich lange Zeitraum direkt davor (-1) oder danach (1).
 * Nach vorn endet er spätestens heute. null = dort gibt es keine Daten mehr (vor `ersterTag` oder nach heute).
 */
export function blaettern(b: Bereich, richtung: -1 | 1, heute: string, ersterTag: string | undefined): Bereich | null {
  if (b.von === '') return null;
  const laenge = tageZwischen(b.von, b.bis);
  if (richtung === -1) {
    return ersterTag !== undefined && ersterTag < b.von ? { von: addTage(b.von, -laenge), bis: addTage(b.von, -1) } : null;
  }
  if (b.bis >= heute) return null;
  const naechstes = addTage(b.bis, laenge);
  const bis = naechstes < heute ? naechstes : heute;
  return { von: addTage(bis, 1 - laenge), bis };
}

/** Erster Tag des Zeitraums (leer = alle). */
export function abTag(zeitraum: Zeitraum, heute: string, von?: string, bis?: string): string {
  return bereich(zeitraum, heute, von, bis).von;
}

/**
 * Zahlen ohne interne und sonstige Seiten (Kanal, Statistik, unbekannte Adressen).
 * Aufrufe stimmen immer. Besuche, Herkunft, Orte, Geräte und Sprachen lassen sich nur für Aufrufe abziehen,
 * die schon getrennt gezählt wurden; für ältere gilt höchstens ein Besuch je verbliebenem Aufruf.
 */
export function ohneAndere(tage: TagesZahlen[]): TagesZahlen[] {
  return tage.map(({ andere, ...t }) => {
    const aufrufe = Math.max(0, t.aufrufe - (t.merkmale.seite[ANDERE] ?? 0));
    const merkmale = Object.fromEntries(
      Object.entries(t.merkmale).map(([m, werte]) => [
        m,
        Object.fromEntries(
          Object.entries(werte)
            .map(([wert, n]): [string, number] => [wert, n - (andere?.merkmale[m as Merkmal][wert] ?? 0)])
            .filter(([wert, n]) => n > 0 && !(m === 'seite' && wert === ANDERE)),
        ),
      ]),
    ) as TagesZahlen['merkmale'];
    return { ...t, aufrufe, besuche: Math.min(aufrufe, Math.max(0, t.besuche - (andere?.besuche ?? 0))), merkmale };
  });
}

/** Letzter Tag, an dem interne und sonstige Aufrufe noch nicht (vollständig) getrennt gezählt wurden. */
export function letzterUngetrennterTag(tage: TagesZahlen[]): string | undefined {
  return tage.filter((t) => (t.merkmale.seite[ANDERE] ?? 0) > (t.andere?.aufrufe ?? 0)).at(-1)?.tag;
}

/** Verlauf: ein Punkt je Tag (fehlende Tage mit 0) bis 62 Tage, sonst ein Punkt je Monat. */
export function verlauf(tage: TagesZahlen[], b: Bereich): Punkt[] {
  if (b.von !== '' && tageZwischen(b.von, b.bis) <= MAX_TAGE_JE_TAG) {
    const nachTag = new Map(tage.map((t) => [t.tag, t]));
    return Array.from({ length: tageZwischen(b.von, b.bis) }, (_, i) => {
      const tag = addTage(b.von, i);
      const t = nachTag.get(tag);
      return { schluessel: tag, aufrufe: t?.aufrufe ?? 0, besuche: t?.besuche ?? 0 };
    });
  }
  const monate = new Map<string, Punkt>();
  for (const t of tage) {
    const m = t.tag.slice(0, 7);
    const p = monate.get(m) ?? { schluessel: m, aufrufe: 0, besuche: 0 };
    p.aufrufe += t.aufrufe;
    p.besuche += t.besuche;
    monate.set(m, p);
  }
  return [...monate.values()].sort((a, b2) => a.schluessel.localeCompare(b2.schluessel));
}

/** Summe je Wert eines Merkmals über alle Tage, absteigend. */
export function rangliste(tage: TagesZahlen[], merkmal: Merkmal, max = 15): [string, number][] {
  const summe = new Map<string, number>();
  for (const t of tage) for (const [wert, n] of Object.entries(t.merkmale[merkmal])) summe.set(wert, (summe.get(wert) ?? 0) + n);
  return [...summe.entries()].sort((a, b) => b[1] - a[1]).slice(0, max);
}

export interface AnzeigenErgebnis {
  platz: string;
  id: string;
  gesehen: number;
  klicks: number;
}

/** Je Werbeplatz und Anzeige: wie oft gesehen, wie oft angeklickt. */
export function anzeigenErgebnisse(tage: TagesZahlen[]): AnzeigenErgebnis[] {
  const summe = new Map<string, AnzeigenErgebnis>();
  for (const t of tage) {
    for (const [schluessel, n] of Object.entries(t.merkmale.anzeige)) {
      const [platz, ereignis, id] = schluessel.split('|');
      const e = summe.get(`${platz}|${id}`) ?? { platz, id, gesehen: 0, klicks: 0 };
      if (ereignis === 'klick') e.klicks += n;
      else e.gesehen += n;
      summe.set(`${platz}|${id}`, e);
    }
  }
  return [...summe.values()].sort((a, b) => b.gesehen - a.gesehen);
}

/** Aufrufe der beiden Seitentypen mit Werbeplatz. */
export function platzAufrufe(tage: TagesZahlen[]): { start: number; dossier: number } {
  const r = { start: 0, dossier: 0 };
  for (const t of tage) {
    for (const [seite, n] of Object.entries(t.merkmale.seite)) {
      if (seite === '/') r.start += n;
      else if (seite.startsWith('/dossier/')) r.dossier += n;
    }
  }
  return r;
}

/** CSV mit einer Zeile je Tag, Merkmal und Wert (Semikolon, für Excel in Deutschland). */
export function alsCsv(tage: TagesZahlen[]): string {
  const zeilen = ['tag;merkmal;wert;anzahl'];
  const feld = (s: string) => (/[;"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s);
  for (const t of tage) {
    zeilen.push(`${t.tag};gesamt;aufrufe;${t.aufrufe}`, `${t.tag};gesamt;besuche;${t.besuche}`);
    for (const [merkmal, werte] of Object.entries(t.merkmale)) {
      for (const [wert, n] of Object.entries(werte)) zeilen.push(`${t.tag};${merkmal};${feld(wert)};${n}`);
    }
  }
  return `${zeilen.join('\n')}\n`;
}
