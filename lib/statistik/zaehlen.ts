/**
 * Eigene Reichweitenmessung ohne Cookies: Jeder Seitenaufruf erhöht nur Tageszähler
 * (Seite, Herkunft, Land, Stadt, Gerät, Sprache). Keine IP-Adresse, keine Kennung, nichts auf dem Gerät.
 */

export type Merkmal = 'seite' | 'herkunft' | 'land' | 'stadt' | 'geraet' | 'sprache' | 'anzeige';
export const MERKMALE: Merkmal[] = ['seite', 'herkunft', 'land', 'stadt', 'geraet', 'sprache', 'anzeige'];

export interface Aufruf {
  tag: string;
  /** Kam der Leser von außen (nicht von einer anderen Seite der Gazet)? Dann zählt er als Besuch. */
  besuch: boolean;
  seite: string;
  herkunft: string;
  land: string;
  /** „DE|Berlin“; ungefähr, aus der IP-Adresse von Vercel ermittelt (die IP selbst wird nicht gespeichert). */
  stadt: string;
  geraet: string;
  sprache: string;
}

/** Kalendertag auf Mauritius (UTC+4, ohne Sommerzeit). */
export function mauritiusTag(zeit: number): string {
  return new Date(zeit + 4 * 3600_000).toISOString().slice(0, 10);
}

const SEITEN = [
  /^\/$/,
  /^\/thema\/[a-z0-9-]{1,80}$/,
  /^\/dossier\/[a-z0-9-]{1,80}$/,
  /^\/dossiers$/,
  /^\/newsletter(\/[a-z-]{1,30})?$/,
  /^\/(zyklon|so-arbeiten-wir|presse|werbung|impressum|datenschutz|nutzungsbedingungen)$/,
];

/** Pfad ohne Sprachpräfix; unbekannte Pfade werden zu „andere“ (keine beliebigen Schlüssel in der Datenbank). */
export function seiteUndSprache(pfad: string): { seite: string; sprache: string } {
  let p = (pfad.split(/[?#]/)[0] || '/').replace(/^\/zeitung(?=\/|$)/, '') || '/';
  let sprache = 'de';
  const praefix = /^\/(fr|en)(?=\/|$)/.exec(p);
  if (praefix) {
    sprache = praefix[1];
    p = p.slice(3) || '/';
  }
  if (p.length > 1) p = p.replace(/\/$/, '');
  return { seite: SEITEN.some((m) => m.test(p)) ? p : ANDERE, sprache };
}

const QUELLEN: [RegExp, string][] = [
  [/(^|\.)google\./, 'Google'],
  [/(^|\.)bing\.com$/, 'Bing'],
  [/(^|\.)duckduckgo\.com$/, 'DuckDuckGo'],
  [/(^|\.)ecosia\.org$/, 'Ecosia'],
  [/(^|\.)(facebook\.com|fb\.com|fb\.me)$/, 'Facebook'],
  [/(^|\.)instagram\.com$/, 'Instagram'],
  [/(^|\.)(whatsapp\.com|wa\.me)$/, 'WhatsApp'],
  [/(^|\.)(t\.me|telegram\.org)$/, 'Telegram'],
  [/(^|\.)(youtube\.com|youtu\.be)$/, 'YouTube'],
  [/(^|\.)(t\.co|x\.com|twitter\.com)$/, 'X'],
  [/(^|\.)reddit\.com$/, 'Reddit'],
  [/(^|\.)linkedin\.com$/, 'LinkedIn'],
  [/(^|\.)(chatgpt\.com|openai\.com|claude\.ai|perplexity\.ai)$/, 'KI-Assistenten'],
];

/** Kennzeichen ?via=… in Links aus eigenen Kanälen; nur bekannte Werte, sonst nichts. */
const VIA: Record<string, string> = { whatsapp: 'WhatsApp', telegram: 'Telegram', youtube: 'YouTube', rss: 'RSS', newsletter: 'Newsletter' };

export function herkunftAusVia(via: unknown): string | undefined {
  return typeof via === 'string' ? VIA[via.toLowerCase()] : undefined;
}

/** Herkunft aus dem Referrer: bekannte Dienste mit Namen, sonst der Hostname, ohne Referrer „direkt“. */
export function herkunft(referrer: string, eigenerHost: string): { herkunft: string; intern: boolean } {
  let host = '';
  try {
    host = new URL(referrer).hostname.toLowerCase().replace(/^www\./, '');
  } catch {
    return { herkunft: 'direkt', intern: false };
  }
  if (!host) return { herkunft: 'direkt', intern: false };
  if (host === eigenerHost || host === 'localhost') return { herkunft: 'intern', intern: true };
  for (const [muster, name] of QUELLEN) if (muster.test(host)) return { herkunft: name, intern: false };
  return { herkunft: /^[a-z0-9.-]{1,60}$/.test(host) ? host : 'andere', intern: false };
}

/**
 * Cookie für Geräte der Redaktion: Die Middleware setzt es nur nach dem Passwort für Statistik oder Kanal,
 * /api/zaehler zählt solche Geräte nicht mit. Leser bekommen es nie.
 */
export const EIGENES_GERAET = 'gazet-nicht-zaehlen';

const BOT = /bot|crawl|spider|slurp|headless|lighthouse|pagespeed|preview|monitor|curl|wget|python|vercel/i;

export function istBot(ua: string): boolean {
  return !ua || BOT.test(ua);
}

export function geraet(ua: string): string {
  if (/iPad|Tablet|(Android(?!.*Mobile))/i.test(ua)) return 'Tablet';
  if (/Mobi|iPhone|Android/i.test(ua)) return 'Handy';
  return 'Computer';
}

export function land(code: string | null): string {
  return code && /^[A-Z]{2}$/.test(code) ? code : '??';
}

/** Stadt aus dem Vercel-Kopf (URL-kodiert) als „LAND|Stadt“; unbekannt = „LAND|?“. */
export function stadt(landCode: string, kopf: string | null): string {
  let name = '';
  try {
    name = decodeURIComponent(kopf ?? '');
  } catch {
    name = '';
  }
  name = name.replace(/[\u0000-\u001f|:]/g, '').trim().slice(0, 60);
  return `${landCode}|${name || '?'}`;
}

/** Prüft die Meldung einer Werbefläche und liefert den Schlüssel „platz|ereignis|anzeige“; Unbekanntes zählt nicht. */
export function anzeigenFeld(platz: unknown, ereignis: unknown, id: unknown, bekannt: readonly string[]): string | undefined {
  if (platz !== 'start' && platz !== 'dossier') return undefined;
  if (ereignis !== 'gesehen' && ereignis !== 'klick') return undefined;
  if (typeof id !== 'string' || !(id === 'frei' || bekannt.includes(id))) return undefined;
  return `anzeige:${platz}|${ereignis}|${id}`;
}

/** Sammelname für interne Seiten (Kanal, Statistik) und unbekannte Adressen. */
export const ANDERE = 'andere';
/** Vorsatz der zweiten Zählung für diese Seiten, damit die Statistik sie überall abziehen kann. */
export const ANDERE_VORSATZ = '~';

/** Felder, die für einen Aufruf im Tages-Hash hochgezählt werden. */
export function felder(a: Aufruf): string[] {
  const liste = ['aufrufe', `seite:${a.seite}`, `sprache:${a.sprache}`, `geraet:${a.geraet}`];
  if (a.besuch) liste.push('besuche', `herkunft:${a.herkunft}`, `land:${a.land}`, `stadt:${a.stadt}`);
  if (a.seite === ANDERE) liste.push(...liste.map((f) => ANDERE_VORSATZ + f));
  return liste;
}
