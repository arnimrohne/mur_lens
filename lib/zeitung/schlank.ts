/**
 * Verschlankte Daten für Seiten, die sie an den Browser übergeben (Client-Komponenten).
 * Jede Sprachfassung hat ihre eigene Adresse; der Browser braucht deshalb nur die Texte dieser Sprache.
 * Dossier-Inhalte (Chronik, Akteure, Quellen …) braucht nur die Dossier-Seite selbst.
 */

import { AKTIV_STUNDEN, istImTopBereich } from './ausgabe';
import type { Dossier, Meldung, Sprache, Thema, ZeitungDaten } from './types';

const TAG_MS = 86_400_000;
/** So lange brauchen Kennzahlen (7 Tage) und Karte (14 Tage) die Meldungen eines Themas. */
const KENNZAHL_TAGE = 7;
const KARTE_TAGE = 14;

function nurSprache<T extends { i18n: Partial<Record<Exclude<Sprache, 'de'>, unknown>> }>(eintrag: T, sprache: Sprache): T {
  const i18n = sprache === 'de' || !eintrag.i18n[sprache] ? {} : { [sprache]: eintrag.i18n[sprache] };
  return { ...eintrag, i18n };
}

export function schlankesThema(thema: Thema, sprache: Sprache): Thema {
  return { ...thema, updates: thema.updates.map((u) => nurSprache(u, sprache)) };
}

/** Nur Zeit und Schlagzeile: reicht für die Archivliste, die auf die Themenseite verlinkt. */
function nurSchlagzeile(meldung: Meldung, sprache: Sprache): Meldung {
  const titel = sprache === 'de' ? undefined : meldung.i18n[sprache]?.titel;
  return {
    zeit: meldung.zeit,
    nurDatum: meldung.nurDatum,
    ...(meldung.zeitText ? { zeitText: meldung.zeitText } : {}),
    titel: meldung.titel,
    text: '',
    quellen: [],
    i18n: titel && sprache !== 'de' ? { [sprache]: { titel } } : {},
  };
}

/**
 * Archivthemen (älter als 72 Stunden oder archiviert, nicht oben) erscheinen auf der Startseite nur als Link.
 * Der Browser bekommt dafür nur die neueste Meldung ohne Quellen; deren Text nur, solange die Karte ihn braucht
 * (14 Tage), und eine ältere Meldung nur, wenn sie die Kennzahl der letzten 7 Tage trägt.
 */
export function startThema(thema: Thema, sprache: Sprache, stand: number): Thema {
  const alter = stand - Date.parse(thema.aktualisiert);
  const archiv = thema.status === 'archiv' || alter >= AKTIV_STUNDEN * 3_600_000;
  if (!archiv || istImTopBereich(thema, stand) || !Number.isFinite(alter)) return schlankesThema(thema, sprache);
  const [neueste, ...aeltere] = thema.updates;
  if (!neueste) return thema;
  if (alter >= KARTE_TAGE * TAG_MS) return { ...thema, updates: [nurSchlagzeile(neueste, sprache)] };
  const mitKennzahl = (u: Meldung) => Boolean((u.kennzahl ?? u.grafik?.kennzahl)?.text);
  const kennzahlMeldung = alter < KENNZAHL_TAGE * TAG_MS && !mitKennzahl(neueste) ? aeltere.find(mitKennzahl) : undefined;
  return {
    ...thema,
    updates: [neueste, ...(kennzahlMeldung ? [kennzahlMeldung] : [])].map((u) => ({ ...nurSprache(u, sprache), quellen: [] })),
  };
}

export function schlankeDaten(daten: ZeitungDaten, sprache: Sprache): ZeitungDaten {
  const stand = Date.parse(daten.stand);
  return {
    ...daten,
    themen: daten.themen.map((t) => (Number.isFinite(stand) ? startThema(t, sprache, stand) : schlankesThema(t, sprache))),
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
