/**
 * Zyklon-Seite: Meldungen zu Zyklonen und tropischen Stürmen aus den Themen heraussuchen.
 */

import type { Sprache, Thema, Ticker, ZeitungDaten } from './types';

export const ZYKLON_PFAD = '/zyklon';

/** Text des Verweises vom Live-Ticker auf die Zyklon-Seite. */
export const ZYKLON_VERWEIS: Record<Sprache, string> = {
  de: 'Warnstufen, Hintergrund und offizielle Quellen',
  fr: 'Classes d’avis, contexte et sources officielles',
  en: 'Warning classes, background and official sources',
};
/** So weit zurück werden Meldungen gezeigt (eine Saison reicht von etwa November bis Mai). */
const ZYKLON_TAGE = 180;
const ZYKLON_MAX = 15;

const MUSTER =
  /zyklon|cyclon|hurrikan|tropische[rn]? (sturm|tief|störung)|tempête tropicale|dépression tropicale|perturbation tropicale|tropical (storm|depression|disturbance)|avis de cyclone|cyclone warning|zyklonwarnung/i;

function texteEinesThemas(thema: Thema): string {
  const m = thema.updates[0];
  if (!m) return thema.titel;
  const i18n = Object.values(m.i18n ?? {}).flatMap((u) => [u?.titel ?? '', u?.text ?? '']);
  return [thema.titel, m.titel, m.text, ...i18n].join(' ');
}

/** Ob ein Ticker eine Zyklonlage betrifft (dann verweist er auf die Zyklon-Seite). */
export function istZyklonTicker(ticker: Ticker | undefined): boolean {
  if (!ticker) return false;
  return MUSTER.test([...Object.values(ticker.anlass), ...Object.values(ticker.warnstufe ?? {})].join(' '));
}

/** Themen zu Zyklonen und Stürmen der letzten Monate, neueste zuerst (auch archivierte). */
export function zyklonThemen(daten: ZeitungDaten, jetzt = Date.now()): Thema[] {
  const grenze = jetzt - ZYKLON_TAGE * 86_400_000;
  return daten.themen
    .filter((t) => t.updates.length > 0 && Date.parse(t.aktualisiert) >= grenze && MUSTER.test(texteEinesThemas(t)))
    .sort((a, b) => Date.parse(b.aktualisiert) - Date.parse(a.aktualisiert))
    .slice(0, ZYKLON_MAX);
}
