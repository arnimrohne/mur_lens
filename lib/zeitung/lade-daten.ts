/**
 * Lädt die aktuelle Ausgabe.
 *
 * Quelle ist `daten.json` auf dem Branch `zeitung-daten`, den der
 * automatische 4-Stunden-Lauf pflegt. Ist sie nicht erreichbar, wird der
 * im Repository mitgelieferte Stand verwendet.
 */

import mitgeliefert from '@/data/zeitung/daten.json';
import dossiersMitgeliefert from '@/data/zeitung/dossiers.json';

import { parseArchivListe, parseDossiers, parseSendung, parseThema, parseZeitungDaten, THEMA_ID } from './parse-daten';
import { findeThema } from './teilen';
import type { ArchivVerweis, Dossier, Sendung, Thema, ZeitungDaten } from './types';

export const DATEN_URL =
  'https://raw.githubusercontent.com/arnimrohne/mur_lens/zeitung-daten/daten.json';

/** Wie oft die Seite höchstens neu erzeugt wird (Sekunden). */
export const AKTUALISIERUNG_SEKUNDEN = 600;

export async function ladeZeitung(): Promise<ZeitungDaten> {
  const ersatz = parseZeitungDaten(mitgeliefert);
  // Für lokale Vorschauen: GAZET_DATEN_LOKAL=1 nutzt nur data/zeitung/daten.json.
  if (process.env.GAZET_DATEN_LOKAL === '1') return ersatz;
  try {
    const antwort = await fetch(DATEN_URL, { next: { revalidate: AKTUALISIERUNG_SEKUNDEN } });
    if (!antwort.ok) {
      console.warn(`Gazet Morisyen: Daten nicht erreichbar (HTTP ${antwort.status}), nutze mitgelieferten Stand.`);
      return ersatz;
    }
    const daten = parseZeitungDaten(await antwort.json());
    return daten.themen.length > 0 ? daten : ersatz;
  } catch (fehler) {
    console.warn('Gazet Morisyen: Laden fehlgeschlagen, nutze mitgelieferten Stand.', fehler);
    return ersatz;
  }
}

/**
 * Langzeit-Archiv: Themen, die nach 60 Tagen aus daten.json herausfallen, liegen einzeln unter
 * archiv/<id>.json. So bleiben ihre Adressen erreichbar, ohne daten.json (Cache-Grenze 2 MB) aufzublähen.
 */
export const ARCHIV_URL = 'https://raw.githubusercontent.com/arnimrohne/mur_lens/zeitung-daten/archiv';
const ARCHIV_SEKUNDEN = 3600;

async function ladeArchivThema(id: string): Promise<Thema | undefined> {
  if (process.env.GAZET_DATEN_LOKAL === '1' || !THEMA_ID.test(id) || id === 'index') return undefined;
  const antwort = await fetch(`${ARCHIV_URL}/${id}.json`, { next: { revalidate: ARCHIV_SEKUNDEN } });
  if (antwort.status === 404) return undefined;
  // Bei einer Störung lieber ein Fehler als ein „nicht gefunden“, das Suchmaschinen sich merken.
  if (!antwort.ok) throw new Error(`Gazet Morisyen: Archiv nicht erreichbar (HTTP ${antwort.status})`);
  const thema = parseThema(await antwort.json());
  return thema?.id === id ? { ...thema, status: 'archiv', top: false } : undefined;
}

/** Ein Thema aus der aktuellen Ausgabe oder, wenn es dort nicht mehr steht, aus dem Langzeit-Archiv. */
export async function ladeThema(daten: ZeitungDaten, id: string): Promise<Thema | undefined> {
  return findeThema(daten, id) ?? (await ladeArchivThema(id));
}

/** Verzeichnis des Langzeit-Archivs (für die Sitemap); fehlt es, bleibt die Liste leer. */
export async function ladeArchivListe(): Promise<ArchivVerweis[]> {
  if (process.env.GAZET_DATEN_LOKAL === '1') return [];
  try {
    const antwort = await fetch(`${ARCHIV_URL}/index.json`, { next: { revalidate: ARCHIV_SEKUNDEN } });
    return antwort.ok ? parseArchivListe(await antwort.json()) : [];
  } catch {
    return [];
  }
}

export const DOSSIERS_URL =
  'https://raw.githubusercontent.com/arnimrohne/mur_lens/zeitung-daten/dossiers.json';

/** Dossiers vom Daten-Branch; fehlt die Datei dort noch, gilt der mitgelieferte Stand. */
export async function ladeDossiers(): Promise<Dossier[]> {
  const ersatz = parseDossiers(dossiersMitgeliefert);
  if (process.env.GAZET_DATEN_LOKAL === '1') return ersatz;
  try {
    const antwort = await fetch(DOSSIERS_URL, { next: { revalidate: AKTUALISIERUNG_SEKUNDEN } });
    if (!antwort.ok) return ersatz;
    const dossiers = parseDossiers(await antwort.json());
    return dossiers.length > 0 ? dossiers : ersatz;
  } catch {
    return ersatz;
  }
}

export const SENDUNG_URL =
  'https://raw.githubusercontent.com/arnimrohne/mur_lens/zeitung-daten/sendung.json';

/** Aktuelle Nachrichtensendung; fehlt sie (noch), zeigt die Startseite keinen Player. */
export async function ladeSendung(): Promise<Sendung | undefined> {
  if (process.env.GAZET_DATEN_LOKAL === '1') return undefined;
  try {
    const antwort = await fetch(SENDUNG_URL, { next: { revalidate: AKTUALISIERUNG_SEKUNDEN } });
    return antwort.ok ? parseSendung(await antwort.json()) : undefined;
  } catch {
    return undefined;
  }
}
