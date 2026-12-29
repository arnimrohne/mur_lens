import { Redis } from '@upstash/redis';

import { ANDERE_VORSATZ, felder, MERKMALE } from './zaehlen';
import type { Aufruf, Merkmal } from './zaehlen';

/** Ein Hash je Mauritius-Tag, dazu die Menge aller Tage mit Zahlen. */
const TAG_SCHLUESSEL = (tag: string) => `gazet:statistik:tag:${tag}`;
const TAGE = 'gazet:statistik:tage';

let verbindung: Redis | null | undefined;

/** Upstash über die Vercel-Integration (KV_REST_API_…) oder direkt (UPSTASH_REDIS_REST_…); fehlt beides: keine Statistik. */
export function datenbank(): Redis | null {
  if (verbindung !== undefined) return verbindung;
  const url = process.env.KV_REST_API_URL ?? process.env.UPSTASH_REDIS_REST_URL;
  const token = process.env.KV_REST_API_TOKEN ?? process.env.UPSTASH_REDIS_REST_TOKEN;
  verbindung = url && token ? new Redis({ url, token }) : null;
  return verbindung;
}

export async function zaehleAufruf(aufruf: Aufruf): Promise<void> {
  const db = datenbank();
  if (!db) return;
  const p = db.pipeline();
  for (const feld of felder(aufruf)) p.hincrby(TAG_SCHLUESSEL(aufruf.tag), feld, 1);
  p.sadd(TAGE, aufruf.tag);
  await p.exec();
}

/** Zählt, dass eine Werbefläche gesehen oder angeklickt wurde (Feld aus `anzeigenFeld`). */
export async function zaehleAnzeige(tag: string, feld: string): Promise<void> {
  const db = datenbank();
  if (!db) return;
  await db.pipeline().hincrby(TAG_SCHLUESSEL(tag), feld, 1).sadd(TAGE, tag).exec();
}

/** Summen eines Tages. */
export interface Zahlen {
  aufrufe: number;
  besuche: number;
  /** Je Merkmal: Wert → Anzahl. */
  merkmale: Record<Merkmal, Record<string, number>>;
}

export interface TagesZahlen extends Zahlen {
  tag: string;
  /** Davon interne und sonstige Seiten (erst seit Ende Dezember 2026 getrennt gezählt). */
  andere?: Zahlen;
}

function leer(): Zahlen {
  return { aufrufe: 0, besuche: 0, merkmale: { seite: {}, herkunft: {}, land: {}, stadt: {}, geraet: {}, sprache: {}, anzeige: {} } };
}

function trageEin(z: Zahlen, feld: string, n: number): void {
  if (feld === 'aufrufe') z.aufrufe = n;
  else if (feld === 'besuche') z.besuche = n;
  else {
    const trenner = feld.indexOf(':');
    const merkmal = feld.slice(0, trenner) as Merkmal;
    if (MERKMALE.includes(merkmal)) z.merkmale[merkmal][feld.slice(trenner + 1)] = n;
  }
}

/** Liest den Tages-Hash aus der Datenbank. */
export function tagesZahlen(tag: string, hash: Record<string, unknown>): TagesZahlen {
  const z: TagesZahlen = { tag, ...leer() };
  for (const [feld, wert] of Object.entries(hash)) {
    const n = Number(wert) || 0;
    if (feld.startsWith(ANDERE_VORSATZ)) trageEin((z.andere ??= leer()), feld.slice(ANDERE_VORSATZ.length), n);
    else trageEin(z, feld, n);
  }
  return z;
}

/** Erster Tag mit Daten (JJJJ-MM-TT); undefined, wenn es noch keine gibt. */
export async function ersterTag(): Promise<string | undefined> {
  const tage = (await datenbank()?.smembers(TAGE)) as string[] | undefined;
  return tage?.sort().at(0);
}

/** Alle Tage von `ab` (JJJJ-MM-TT, leer = alle) bis `bis` (leer = ohne Ende), aufsteigend. */
export async function ladeTage(ab = '', bis = ''): Promise<TagesZahlen[]> {
  const db = datenbank();
  if (!db) return [];
  const tage = ((await db.smembers(TAGE)) as string[]).filter((t) => t >= ab && (bis === '' || t <= bis)).sort();
  if (tage.length === 0) return [];
  const p = db.pipeline();
  for (const tag of tage) p.hgetall(TAG_SCHLUESSEL(tag));
  const hashes = (await p.exec()) as (Record<string, unknown> | null)[];
  return tage.map((tag, i) => tagesZahlen(tag, hashes[i] ?? {}));
}
