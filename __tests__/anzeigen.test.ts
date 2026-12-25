import { describe, expect, it } from 'vitest';

import { anzeigenErgebnisse, platzAufrufe } from '@/lib/statistik/auswertung';
import type { TagesZahlen } from '@/lib/statistik/speicher';
import { anzeigenFeld, seiteUndSprache } from '@/lib/statistik/zaehlen';
import { ANZEIGEN, anzeigeFuer, MAX_TEXT, MAX_TITEL } from '@/lib/zeitung/anzeigen';
import type { Anzeige } from '@/lib/zeitung/anzeigen';

const d = (s: string) => ({ de: s, fr: s, en: s });
const probe: Anzeige = { id: 'probe', plaetze: ['start'], von: '2027-01-01', bis: '2027-01-31', kunde: 'Probe', url: 'https://example.com', titel: d('T'), text: d('X') };

const tag = (anzeige: Record<string, number>, seite: Record<string, number> = {}): TagesZahlen => ({
  tag: '2027-01-01', aufrufe: 0, besuche: 0, merkmale: { seite, herkunft: {}, land: {}, stadt: {}, geraet: {}, sprache: {}, anzeige },
});

describe('anzeigen', () => {
  it('zeigt eine Anzeige nur im gebuchten Zeitraum und auf dem gebuchten Platz', () => {
    expect(anzeigeFuer('start', '2027-01-01', [probe])).toBe(probe);
    expect(anzeigeFuer('start', '2027-01-31', [probe])).toBe(probe);
    expect(anzeigeFuer('start', '2027-02-01', [probe])).toBeUndefined();
    expect(anzeigeFuer('dossier', '2027-01-10', [probe])).toBeUndefined();
  });

  it('gebuchte Anzeigen sind gültig', () => {
    for (const a of ANZEIGEN) {
      expect(a.id).toMatch(/^[a-z0-9-]{1,40}$/);
      expect(a.id).not.toBe('frei');
      expect(a.url).toMatch(/^https:\/\//);
      expect(a.von <= a.bis).toBe(true);
      for (const s of ['de', 'fr', 'en'] as const) {
        expect(a.titel[s].length).toBeLessThanOrEqual(MAX_TITEL);
        expect(a.text[s].length).toBeLessThanOrEqual(MAX_TEXT);
      }
    }
  });

  it('zählt nur bekannte Plätze, Ereignisse und Anzeigen', () => {
    expect(anzeigenFeld('start', 'gesehen', 'frei', [])).toBe('anzeige:start|gesehen|frei');
    expect(anzeigenFeld('dossier', 'klick', 'probe', ['probe'])).toBe('anzeige:dossier|klick|probe');
    expect(anzeigenFeld('start', 'klick', 'fremd', ['probe'])).toBeUndefined();
    expect(anzeigenFeld('oben', 'klick', 'frei', [])).toBeUndefined();
    expect(anzeigenFeld('start', 'x', 'frei', [])).toBeUndefined();
    expect(seiteUndSprache('/fr/werbung')).toEqual({ seite: '/werbung', sprache: 'fr' });
  });

  it('fasst Ergebnisse und Aufrufe der Plätze zusammen', () => {
    const tage = [tag({ 'start|gesehen|probe': 10, 'start|klick|probe': 1 }, { '/': 20, '/dossier/chagos': 3, '/dossiers': 9 }), tag({ 'start|gesehen|probe': 5 }, { '/dossier/feiertage': 2 })];
    expect(anzeigenErgebnisse(tage)).toEqual([{ platz: 'start', id: 'probe', gesehen: 15, klicks: 1 }]);
    expect(platzAufrufe(tage)).toEqual({ start: 20, dossier: 5 });
  });
});
