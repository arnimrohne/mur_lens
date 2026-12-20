import { describe, expect, it } from 'vitest';

import { herkunftAusVia } from '@/lib/statistik/zaehlen';
import { ersterSatz, kanalBeitrag, kanalThemen } from '@/lib/zeitung/kanal';
import type { Thema, ZeitungDaten } from '@/lib/zeitung/types';

const jetzt = Date.parse('2026-12-20T08:00:00Z');
const thema = (id: string, aktualisiert: string, extra: Partial<Thema> = {}): Thema => ({
  id, rubrik: 'politik', titel: `Thema ${id}`, status: 'aktiv', erstellt: aktualisiert, aktualisiert,
  top: false, warTop: false,
  updates: [{ zeit: aktualisiert, nurDatum: false, titel: `Titel ${id}`, text: `Satz eins zu ${id}. Satz zwei.`, quellen: [], i18n: { fr: { titel: `Titre ${id}` } } }],
  ...extra,
});
const daten: ZeitungDaten = {
  stand: '2026-12-20T07:35:00Z',
  themen: [
    thema('alt', '2026-11-01T00:00:00Z'),
    thema('neu', '2026-12-20T06:00:00Z'),
    thema('top', '2026-12-19T06:00:00Z', { top: true }),
    thema('frisch', '2026-12-20T07:00:00Z'),
    thema('archiv', '2026-12-20T07:30:00Z', { status: 'archiv' }),
  ],
  videos: [],
};

describe('WhatsApp-Kanal', () => {
  it('Top-Thema zuerst, dann die neuesten aktiven, ohne Archiv', () => {
    expect(kanalThemen(daten, jetzt).map((t) => t.id)).toEqual(['top', 'frisch', 'neu']);
  });

  it('erster Satz, Datum mit Punkt beendet keinen Satz', () => {
    expect(ersterSatz('Am 26. November begann es. Danach mehr.')).toBe('Am 26. November begann es.');
    expect(ersterSatz('a '.repeat(200)).length).toBeLessThanOrEqual(242);
  });

  it('Beitrag mit fettem Kopf, Links mit via und Übersetzung', () => {
    const { text } = kanalBeitrag(daten, 'de', jetzt);
    expect(text.startsWith('*Gazet Morisyen* · Sonntag, 20. Dezember 2026')).toBe(true);
    expect(text).toContain('*Titel top*\nSatz eins zu top.\nhttps://gazet.morisyen.de/thema/top?via=whatsapp');
    expect(text.endsWith('https://gazet.morisyen.de/?via=whatsapp')).toBe(true);
    expect(kanalBeitrag(daten, 'fr', jetzt).text).toContain('*Titre top*\nSatz eins zu top.\nhttps://gazet.morisyen.de/fr/thema/top?via=whatsapp');
  });

  it('via-Kennzeichen nur für bekannte Werte', () => {
    expect(herkunftAusVia('whatsapp')).toBe('WhatsApp');
    expect(herkunftAusVia('irgendwas')).toBeUndefined();
    expect(herkunftAusVia(5)).toBeUndefined();
  });
});

describe('Telegram-Format', () => {
  it('HTML-fett, maskiert, via=telegram', () => {
    const mitZeichen: ZeitungDaten = { ...daten, themen: [thema('x', '2026-12-20T07:00:00Z', { top: true, updates: [{ zeit: '2026-12-20T07:00:00Z', nurDatum: false, titel: 'A & B <neu>', text: 'Preis < 5 Rs.', quellen: [], i18n: {} }] })] };
    const { text } = kanalBeitrag(mitZeichen, 'de', jetzt, 'telegram');
    expect(text.startsWith('<b>Gazet Morisyen</b> · ')).toBe(true);
    expect(text).toContain('<b>A &amp; B &lt;neu&gt;</b>\nPreis &lt; 5 Rs.\nhttps://gazet.morisyen.de/thema/x?via=telegram');
    expect(herkunftAusVia('telegram')).toBe('Telegram');
  });
});
