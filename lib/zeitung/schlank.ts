/**
 * Verschlankte Daten für Seiten, die sie an den Browser übergeben (Client-Komponenten).
 * Jede Sprachfassung hat ihre eigene Adresse; der Browser braucht deshalb nur die Texte dieser Sprache.
 * Dossier-Inhalte (Chronik, Akteure, Quellen …) braucht nur die Dossier-Seite selbst.
 */

import type { Dossier, Sprache, Thema, ZeitungDaten } from './types';

function nurSprache<T extends { i18n: Partial<Record<Exclude<Sprache, 'de'>, unknown>> }>(eintrag: T, sprache: Sprache): T {
  const i18n = sprache === 'de' || !eintrag.i18n[sprache] ? {} : { [sprache]: eintrag.i18n[sprache] };
  return { ...eintrag, i18n };
}

export function schlankesThema(thema: Thema, sprache: Sprache): Thema {
  return { ...thema, updates: thema.updates.map((u) => nurSprache(u, sprache)) };
}

export function schlankeDaten(daten: ZeitungDaten, sprache: Sprache): ZeitungDaten {
  return {
    ...daten,
    themen: daten.themen.map((t) => schlankesThema(t, sprache)),
    videos: daten.videos.map((v) => nurSprache(v, sprache)),
  };
}

/** Nur, was Startseite, Themenseiten und Übersicht anzeigen (Titel, Kurztext, Bild, Video, Kennzahlen, Termine). */
export function schlankeDossiers(dossiers: Dossier[]): Dossier[] {
  return dossiers.map((d) => ({
    ...d,
    karte: undefined,
    warum: undefined,
    entwicklung: undefined,
    chronik: [],
    akteure: [],
    grafiken: [],
    offen: [],
    quellen: [],
  }));
}
