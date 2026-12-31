/**
 * „Mehr zum Thema“: verwandte Themen für die Themenseite (interne Verlinkung, auch für Suchmaschinen).
 * Rangfolge: gleiches Dossier, gleicher Ort, gleiche Rubrik; bei Gleichstand das neueste zuerst.
 */

import { dossierFuerThema } from './dossiers';
import { meldungText } from './sprache';
import type { Dossier, RubrikId, Sprache, Thema, ZeitungDaten } from './types';

export interface VerwandtesThema {
  id: string;
  rubrik: RubrikId;
  titel: string;
  aktualisiert: string;
  ort?: string;
}

const TAG_MS = 86_400_000;
/** Orte, die das ganze Land meinen, zählen nicht als gemeinsamer Ort. */
const LANDESWEIT = new Set(['Mauritius', 'Maurice']);

export function verwandteThemen(daten: ZeitungDaten, thema: Thema, dossiers: Dossier[], sprache: Sprache, max = 4): VerwandtesThema[] {
  const dossier = dossierFuerThema(thema, dossiers)?.id;
  const ort = thema.ort && !LANDESWEIT.has(thema.ort) ? thema.ort : undefined;
  const bezug = Date.parse(thema.aktualisiert) || Date.now();
  return daten.themen
    .filter((t) => t.id !== thema.id)
    .map((t) => {
      let punkte = 0;
      if (dossier && dossierFuerThema(t, dossiers)?.id === dossier) punkte += 4;
      if (ort && t.ort === ort) punkte += 2;
      if (t.rubrik === thema.rubrik) punkte += 1;
      // Nur die Rubrik gemeinsam: nur, wenn es zeitlich nah ist (30 Tage).
      if (punkte === 1 && Math.abs(Date.parse(t.aktualisiert) - bezug) > 30 * TAG_MS) punkte = 0;
      return { t, punkte };
    })
    .filter(({ punkte }) => punkte > 0)
    .sort((a, b) => b.punkte - a.punkte || Date.parse(b.t.aktualisiert) - Date.parse(a.t.aktualisiert))
    .slice(0, max)
    .map(({ t }) => verweis(t, sprache));
}

function verweis(t: Thema, sprache: Sprache): VerwandtesThema {
  return { id: t.id, rubrik: t.rubrik, titel: meldungText(t.updates[0], 'titel', sprache), aktualisiert: t.aktualisiert, ort: t.ort };
}

/** „Neueste Themen“: die zuletzt aktualisierten Themen, ohne die schon gezeigten. */
export function neuesteThemen(daten: ZeitungDaten, ohne: readonly string[], sprache: Sprache, max = 6): VerwandtesThema[] {
  return daten.themen
    .filter((t) => !ohne.includes(t.id))
    .sort((a, b) => Date.parse(b.aktualisiert) - Date.parse(a.aktualisiert))
    .slice(0, max)
    .map((t) => verweis(t, sprache));
}
