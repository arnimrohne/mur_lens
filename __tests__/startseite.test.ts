import { describe, expect, it } from 'vitest';

import { weitereThemen } from '@/lib/zeitung/ausgabe';
import type { Ausgabe } from '@/lib/zeitung/ausgabe';
import { beschriftung } from '@/lib/zeitung/karten-meldungen';
import type { Thema } from '@/lib/zeitung/types';

const thema = (id: string, stunde: number) => ({ id, aktualisiert: `2026-12-23T${String(stunde).padStart(2, '0')}:00:00Z` }) as Thema;

describe('weitereThemen', () => {
  const ausgabe: Ausgabe = {
    topThemen: [],
    archiv: [],
    rubriken: [
      { rubrik: 'politik', heute: [thema('p1', 8), thema('p2', 12)], vortage: [] },
      { rubrik: 'umwelt', heute: [], vortage: [thema('u1', 10), thema('u2', 1)] },
    ],
  };
  it('nimmt zuerst je Rubrik ein Thema, neueste zuerst, und füllt dann auf', () => {
    expect(weitereThemen(ausgabe, 3).map((t) => t.id)).toEqual(['u1', 'p1', 'p2']);
  });
  it('liefert nichts, wenn genug Top-Themen da sind', () => {
    expect(weitereThemen(ausgabe, 0)).toEqual([]);
    expect(weitereThemen(ausgabe, -2)).toEqual([]);
  });
});

describe('beschriftung', () => {
  it('setzt Namen im Westen links, im Osten rechts', () => {
    expect(beschriftung([{ x: 20, y: 50 }, { x: 70, y: 90 }], ['La Ferme', 'Mahébourg'])).toEqual(['links', 'rechts']);
  });
  it('weicht einem Nachbarpunkt aus und lässt den Namen sonst weg', () => {
    expect(beschriftung([{ x: 40, y: 50 }, { x: 28, y: 50 }], ['Moka', 'Albion'])).toEqual(['rechts', 'links']);
    expect(beschriftung([{ x: 50, y: 50 }, { x: 38, y: 51 }, { x: 62, y: 51 }], ['Moka', 'Albion', 'Flacq'])[0]).toBeUndefined();
  });
});
