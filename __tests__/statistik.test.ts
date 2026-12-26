import { describe, expect, it } from 'vitest';

import { abTag, alsCsv, bereich, istDatum, rangliste, tageZwischen, verlauf } from '@/lib/statistik/auswertung';
import type { TagesZahlen } from '@/lib/statistik/speicher';
import { felder, geraet, herkunft, istBot, mauritiusTag, seiteUndSprache, stadt } from '@/lib/statistik/zaehlen';

describe('zählen', () => {
  it('normalisiert Pfade und Sprache, Unbekanntes wird „andere“', () => {
    expect(seiteUndSprache('/')).toEqual({ seite: '/', sprache: 'de' });
    expect(seiteUndSprache('/fr/thema/wasserkrise?x=1')).toEqual({ seite: '/thema/wasserkrise', sprache: 'fr' });
    expect(seiteUndSprache('/en')).toEqual({ seite: '/', sprache: 'en' });
    expect(seiteUndSprache('/zeitung/dossier/chagos/')).toEqual({ seite: '/dossier/chagos', sprache: 'de' });
    expect(seiteUndSprache('/wp-admin.php').seite).toBe('andere');
  });

  it('erkennt Herkunft und interne Wechsel', () => {
    expect(herkunft('https://www.google.de/', 'gazet.morisyen.de')).toEqual({ herkunft: 'Google', intern: false });
    expect(herkunft('https://gazet.morisyen.de/thema/x', 'gazet.morisyen.de').intern).toBe(true);
    expect(herkunft('', 'gazet.morisyen.de').herkunft).toBe('direkt');
    expect(herkunft('https://lexpress.mu/artikel', 'gazet.morisyen.de').herkunft).toBe('lexpress.mu');
  });

  it('Geräte, Bots und Mauritius-Tag', () => {
    expect(geraet('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)')).toBe('Handy');
    expect(geraet('Mozilla/5.0 (Linux; Android 14; SM-X200) Safari')).toBe('Tablet');
    expect(geraet('Mozilla/5.0 (Windows NT 10.0; Win64; x64)')).toBe('Computer');
    expect(istBot('Googlebot/2.1')).toBe(true);
    expect(mauritiusTag(Date.parse('2026-12-20T21:00:00Z'))).toBe('2026-12-21');
  });

  it('Stadt aus dem Vercel-Kopf', () => {
    expect(stadt('MU', 'Port%20Louis')).toBe('MU|Port Louis');
    expect(stadt('DE', 'M%C3%BCnchen')).toBe('DE|München');
    expect(stadt('DE', null)).toBe('DE|?');
    expect(stadt('FR', '%E0%A4%A')).toBe('FR|?');
    expect(stadt('FR', 'a%7Cb%3Ac')).toBe('FR|abc');
  });

  it('Herkunft, Land und Stadt nur bei Besuchen', () => {
    const basis = { tag: '2026-12-20', seite: '/', herkunft: 'Google', land: 'DE', stadt: 'DE|Berlin', geraet: 'Handy', sprache: 'de' };
    expect(felder({ ...basis, besuch: false })).not.toContain('herkunft:Google');
    expect(felder({ ...basis, besuch: true })).toEqual(expect.arrayContaining(['besuche', 'herkunft:Google', 'land:DE', 'stadt:DE|Berlin']));
  });
});

describe('auswertung', () => {
  const tag = (t: string, aufrufe: number, seiten: Record<string, number>): TagesZahlen => ({
    tag: t, aufrufe, besuche: Math.floor(aufrufe / 2),
    merkmale: { seite: seiten, herkunft: {}, land: {}, stadt: {}, geraet: {}, sprache: {}, anzeige: {} },
  });
  const tage = [tag('2026-11-30', 4, { '/': 4 }), tag('2026-12-19', 10, { '/': 6, '/thema/a': 4 })];

  it('30 Tage mit Lücken, längere Zeiträume je Monat', () => {
    const p = verlauf(tage, bereich('30', '2026-12-20'));
    expect(p).toHaveLength(30);
    expect(p.at(-1)?.schluessel).toBe('2026-12-20');
    expect(p.find((x) => x.schluessel === '2026-12-19')?.aufrufe).toBe(10);
    expect(verlauf(tage, bereich('alle', '2026-12-20')).map((x) => x.schluessel)).toEqual(['2026-11', '2026-12']);
    expect(abTag('30', '2026-12-20')).toBe('2026-11-21');
  });

  it('Tag, Woche und eigener Bereich', () => {
    expect(bereich('tag', '2026-12-20')).toEqual({ von: '2026-12-20', bis: '2026-12-20' });
    expect(bereich('woche', '2026-12-20')).toEqual({ von: '2026-12-14', bis: '2026-12-20' });
    // eigener Bereich: Reihenfolge wird getauscht, ungültige Daten fallen auf 30 Tage zurück
    expect(bereich('eigen', '2026-12-20', '2026-12-19', '2026-12-01')).toEqual({ von: '2026-12-01', bis: '2026-12-19' });
    expect(bereich('eigen', '2026-12-20', '2026-02-31', '2026-12-01')).toEqual(bereich('30', '2026-12-20'));
    expect(istDatum('2026-02-31')).toBe(false);
    expect(tageZwischen('2026-12-01', '2026-12-19')).toBe(19);
  });

  it('Verlauf je Tag bei kurzen Bereichen, je Monat bei langen', () => {
    const kurz = verlauf(tage, bereich('eigen', '2026-12-20', '2026-12-18', '2026-12-20'));
    expect(kurz.map((x) => x.schluessel)).toEqual(['2026-12-18', '2026-12-19', '2026-12-20']);
    expect(kurz[1].aufrufe).toBe(10);
    const lang = verlauf(tage, bereich('eigen', '2026-12-20', '2026-10-01', '2026-12-20'));
    expect(lang.map((x) => x.schluessel)).toEqual(['2026-11', '2026-12']);
  });

  it('Rangliste und CSV', () => {
    expect(rangliste(tage, 'seite')).toEqual([['/', 10], ['/thema/a', 4]]);
    expect(alsCsv(tage)).toContain('2026-12-19;seite;/thema/a;4');
  });
});
