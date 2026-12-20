import type { TagesZahlen } from './speicher';
import type { Merkmal } from './zaehlen';

export type Zeitraum = '30' | '365' | 'alle';

export interface Punkt {
  /** Tag (JJJJ-MM-TT) oder Monat (JJJJ-MM). */
  schluessel: string;
  aufrufe: number;
  besuche: number;
}

/** Erster Tag des Zeitraums (leer = alle). */
export function abTag(zeitraum: Zeitraum, heute: string): string {
  if (zeitraum === 'alle') return '';
  const tage = zeitraum === '30' ? 29 : 364;
  return new Date(Date.parse(`${heute}T00:00:00Z`) - tage * 864e5).toISOString().slice(0, 10);
}

/** 30 Tage: ein Punkt je Tag (fehlende Tage mit 0); länger: ein Punkt je Monat. */
export function verlauf(tage: TagesZahlen[], zeitraum: Zeitraum, heute: string): Punkt[] {
  if (zeitraum === '30') {
    const nachTag = new Map(tage.map((t) => [t.tag, t]));
    const start = Date.parse(`${abTag('30', heute)}T00:00:00Z`);
    return Array.from({ length: 30 }, (_, i) => {
      const tag = new Date(start + i * 864e5).toISOString().slice(0, 10);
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
  return [...monate.values()].sort((a, b) => a.schluessel.localeCompare(b.schluessel));
}

/** Summe je Wert eines Merkmals über alle Tage, absteigend. */
export function rangliste(tage: TagesZahlen[], merkmal: Merkmal, max = 15): [string, number][] {
  const summe = new Map<string, number>();
  for (const t of tage) for (const [wert, n] of Object.entries(t.merkmale[merkmal])) summe.set(wert, (summe.get(wert) ?? 0) + n);
  return [...summe.entries()].sort((a, b) => b[1] - a[1]).slice(0, max);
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
