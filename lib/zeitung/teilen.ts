/**
 * Adressen einzelner Themen zum Teilen.
 */

import { SEITEN_HOST } from './seite';
import { mitSprache, sprachUrl } from './sprach-pfade';
import type { Sprache, Thema, ZeitungDaten } from './types';

/** Pfad eines Themas auf gazet.morisyen.de. */
export function themaPfad(id: string): string {
  return `/thema/${encodeURIComponent(id)}`;
}

/** Kanonische, öffentliche Adresse eines Themas. */
export function themaUrl(id: string, sprache: Sprache = 'de'): string {
  return sprachUrl(themaPfad(id), sprache);
}

/**
 * Adresse zum Teilen aus Sicht des aktuellen Browsers: auf gazet.morisyen.de
 * die kurze Adresse, auf anderen Hosts (z. B. Vercel-Vorschau) /zeitung/thema/….
 */
export function themaUrlFuerHost(id: string, host: string, herkunft: string, sprache: Sprache = 'de'): string {
  return host === SEITEN_HOST ? themaUrl(id, sprache) : `${herkunft}/zeitung${mitSprache(themaPfad(id), sprache)}`;
}

export function findeThema(daten: ZeitungDaten, id: string): Thema | undefined {
  return daten.themen.find((thema) => thema.id === id);
}
