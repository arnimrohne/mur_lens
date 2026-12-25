import { describe, expect, it } from 'vitest';

import { kennzahlSymbol } from '@/lib/zeitung/kennzahl-symbol';
import type { Kennzahl } from '@/lib/zeitung/kennzahlen';

function k(wert: string, text: string, rubrik: Kennzahl['rubrik'] = 'umwelt', art: Kennzahl['art'] = 'dossier') {
  return kennzahlSymbol({ wert: { de: wert, fr: wert, en: wert }, text: { de: text, fr: text, en: text }, rubrik, art });
}

describe('Symbol der Kennzahl-Kachel', () => {
  it('wählt nach Inhalt', () => {
    expect(k('42,9 %', 'Füllstand am 3. Dezember')).toBe('wasser');
    expect(k('92,2 Mio. m³', 'Speichervermögen der sieben wichtigsten Reservoirs')).toBe('wasser');
    expect(k('5,5 %', 'Inflation 2027 laut Prognose', 'wirtschaft', 'aktuell')).toBe('geld');
    expect(k('23 %', 'der Strände waren 2015 bereits von Erosion betroffen')).toBe('kueste');
    expect(k('675 MW', 'Vom CEB für den Sommer 2027 angepeilte Gesamtleistung', 'wirtschaft')).toBe('strom');
    expect(k('26 %', 'Wahlbeteiligung bei den Kommunalwahlen', 'politik')).toBe('wahl');
    expect(k('13 zu 1', 'Stimmenverhältnis im Internationalen Gerichtshof', 'politik')).toBe('recht');
    expect(k('47,9 %', 'der Bevölkerung sind Hindus', 'soziales')).toBe('menschen');
  });

  it('nimmt sonst die Rubrik, beim Feiertag immer den Kalender', () => {
    expect(k('18 Tage', 'bis Weihnachten', 'feiertag', 'feiertag')).toBe('kalender');
    expect(k('3', 'neue Medaillen', 'sport')).toBe('sport');
    expect(k('12', 'Projekte', 'wirtschaft')).toBe('kurve');
  });
});
