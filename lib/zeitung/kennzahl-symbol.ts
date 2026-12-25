/**
 * Symbol für eine Kennzahl-Kachel nach ihrem Inhalt (Stichwörter im deutschen Text und Wert),
 * sonst nach Rubrik. Reihenfolge = Vorrang: „Füllstand … Mio. m³“ ist Wasser, nicht Geld.
 */

import type { Kennzahl } from './kennzahlen';

export type KennzahlSymbol =
  | 'wasser' | 'strom' | 'kueste' | 'geld' | 'wahl' | 'recht' | 'menschen' | 'kalender'
  | 'politik' | 'kurve' | 'umwelt' | 'sport' | 'alltag';

const REGELN: [KennzahlSymbol, RegExp][] = [
  ['kalender', /feiertag/i],
  ['wasser', /wasser|reservoir|füllstand|stausee|niederschlag|regen|m³/i],
  ['kueste', /strand|strände|küste|erosion|meeresspiegel|lagune|riff/i],
  ['strom', /strom|energie|\bMW\b|kohle|solar|wind|biomasse|netz/],
  ['recht', /gericht|gesetz|abkommen|pacht|urteil|gutachten/i],
  ['wahl', /wahl|stimm|dorfr[aä]t|mandat/i],
  ['geld', /\bRs\b|rupie|pfund|euro|dollar|lohn|inflation|preis|kosten|honorar|haushalt|schulden|verlust|einnahme/i],
  ['menschen', /bevölkerung|einwohner|menschen|arbeiter|chagossen|besucher|touristen|schüler/i],
];

const NACH_RUBRIK: Record<Kennzahl['rubrik'], KennzahlSymbol> = {
  politik: 'politik',
  wirtschaft: 'kurve',
  soziales: 'menschen',
  umwelt: 'umwelt',
  justiz: 'recht',
  sport: 'sport',
  alltag: 'alltag',
  feiertag: 'kalender',
};

export function kennzahlSymbol(k: Pick<Kennzahl, 'wert' | 'text' | 'rubrik' | 'art'>): KennzahlSymbol {
  if (k.art === 'feiertag') return 'kalender';
  const text = `${k.text.de ?? ''} ${k.wert.de ?? ''}`;
  return REGELN.find(([, muster]) => muster.test(text))?.[0] ?? NACH_RUBRIK[k.rubrik];
}
