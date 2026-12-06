import { describe, expect, it } from 'vitest';

import { auseinander, kartenMeldungen } from '@/lib/zeitung/karten-meldungen';
import type { Thema, ZeitungDaten } from '@/lib/zeitung/types';

const JETZT = Date.parse('2026-12-06T12:00:00+04:00');
const TAG = 86_400_000;

function thema(id: string, tageAlt: number, teil: Partial<Thema> = {}, text = 'Ohne Ortsangabe'): Thema {
  const zeit = new Date(JETZT - tageAlt * TAG).toISOString();
  return {
    id, rubrik: 'politik', titel: id, status: 'aktiv', erstellt: zeit, aktualisiert: zeit, top: false, warTop: false,
    updates: [{ zeit, nurDatum: false, titel: `Titel ${id}`, text, quellen: [], i18n: {} }],
    ...teil,
  };
}

function daten(themen: Thema[]): ZeitungDaten {
  return { stand: new Date(JETZT).toISOString(), themen, videos: [] };
}

describe('Meldungskarte', () => {
  it('gruppiert nach Ort, findet Orte im Text und zählt den Rest als landesweit', () => {
    const k = kartenMeldungen(
      daten([
        thema('a', 1, { ort: 'Port-Louis' }),
        thema('b', 2, {}, 'Überschwemmung in Port-Louis nach Starkregen'),
        thema('c', 3),
        thema('d', 4, { ort: 'Mauritius' }),
        thema('e', 5, { ort: 'Rodrigues' }),
        thema('alt', 20, { ort: 'Port-Louis' }),
      ]),
      JETZT,
    );
    const portLouis = k.punkte.find((p) => p.name === 'Port-Louis');
    expect(portLouis?.themen.map((t) => t.id)).toEqual(['a', 'b']);
    expect(portLouis?.nadel).toBeDefined();
    expect(k.punkte.find((p) => p.insel === 'rodrigues')?.themen.map((t) => t.id)).toEqual(['e']);
    expect(k.landesweit).toBe(2);
    expect(k.tage).toBe(14);
  });

  it('erkennt Ortsnamen nur als ganzes Wort', () => {
    const k = kartenMeldungen(daten([thema('x', 1, {}, 'Die Port-Louisianer feiern')]), JETZT);
    expect(k.punkte).toEqual([]);
    expect(k.landesweit).toBe(1);
  });
});

describe('Nadeln auseinanderschieben', () => {
  it('hält Mindestabstand und lässt freie Nadeln stehen', () => {
    const p = auseinander([{ x: 40, y: 40 }, { x: 41, y: 40 }, { x: 40, y: 40 }, { x: 80, y: 80 }], 8);
    for (let i = 0; i < 3; i += 1) for (let j = i + 1; j < 3; j += 1) {
      expect(Math.hypot(p[i].x - p[j].x, p[i].y - p[j].y)).toBeGreaterThanOrEqual(7.9);
    }
    expect(p[3]).toEqual({ x: 80, y: 80 });
  });
});
