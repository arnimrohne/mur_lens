import type { Dossier, DossierFeiertag, DossierTermin } from './types';

/** ID des Dossiers mit den gesetzlichen Feiertagen. */
export const FEIERTAGE_DOSSIER = 'feiertage';

/** Kalendertag in Mauritius (JJJJ-MM-TT); Feiertage gelten nach Ortszeit Mauritius. */
export function tagInMauritius(zeitpunkt: number): string {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'Indian/Mauritius', year: 'numeric', month: '2-digit', day: '2-digit' }).format(
    new Date(zeitpunkt),
  );
}

/** Mittag des Tages in Mauritius als Zeitpunkt, für die Anzeige eines reinen Datums. */
export function terminZeitpunkt(datum: string): number {
  return Date.parse(`${datum}T12:00:00+04:00`);
}

export interface FeiertagTreffer {
  termin: DossierTermin;
  feiertag: DossierFeiertag;
}

/** Feiertag an diesem Kalendertag (Mauritius), falls einer im Feiertags-Dossier steht. */
export function feiertagAm(dossiers: Dossier[], datum: string): FeiertagTreffer | undefined {
  const dossier = dossiers.find((d) => d.id === FEIERTAGE_DOSSIER);
  const termin = dossier?.termine?.find((t) => t.datum === datum);
  const feiertag = termin && dossier?.feiertage?.find((f) => f.id === termin.feiertag);
  return termin && feiertag ? { termin, feiertag } : undefined;
}

/** Anker eines Feiertags auf der Dossier-Seite. */
export function feiertagAnker(id: string): string {
  return `feiertag-${id}`;
}

const TAG_MS = 86_400_000;

export interface FeiertagHinweisDaten extends FeiertagTreffer {
  wann: 'heute' | 'morgen';
}

/** Feiertag heute oder, falls heute keiner ist, morgen (jeweils Kalendertag in Mauritius). */
export function feiertagHeuteOderMorgen(dossiers: Dossier[], jetzt: number): FeiertagHinweisDaten | undefined {
  const heute = feiertagAm(dossiers, tagInMauritius(jetzt));
  if (heute) return { ...heute, wann: 'heute' };
  const morgen = feiertagAm(dossiers, tagInMauritius(jetzt + TAG_MS));
  return morgen ? { ...morgen, wann: 'morgen' } : undefined;
}
