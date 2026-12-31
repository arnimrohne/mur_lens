import { describe, expect, it } from 'vitest';

import type { Dossier, Thema, ZeitungDaten } from '@/lib/zeitung/types';
import { neuesteThemen, verwandteThemen } from '@/lib/zeitung/verwandt';

const JETZT = Date.parse('2026-12-06T12:00:00+04:00');
const TAG = 86_400_000;

function thema(id: string, tageAlt: number, teil: Partial<Thema> = {}): Thema {
  const zeit = new Date(JETZT - tageAlt * TAG).toISOString();
  return {
    id, rubrik: 'umwelt', titel: id, status: 'aktiv', erstellt: zeit, aktualisiert: zeit, top: false, warTop: false,
    updates: [{ zeit, nurDatum: false, titel: `Titel ${id}`, text: '', quellen: [], i18n: { fr: { titel: `Titre ${id}`, text: '' } } }],
    ...teil,
  };
}

const daten = (themen: Thema[]): ZeitungDaten => ({ stand: new Date(JETZT).toISOString(), themen, videos: [] });
const dossier = { id: 'wasser', themen: [] as string[] } as unknown as Dossier;

describe('Mehr zum Thema', () => {
  it('ordnet nach Dossier, Ort, Rubrik und lässt das Thema selbst weg', () => {
    const haupt = thema('haupt', 0, { dossier: 'wasser', ort: 'Curepipe' });
    const liste = verwandteThemen(
      daten([
        haupt,
        thema('rubrik', 1),
        thema('ort', 2, { ort: 'Curepipe', rubrik: 'justiz' }),
        thema('dossier', 5, { dossier: 'wasser', rubrik: 'politik' }),
        thema('alt-rubrik', 60),
        thema('fremd', 1, { rubrik: 'sport' }),
      ]),
      haupt,
      [dossier],
      'fr',
    );
    expect(liste.map((t) => t.id)).toEqual(['dossier', 'ort', 'rubrik']);
    expect(liste[0].titel).toBe('Titre dossier');
  });

  it('zählt „Mauritius“ nicht als gemeinsamen Ort', () => {
    const haupt = thema('haupt', 0, { ort: 'Mauritius', rubrik: 'politik' });
    expect(verwandteThemen(daten([haupt, thema('x', 1, { ort: 'Mauritius', rubrik: 'sport' })]), haupt, [], 'de')).toEqual([]);
  });
});

describe('Neueste Themen', () => {
  it('zeigt die zuletzt aktualisierten ohne die schon gezeigten', () => {
    const d = daten([thema('alt', 9), thema('haupt', 0), thema('neu', 1), thema('schon', 2), thema('mitte', 3)]);
    expect(neuesteThemen(d, ['haupt', 'schon'], 'de', 2).map((t) => t.id)).toEqual(['neu', 'mitte']);
  });
});
