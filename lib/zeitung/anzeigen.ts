import type { Mehrsprachig } from './types';

/** Werbeplätze der Gazet: je Platz läuft höchstens eine Anzeige zur selben Zeit. */
export type Werbeplatz = 'start' | 'dossier';
export const WERBEPLAETZE: Werbeplatz[] = ['start', 'dossier'];

export const WERBUNG_PFAD = '/werbung';

/** Pauschalpreise je Kalendermonat. Die Rupien-Preise sind eigene, gerundete Preise (keine Umrechnung zum Tageskurs). */
export const PREISE: Record<Werbeplatz | 'beide', { eur: number; mur: number }> = {
  start: { eur: 49, mur: 2500 },
  dossier: { eur: 29, mur: 1500 },
  beide: { eur: 69, mur: 3500 },
};

/** Längen, die in die Fläche passen. */
export const MAX_TITEL = 50;
export const MAX_TEXT = 140;

export interface Anzeige {
  /** Kurzer Name für die Statistik: Kleinbuchstaben, Ziffern, Bindestriche. */
  id: string;
  plaetze: Werbeplatz[];
  /** Erster und letzter Tag (JJJJ-MM-TT), beide einschließlich. */
  von: string;
  bis: string;
  kunde: string;
  url: string;
  titel: Mehrsprachig;
  text: Mehrsprachig;
  /** Bild oder Logo im Verhältnis 3:2, liegt unter /public/icons/anzeigen/ (kein Abruf von fremden Servern). */
  bild?: { src: string; alt: Mehrsprachig };
}

/** Gebuchte Anzeigen. Leer = auf den Plätzen steht der Hinweis „Hier könnte Ihre Anzeige stehen“. */
export const ANZEIGEN: Anzeige[] = [];

export function anzeigeFuer(platz: Werbeplatz, tag: string, liste: Anzeige[] = ANZEIGEN): Anzeige | undefined {
  return liste.find((a) => a.plaetze.includes(platz) && a.von <= tag && tag <= a.bis);
}
