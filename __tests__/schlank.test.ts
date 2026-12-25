import { describe, expect, it } from 'vitest';

import { startThema } from '@/lib/zeitung/schlank';
import type { Meldung, Thema } from '@/lib/zeitung/types';

const stand = Date.parse('2026-12-24T08:00:00Z');
const tageVorher = (t: number) => new Date(stand - t * 86_400_000).toISOString();
const meldung = (zeit: string): Meldung => ({
  zeit, nurDatum: false, titel: 'Titel', text: 'Langer Text', quellen: [{ name: 'Q', url: 'https://q.mu' }],
  i18n: { fr: { titel: 'Titre', text: 'Texte' }, en: { titel: 'Title', text: 'Text' } },
});
const thema = (alterTage: number, extra: Partial<Thema> = {}): Thema => ({
  id: 'x', rubrik: 'politik', titel: 'x', status: 'aktiv', erstellt: tageVorher(alterTage + 1), aktualisiert: tageVorher(alterTage),
  top: false, warTop: false, updates: [meldung(tageVorher(alterTage)), meldung(tageVorher(alterTage + 1))], ...extra,
});

describe('Startseite: Archivthemen verschlanken', () => {
  it('aktuelle Themen behalten alle Meldungen', () => {
    expect(startThema(thema(1), 'fr', stand).updates).toHaveLength(2);
  });

  it('archivierte Themen werden auch vor 72 Stunden verschlankt', () => {
    expect(startThema(thema(1, { status: 'archiv' }), 'fr', stand).updates).toHaveLength(1);
  });

  it('alte Archivthemen behalten nur die Schlagzeile der neuesten Meldung', () => {
    const t = startThema(thema(30), 'fr', stand);
    expect(t.updates).toHaveLength(1);
    expect(t.updates[0]).toMatchObject({ titel: 'Titel', text: '', quellen: [], i18n: { fr: { titel: 'Titre' } } });
  });

  it('bis 14 Tage bleibt der Text der neuesten Meldung (Karte), ohne Quellen', () => {
    const t = startThema(thema(10), 'de', stand);
    expect(t.updates).toHaveLength(1);
    expect(t.updates[0].text).toBe('Langer Text');
    expect(t.updates[0].quellen).toEqual([]);
    expect(t.updates[0].i18n).toEqual({});
  });

  it('bis 7 Tage bleibt eine ältere Meldung mit Kennzahl', () => {
    const t = thema(4);
    t.updates[1].kennzahl = { wert: { de: '5 %', fr: '5 %', en: '5%' }, text: { de: 'x', fr: 'x', en: 'x' } };
    expect(startThema(t, 'de', stand).updates).toHaveLength(2);
    expect(startThema(thema(4), 'de', stand).updates).toHaveLength(1);
  });

  it('Top-Themen bleiben vollständig, auch wenn sie alt sind', () => {
    expect(startThema(thema(30, { top: true }), 'de', stand).updates).toHaveLength(2);
  });
});
