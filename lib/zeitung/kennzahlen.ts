/**
 * „Mauritius in Zahlen“: vier Kennzahl-Kacheln für die Startseite, nur aus vorhandenen, belegten Daten.
 *  1. aktuelle Kennzahlen aus Meldungen (update.grafik.kennzahl, höchstens 14 Tage alt)
 *  2. der nächste gesetzliche Feiertag (Feiertags-Dossier)
 *  3. aufgefüllt mit Zahlen aus den Dossiers (täglich wechselnd)
 */

import { dossierPfad } from './dossiers';
import { FEIERTAGE_DOSSIER, feiertagAnker, tagInMauritius, terminZeitpunkt } from './feiertage';
import { themaPfad } from './teilen';
import type { Dossier, Mehrsprachig, RubrikId, ZeitungDaten } from './types';

export interface Kennzahl {
  wert: Mehrsprachig;
  text: Mehrsprachig;
  /** Pfad ohne Sprach-Präfix */
  pfad: string;
  rubrik: RubrikId | 'feiertag';
  art: 'aktuell' | 'feiertag' | 'dossier';
}

const TAG_MS = 86_400_000;
const MAX = 4;

function feiertagKachel(dossiers: Dossier[], jetzt: number): Kennzahl | undefined {
  const dossier = dossiers.find((d) => d.id === FEIERTAGE_DOSSIER);
  const heute = tagInMauritius(jetzt);
  const termin = dossier?.termine?.filter((t) => t.datum >= heute).sort((a, b) => a.datum.localeCompare(b.datum))[0];
  const feiertag = termin && dossier?.feiertage?.find((f) => f.id === termin.feiertag);
  if (!dossier || !termin || !feiertag) return undefined;
  const tage = Math.round((terminZeitpunkt(termin.datum) - terminZeitpunkt(heute)) / TAG_MS);
  const wert: Mehrsprachig =
    tage === 0
      ? { de: 'Heute', fr: "Aujourd'hui", en: 'Today' }
      : tage === 1
        ? { de: 'Morgen', fr: 'Demain', en: 'Tomorrow' }
        : { de: `${tage} Tage`, fr: `${tage} jours`, en: `${tage} days` };
  return {
    wert,
    text: { de: `bis ${feiertag.name.de}`, fr: `avant ${feiertag.name.fr}`, en: `until ${feiertag.name.en}` },
    pfad: `${dossierPfad(FEIERTAGE_DOSSIER)}#${feiertagAnker(feiertag.id)}`,
    rubrik: 'feiertag',
    art: 'feiertag',
  };
}

export function kennzahlen(daten: ZeitungDaten, dossiers: Dossier[], jetzt: number): Kennzahl[] {
  const liste: Kennzahl[] = [];
  // 1) aktuelle Kennzahlen aus Meldungen
  for (const thema of [...daten.themen].sort((a, b) => Date.parse(b.aktualisiert) - Date.parse(a.aktualisiert))) {
    if (jetzt - Date.parse(thema.aktualisiert) > 14 * TAG_MS) break;
    const mit = thema.updates.find((u) => u.grafik?.kennzahl?.text);
    const k = mit?.grafik?.kennzahl;
    if (k?.text) liste.push({ wert: k.wert, text: k.text, pfad: themaPfad(thema.id), rubrik: thema.rubrik, art: 'aktuell' });
    if (liste.length >= 2) break;
  }
  // 2) nächster Feiertag
  const feiertag = feiertagKachel(dossiers, jetzt);
  if (feiertag) liste.push(feiertag);
  // 3) Zahlen aus den Dossiers, täglich wechselnd
  const vorrat = dossiers
    .filter((d) => d.id !== FEIERTAGE_DOSSIER)
    .flatMap((d) => d.zahlen.slice(0, 3).map((z) => ({ z, d })))
    .filter(({ z }) => z.wert.de && z.text.de && z.wert.de.length <= 16);
  const tag = Math.floor(jetzt / TAG_MS);
  for (let i = 0; i < vorrat.length && liste.length < MAX; i++) {
    const { z, d } = vorrat[(tag + i * 7) % vorrat.length];
    if (liste.some((k) => k.pfad === dossierPfad(d.id))) continue;
    liste.push({ wert: z.wert, text: z.text, pfad: dossierPfad(d.id), rubrik: d.rubrik, art: 'dossier' });
  }
  return liste.slice(0, MAX);
}
