import { describe, expect, it } from 'vitest';

import type { Thema, Ticker, ZeitungDaten } from '@/lib/zeitung/types';
import { istZyklonTicker, zyklonThemen } from '@/lib/zeitung/zyklon';

const jetzt = Date.parse('2026-12-24T08:00:00Z');
const thema = (id: string, titel: string, zeit: string, text = ''): Thema => ({
  id, rubrik: 'umwelt', titel, status: 'archiv', erstellt: zeit, aktualisiert: zeit, top: false, warTop: false,
  updates: [{ zeit, nurDatum: false, titel, text, quellen: [], i18n: {} }],
});
const daten: ZeitungDaten = {
  stand: '2026-12-24T07:35:00Z',
  themen: [
    thema('bertrand', 'Zyklon Bertrand abgeschwächt', '2026-12-15T06:00:00Z'),
    thema('regen', 'Starkregen im Süden', '2026-12-20T06:00:00Z', 'Eine tropische Störung bringt Regen.'),
    thema('wahl', 'Dorfratswahlen', '2026-12-22T06:00:00Z'),
    thema('belal', 'Cyclone Belal', '2026-01-15T06:00:00Z'),
    thema('alt', 'Zyklon vor zwei Jahren', '2025-01-10T06:00:00Z'),
  ],
  videos: [],
};

describe('Zyklon-Seite', () => {
  it('findet Zyklon- und Sturmthemen der Saison, neueste zuerst', () => {
    expect(zyklonThemen(daten, jetzt).map((t) => t.id)).toEqual(['regen', 'bertrand']);
  });

  it('erkennt Zyklonlagen im Ticker', () => {
    const ticker = (anlass: string): Ticker => ({ anlass: { de: anlass, fr: anlass, en: anlass }, eintraege: [] }) as unknown as Ticker;
    expect(istZyklonTicker(ticker('Zyklon Belal'))).toBe(true);
    expect(istZyklonTicker(ticker('Stromausfall'))).toBe(false);
    expect(istZyklonTicker(undefined)).toBe(false);
  });
});
