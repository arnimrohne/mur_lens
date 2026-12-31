/**
 * Prüft die Rohdaten aus `daten.json` und wandelt sie in Domain-Objekte um.
 *
 * Die Datei wird automatisch erzeugt. Ungültige Einträge werden deshalb
 * verworfen statt die ganze Seite zu blockieren.
 */

import { RUBRIK_IDS } from './types';
import type {
  ArchivVerweis,
  Dossier,
  DossierAkteur,
  DossierBild,
  DossierEreignis,
  DossierFeiertag,
  DossierKarte,
  DossierKartenOrt,
  DossierTermin,
  DossierVideo,
  DossierZahl,
  Einleitung,
  Grafik,
  GrafikWert,
  Mehrsprachig,
  Meldung,
  MeldungUebersetzung,
  Quelle,
  RubrikId,
  Sendung,
  Thema,
  Ticker,
  TickerEintrag,
  Video,
  VideoUebersetzung,
  ZeitungDaten,
} from './types';

type Roh = Record<string, unknown>;

function istObjekt(wert: unknown): wert is Roh {
  return typeof wert === 'object' && wert !== null && !Array.isArray(wert);
}

function text(wert: unknown): string | undefined {
  return typeof wert === 'string' && wert.trim() !== '' ? wert : undefined;
}

function istGueltigeZeit(wert: unknown): wert is string {
  return typeof wert === 'string' && !Number.isNaN(Date.parse(wert));
}

/** Nur https-Links werden übernommen. */
export function sichereUrl(wert: unknown): string | undefined {
  return typeof wert === 'string' && wert.startsWith('https://') ? wert : undefined;
}

function parseQuellen(wert: unknown): Quelle[] {
  if (!Array.isArray(wert)) return [];
  return wert.flatMap((eintrag): Quelle[] => {
    if (!istObjekt(eintrag)) return [];
    const url = sichereUrl(eintrag.url);
    return url ? [{ name: text(eintrag.name) ?? 'Quelle', url }] : [];
  });
}

function parseMeldungI18n(wert: unknown): Meldung['i18n'] {
  if (!istObjekt(wert)) return {};
  const ergebnis: Meldung['i18n'] = {};
  for (const sprache of ['fr', 'en'] as const) {
    const roh = wert[sprache];
    if (!istObjekt(roh)) continue;
    const uebersetzung: MeldungUebersetzung = {
      titel: text(roh.titel),
      text: text(roh.text),
      zeitText: text(roh.zeitText),
    };
    ergebnis[sprache] = uebersetzung;
  }
  return ergebnis;
}

/** Text oder {de, fr, en}; fehlende Sprachen übernehmen den deutschen bzw. ersten vorhandenen Wert. */
function mehrsprachig(wert: unknown): Mehrsprachig | undefined {
  if (typeof wert === 'string') return text(wert) ? { de: wert, fr: wert, en: wert } : undefined;
  if (!istObjekt(wert)) return undefined;
  const basis = text(wert.de) ?? text(wert.fr) ?? text(wert.en);
  if (!basis) return undefined;
  return { de: text(wert.de) ?? basis, fr: text(wert.fr) ?? basis, en: text(wert.en) ?? basis };
}

/** Balkendiagramm: 2–5 Werte ≥ 0, jeder mit Beschriftung; sonst wird die Grafik verworfen. */
export function parseGrafik(wert: unknown): Grafik | undefined {
  if (!istObjekt(wert) || (wert.art !== undefined && wert.art !== 'balken')) return undefined;
  if (!Array.isArray(wert.werte) || wert.werte.length < 2 || wert.werte.length > 5) return undefined;
  const werte: GrafikWert[] = [];
  for (const roh of wert.werte) {
    if (!istObjekt(roh) || typeof roh.wert !== 'number' || !Number.isFinite(roh.wert) || roh.wert < 0) return undefined;
    const label = mehrsprachig(roh.label);
    if (!label) return undefined;
    werte.push({ wert: roh.wert, label, hervor: roh.hervor === true });
  }
  const kz = istObjekt(wert.kennzahl) ? mehrsprachig(wert.kennzahl.wert) : undefined;
  const max = typeof wert.max === 'number' && Number.isFinite(wert.max) && wert.max > 0 ? wert.max : undefined;
  return {
    art: 'balken',
    einheit: mehrsprachig(wert.einheit) ?? { de: '', fr: '', en: '' },
    max,
    titel: mehrsprachig(wert.titel),
    kennzahl: kz && istObjekt(wert.kennzahl) ? { wert: kz, text: mehrsprachig(wert.kennzahl.text) } : undefined,
    werte,
    quelle: text(wert.quelle),
  };
}

/** Einzelne Kennzahl: braucht Wert und Beschriftung, sonst wird sie verworfen. */
function parseKennzahl(roh: unknown): Meldung['kennzahl'] {
  if (!istObjekt(roh)) return undefined;
  const wert = mehrsprachig(roh.wert);
  const beschriftung = mehrsprachig(roh.text);
  return wert && beschriftung ? { wert, text: beschriftung } : undefined;
}

function parseMeldung(wert: unknown): Meldung | undefined {
  if (!istObjekt(wert) || !istGueltigeZeit(wert.zeit)) return undefined;
  const titel = text(wert.titel);
  if (!titel) return undefined;
  return {
    zeit: wert.zeit,
    nurDatum: wert.nurDatum === true,
    zeitText: text(wert.zeitText),
    titel,
    text: text(wert.text) ?? '',
    quellen: parseQuellen(wert.quellen),
    i18n: parseMeldungI18n(wert.i18n),
    grafik: parseGrafik(wert.grafik),
    kennzahl: parseKennzahl(wert.kennzahl),
  };
}

function istRubrik(wert: unknown): wert is RubrikId {
  return typeof wert === 'string' && (RUBRIK_IDS as readonly string[]).includes(wert);
}

export function parseThema(wert: unknown): Thema | undefined {
  if (!istObjekt(wert) || !istRubrik(wert.rubrik)) return undefined;
  const id = text(wert.id);
  const updates = Array.isArray(wert.updates)
    ? wert.updates.flatMap((u) => parseMeldung(u) ?? [])
    : [];
  if (!id || updates.length === 0) return undefined;
  updates.sort((a, b) => Date.parse(b.zeit) - Date.parse(a.zeit));
  const neueste = updates[0];
  return {
    id,
    rubrik: wert.rubrik,
    titel: text(wert.titel) ?? neueste.titel,
    status: wert.status === 'archiv' ? 'archiv' : 'aktiv',
    erstellt: istGueltigeZeit(wert.erstellt) ? wert.erstellt : updates[updates.length - 1].zeit,
    aktualisiert: istGueltigeZeit(wert.aktualisiert) ? wert.aktualisiert : neueste.zeit,
    top: wert.top === true,
    warTop: wert.warTop === true || wert.top === true,
    topSeit: istGueltigeZeit(wert.topSeit) ? wert.topSeit : undefined,
    ort: text(wert.ort),
    dossier: text(wert.dossier),
    koordinaten: parseKoordinaten(wert.koordinaten),
    updates,
  };
}

function parseKoordinaten(wert: unknown): Thema['koordinaten'] {
  if (!istObjekt(wert)) return undefined;
  const { insel, lat, lon } = wert;
  if (insel !== 'mauritius' && insel !== 'rodrigues' && insel !== 'reunion') return undefined;
  if (typeof lat !== 'number' || typeof lon !== 'number' || !Number.isFinite(lat) || !Number.isFinite(lon)) return undefined;
  return { insel, lat, lon };
}

function parseVideoI18n(wert: unknown): Video['i18n'] {
  if (!istObjekt(wert)) return {};
  const ergebnis: Video['i18n'] = {};
  for (const sprache of ['fr', 'en'] as const) {
    const roh = wert[sprache];
    if (!istObjekt(roh)) continue;
    const uebersetzung: VideoUebersetzung = {
      titel: text(roh.titel),
      beschreibung: text(roh.beschreibung),
      datumText: text(roh.datumText),
    };
    ergebnis[sprache] = uebersetzung;
  }
  return ergebnis;
}

function parseVideo(wert: unknown): Video | undefined {
  if (!istObjekt(wert)) return undefined;
  const id = text(wert.id);
  const url = sichereUrl(wert.url);
  const titel = text(wert.titel);
  if (!id || !url || !titel) return undefined;
  return {
    id,
    titel,
    beschreibung: text(wert.beschreibung) ?? '',
    url,
    quelle: text(wert.quelle) ?? 'Video',
    reihenfolge: typeof wert.reihenfolge === 'number' ? wert.reihenfolge : 99,
    datum: istGueltigeZeit(wert.datum) ? wert.datum : undefined,
    datumText: text(wert.datumText),
    i18n: parseVideoI18n(wert.i18n),
  };
}

function parseEinleitung(wert: unknown): Einleitung | undefined {
  if (!istObjekt(wert) || !istGueltigeZeit(wert.zeit)) return undefined;
  const de = text(wert.de);
  if (!de) return undefined;
  return { zeit: wert.zeit, texte: { de, fr: text(wert.fr) ?? de, en: text(wert.en) ?? de } };
}

const TICKER_MAX = 48;

/** Live-Ticker: nur wenn "aktiv": true und mindestens ein gültiger Eintrag; neueste zuerst. */
export function parseTicker(wert: unknown): Ticker | undefined {
  if (!istObjekt(wert) || wert.aktiv !== true) return undefined;
  const anlass = mehrsprachig(wert.anlass);
  if (!anlass || !Array.isArray(wert.eintraege)) return undefined;
  const eintraege = wert.eintraege
    .flatMap((roh): TickerEintrag[] => {
      if (!istObjekt(roh) || !istGueltigeZeit(roh.zeit)) return [];
      const textWert = mehrsprachig(roh.text);
      if (!textWert) return [];
      const quelle = istObjekt(roh.quelle) ? parseQuellen([roh.quelle])[0] : undefined;
      return [{ zeit: roh.zeit, text: textWert, ...(quelle ? { quelle } : {}) }];
    })
    .sort((a, b) => Date.parse(b.zeit) - Date.parse(a.zeit))
    .slice(0, TICKER_MAX);
  if (eintraege.length === 0) return undefined;
  const warnstufe = mehrsprachig(wert.warnstufe);
  return {
    anlass,
    ...(warnstufe ? { warnstufe } : {}),
    seit: istGueltigeZeit(wert.seit) ? wert.seit : eintraege[eintraege.length - 1].zeit,
    eintraege,
  };
}

/** Wandelt beliebige JSON-Daten in gültige Zeitungsdaten um. */
export function parseZeitungDaten(roh: unknown): ZeitungDaten {
  if (!istObjekt(roh)) return { stand: '', themen: [], videos: [] };
  const themen = Array.isArray(roh.topics) ? roh.topics.flatMap((t) => parseThema(t) ?? []) : [];
  const videos = Array.isArray(roh.videos) ? roh.videos.flatMap((v) => parseVideo(v) ?? []) : [];
  videos.sort((a, b) => a.reihenfolge - b.reihenfolge);
  return {
    stand: istGueltigeZeit(roh.stand) ? roh.stand : '',
    einleitung: parseEinleitung(roh.einleitung),
    ticker: parseTicker(roh.ticker),
    themen,
    videos,
  };
}

/** Verzeichnis der Themen, die nicht mehr in daten.json stehen (archiv/index.json). */
export function parseArchivListe(roh: unknown): ArchivVerweis[] {
  if (!istObjekt(roh) || !Array.isArray(roh.themen)) return [];
  return roh.themen.flatMap((t): ArchivVerweis[] => {
    if (!istObjekt(t) || !istGueltigeZeit(t.aktualisiert)) return [];
    const id = text(t.id);
    return id && THEMA_ID.test(id) ? [{ id, aktualisiert: t.aktualisiert }] : [];
  });
}

/** Nur solche Kennungen werden als Dateiname im Archiv gesucht. */
export const THEMA_ID = /^[a-z0-9][a-z0-9-]{0,80}$/;

// ----------------------------------------------------------------- Dossiers

const DOSSIER_ID = /^[a-z0-9][a-z0-9-]{1,60}$/;

function liste<T>(wert: unknown, einzeln: (roh: unknown) => T | undefined): T[] {
  return Array.isArray(wert) ? wert.flatMap((roh) => {
    const e = einzeln(roh);
    return e === undefined ? [] : [e];
  }) : [];
}

const BILD_SRC = /^(\/bilder\/|https:\/\/raw\.githubusercontent\.com\/arnimrohne\/mur_lens\/zeitung-daten\/bilder\/)[a-z0-9][a-z0-9-]{0,80}\.(jpe?g|png|webp)$/;
const COMMONS_SEITE = /^https:\/\/commons\.wikimedia\.org\/wiki\/File:/;
/** Nur Lizenzen ohne Einschränkung von Bearbeitung oder kommerzieller Nutzung. */
const FREIE_LIZENZ = /^(CC0( 1\.0)?|Public domain|PD[- ].+|CC BY(-SA)? [1-4]\.0( [A-Za-z-]+)?)$/i;

export function istFreieLizenz(lizenz: string): boolean {
  return FREIE_LIZENZ.test(lizenz.trim()) && !/\b(NC|ND)\b/i.test(lizenz);
}

export function parseDossierBild(wert: unknown): DossierBild | undefined {
  if (!istObjekt(wert)) return undefined;
  const src = text(wert.src);
  const seite = text(wert.seite);
  const lizenz = text(wert.lizenz);
  const urheber = text(wert.urheber);
  const alt = mehrsprachig(wert.alt);
  const breite = typeof wert.breite === 'number' ? wert.breite : 0;
  const hoehe = typeof wert.hoehe === 'number' ? wert.hoehe : 0;
  if (!src || !BILD_SRC.test(src) || !seite || !COMMONS_SEITE.test(seite)) return undefined;
  if (!lizenz || !istFreieLizenz(lizenz) || !urheber || !alt || breite < 200 || hoehe < 100) return undefined;
  return { src, breite, hoehe, alt, urheber, seite, lizenz, lizenzUrl: sichereUrl(wert.lizenzUrl) };
}

/** Ausdehnung der mitgelieferten Küstenlinien (region-indischer-ozean.json). */
const KARTEN_GRENZEN: [number, number, number, number] = [28, -36, 92, 16];
const SEITEN = ['links', 'rechts', 'oben', 'unten'] as const;

function zahl(wert: unknown): number | undefined {
  return typeof wert === 'number' && Number.isFinite(wert) ? wert : undefined;
}

export function parseDossierKarte(wert: unknown): DossierKarte | undefined {
  if (!istObjekt(wert) || !Array.isArray(wert.ausschnitt) || wert.ausschnitt.length !== 4) return undefined;
  const [w, s, o, n] = wert.ausschnitt.map(zahl);
  if (w === undefined || s === undefined || o === undefined || n === undefined) return undefined;
  const [gw, gs, go, gn] = KARTEN_GRENZEN;
  if (w < gw || o > go || s < gs || n > gn || o - w < 2 || n - s < 2) return undefined;
  const orte = liste(wert.orte, (roh): DossierKartenOrt | undefined => {
    if (!istObjekt(roh)) return undefined;
    const name = mehrsprachig(roh.name);
    const lat = zahl(roh.lat);
    const lon = zahl(roh.lon);
    if (!name || lat === undefined || lon === undefined || lon < w || lon > o || lat < s || lat > n) return undefined;
    const seite = SEITEN.find((x) => x === roh.seite);
    return { name, lat, lon, hervor: roh.hervor === true || undefined, seite };
  }).slice(0, 12);
  if (orte.length === 0) return undefined;
  const linien = liste(wert.linien, (roh) => {
    if (!istObjekt(roh)) return undefined;
    const von = zahl(roh.von);
    const nach = zahl(roh.nach);
    const gueltig = (i: number | undefined): i is number => i !== undefined && Number.isInteger(i) && i >= 0 && i < orte.length;
    return gueltig(von) && gueltig(nach) && von !== nach ? { von, nach } : undefined;
  }).slice(0, 4);
  return { titel: mehrsprachig(wert.titel), ausschnitt: [w, s, o, n], orte, linien };
}

const YOUTUBE_ID = /^[A-Za-z0-9_-]{11}$/;
const EIGENES_BILD = /^\/bilder\/[a-z0-9-]+\.(?:jpg|png|webp)$/;

/** Lernvideo: nur gültige YouTube-IDs und eigene Vorschaubilder unter /bilder/; ohne ID kein Video. */
export function parseDossierVideo(wert: unknown): DossierVideo | undefined {
  if (!istObjekt(wert) || !istObjekt(wert.youtube)) return undefined;
  const youtube: DossierVideo['youtube'] = {};
  const vorschau: DossierVideo['vorschau'] = {};
  for (const sprache of ['de', 'fr', 'en'] as const) {
    const id = wert.youtube[sprache];
    if (typeof id === 'string' && YOUTUBE_ID.test(id)) youtube[sprache] = id;
    const bild = istObjekt(wert.vorschau) ? wert.vorschau[sprache] : undefined;
    if (typeof bild === 'string' && EIGENES_BILD.test(bild)) vorschau[sprache] = bild;
  }
  return Object.keys(youtube).length > 0 ? { youtube, vorschau } : undefined;
}

const FEIERTAG_GRUPPEN = ['national', 'hinduistisch', 'christlich', 'muslimisch', 'chinesisch'] as const;
const DATUM = /^\d{4}-\d{2}-\d{2}$/;

export function parseFeiertage(wert: unknown): DossierFeiertag[] {
  const gesehen = new Set<string>();
  return liste(wert, (roh): DossierFeiertag | undefined => {
    if (!istObjekt(roh) || typeof roh.id !== 'string' || !DOSSIER_ID.test(roh.id) || gesehen.has(roh.id)) return undefined;
    const name = mehrsprachig(roh.name);
    const t = mehrsprachig(roh.text);
    const gruppe = FEIERTAG_GRUPPEN.find((g) => g === roh.gruppe);
    if (!name || !t || !gruppe) return undefined;
    gesehen.add(roh.id);
    return {
      id: roh.id, name, gruppe, kalender: mehrsprachig(roh.kalender), wer: mehrsprachig(roh.wer), text: t,
      hintergrund: mehrsprachig(roh.hintergrund), wo: mehrsprachig(roh.wo), traeger: mehrsprachig(roh.traeger),
      quelle: sichereUrl(roh.quelle), quellen: roh.quellen === undefined ? undefined : parseQuellen(roh.quellen),
      video: parseDossierVideo(roh.video),
    };
  });
}

/** Termine nur mit gültigem Datum und bekanntem Feiertag, nach Datum sortiert. */
export function parseTermine(wert: unknown, feiertage: DossierFeiertag[]): DossierTermin[] {
  const ids = new Set(feiertage.map((f) => f.id));
  return liste(wert, (roh): DossierTermin | undefined => {
    if (!istObjekt(roh) || typeof roh.datum !== 'string' || !DATUM.test(roh.datum)) return undefined;
    if (Number.isNaN(Date.parse(`${roh.datum}T12:00:00Z`)) || typeof roh.feiertag !== 'string' || !ids.has(roh.feiertag)) return undefined;
    return { datum: roh.datum, feiertag: roh.feiertag, hinweis: mehrsprachig(roh.hinweis), vorlaeufig: roh.vorlaeufig === true || undefined };
  }).sort((a, b) => a.datum.localeCompare(b.datum));
}

function parseDossier(wert: unknown): Dossier | undefined {
  if (!istObjekt(wert) || typeof wert.id !== 'string' || !DOSSIER_ID.test(wert.id) || !istRubrik(wert.rubrik)) return undefined;
  const titel = mehrsprachig(wert.titel);
  const kurz = mehrsprachig(wert.kurz);
  if (!titel || !kurz) return undefined;
  const chronik = liste(wert.chronik, (roh): DossierEreignis | undefined => {
    if (!istObjekt(roh)) return undefined;
    const t = mehrsprachig(roh.text);
    const datum = text(roh.datum);
    if (!t || !datum) return undefined;
    const i18n = istObjekt(roh.datumI18n) ? roh.datumI18n : {};
    return { datum: { de: datum, fr: text(i18n.fr) ?? datum, en: text(i18n.en) ?? datum }, text: t, quelle: sichereUrl(roh.quelle) };
  });
  const akteure = liste(wert.akteure, (roh): DossierAkteur | undefined => {
    if (!istObjekt(roh)) return undefined;
    const name = mehrsprachig(roh.name);
    const position = mehrsprachig(roh.position);
    return name && position ? { name, position, quelle: sichereUrl(roh.quelle) } : undefined;
  });
  const zahlen = liste(wert.zahlen, (roh): DossierZahl | undefined => {
    if (!istObjekt(roh)) return undefined;
    const w = mehrsprachig(roh.wert);
    const t = mehrsprachig(roh.text);
    return w && t ? { wert: w, text: t, quelle: sichereUrl(roh.quelle) } : undefined;
  });
  return {
    id: wert.id,
    rubrik: wert.rubrik,
    stand: istGueltigeZeit(wert.stand) ? wert.stand : new Date(0).toISOString(),
    titel,
    kurz,
    bild: parseDossierBild(wert.bild),
    karte: parseDossierKarte(wert.karte),
    video: parseDossierVideo(wert.video),
    kurzvideo: parseDossierVideo(wert.kurzvideo),
    ...feiertagsFelder(wert),
    warum: mehrsprachig(wert.warum),
    entwicklung: mehrsprachig(wert.entwicklung),
    chronik,
    akteure,
    zahlen,
    grafiken: liste(wert.grafiken, parseGrafik),
    offen: liste(wert.offen, mehrsprachig),
    themen: Array.isArray(wert.themen) ? wert.themen.filter((x): x is string => typeof x === 'string') : [],
    quellen: parseQuellen(wert.quellen),
  };
}

function feiertagsFelder(wert: Roh): Pick<Dossier, 'feiertage' | 'termine'> {
  const feiertage = parseFeiertage(wert.feiertage);
  if (feiertage.length === 0) return {};
  return { feiertage, termine: parseTermine(wert.termine, feiertage) };
}

export function parseDossiers(roh: unknown): Dossier[] {
  if (!istObjekt(roh)) return [];
  const gesehen = new Set<string>();
  return liste(roh.dossiers, parseDossier).filter((d) => !gesehen.has(d.id) && gesehen.add(d.id));
}

/** Aktuelle Sendung: gültiges Datum, YouTube-IDs und Vorschaubilder vom Daten-Branch; sonst keine. */
export function parseSendung(roh: unknown): Sendung | undefined {
  if (!istObjekt(roh) || typeof roh.datum !== 'string' || !DATUM.test(roh.datum) || !istObjekt(roh.youtube)) return undefined;
  const youtube: DossierVideo['youtube'] = {};
  const vorschau: DossierVideo['vorschau'] = {};
  const titel: Sendung['titel'] = {};
  for (const sprache of ['de', 'fr', 'en'] as const) {
    const id = roh.youtube[sprache];
    if (typeof id === 'string' && YOUTUBE_ID.test(id)) youtube[sprache] = id;
    const bild = istObjekt(roh.vorschau) ? roh.vorschau[sprache] : undefined;
    if (typeof bild === 'string' && BILD_SRC.test(bild)) vorschau[sprache] = bild;
    const t = istObjekt(roh.titel) ? text(roh.titel[sprache]) : undefined;
    if (t) titel[sprache] = t.slice(0, 120);
  }
  return Object.keys(youtube).length > 0 ? { datum: roh.datum, titel, video: { youtube, vorschau } } : undefined;
}
