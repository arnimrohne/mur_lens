import { afterEach, describe, expect, it, vi } from 'vitest';

import { ladeThema } from '@/lib/zeitung/lade-daten';
import { parseArchivListe } from '@/lib/zeitung/parse-daten';
import { sitemapXml } from '@/lib/zeitung/sitemap';
import type { Dossier, Thema, ZeitungDaten } from '@/lib/zeitung/types';

const ZEIT = '2026-11-01T12:00:00+04:00';
const roh = { id: 'altes-thema', rubrik: 'justiz', titel: 'Alt', aktualisiert: ZEIT, top: true, updates: [{ zeit: ZEIT, titel: 'Alt', text: 'Text', quellen: [] }] };
const aktuell = { id: 'neu', rubrik: 'politik', titel: 'Neu', status: 'aktiv', erstellt: ZEIT, aktualisiert: '2026-12-31T10:00:00+04:00', top: false, warTop: false, updates: [] } as unknown as Thema;
const daten: ZeitungDaten = { stand: '2026-12-31T17:22:00+04:00', themen: [aktuell], videos: [] };

const antworte = (status: number, inhalt?: unknown) => {
  const f = vi.fn(async (_url: string) => new Response(inhalt === undefined ? '' : JSON.stringify(inhalt), { status }));
  vi.stubGlobal('fetch', f);
  return f;
};

afterEach(() => vi.unstubAllGlobals());

describe('Langzeit-Archiv', () => {
  it('nimmt aktuelle Themen ohne Archivzugriff', async () => {
    const f = antworte(200, roh);
    expect((await ladeThema(daten, 'neu'))?.titel).toBe('Neu');
    expect(f).not.toHaveBeenCalled();
  });

  it('holt ältere Themen aus dem Archiv, nie als Top-Thema', async () => {
    const f = antworte(200, roh);
    expect(await ladeThema(daten, 'altes-thema')).toMatchObject({ id: 'altes-thema', status: 'archiv', top: false });
    expect(f.mock.calls[0][0]).toMatch(/\/archiv\/altes-thema\.json$/);
  });

  it('kennt unbekannte Themen nicht und sucht keine unzulässigen Dateinamen', async () => {
    const f = antworte(404);
    expect(await ladeThema(daten, 'gibt-es-nicht')).toBeUndefined();
    expect(f).toHaveBeenCalledTimes(1);
    for (const id of ['../daten', 'index', 'A/b', '']) expect(await ladeThema(daten, id)).toBeUndefined();
    expect(f).toHaveBeenCalledTimes(1);
  });

  it('meldet bei einer Störung einen Fehler statt „nicht gefunden“', async () => {
    antworte(503);
    await expect(ladeThema(daten, 'altes-thema')).rejects.toThrow('503');
  });

  it('verwirft ungültige Verzeichniseinträge', () => {
    expect(parseArchivListe({ themen: [{ id: 'a', aktualisiert: ZEIT }, { id: '../x', aktualisiert: ZEIT }, { id: 'b' }, 1] })).toEqual([{ id: 'a', aktualisiert: ZEIT }]);
    expect(parseArchivListe(null)).toEqual([]);
  });
});

describe('Sitemap', () => {
  const dossier = { id: 'wasser', stand: '2026-12-20T08:00:00+04:00' } as unknown as Dossier;
  const xml = sitemapXml(daten, [dossier], [{ id: 'altes-thema', aktualisiert: ZEIT }, { id: 'neu', aktualisiert: ZEIT }]);
  const zeile = (pfad: string) => xml.split('\n').filter((z) => z.includes(`<loc>https://gazet.morisyen.de${pfad}</loc>`));

  it('nennt ein Änderungsdatum nur, wenn es bekannt ist', () => {
    expect(zeile('/')[0]).toContain('<lastmod>2026-12-31T13:22:00.000Z</lastmod>');
    expect(zeile('/dossiers')[0]).toContain('<lastmod>2026-12-20T04:00:00.000Z</lastmod>');
    for (const p of ['/impressum', '/datenschutz', '/newsletter', '/fr/presse', '/zyklon']) {
      expect(zeile(p)).toHaveLength(1);
      expect(zeile(p)[0]).not.toContain('<lastmod>');
    }
  });

  it('enthält archivierte Themen in drei Sprachen, aktuelle nur einmal', () => {
    for (const p of ['/thema/altes-thema', '/fr/thema/altes-thema', '/en/thema/altes-thema', '/thema/neu']) expect(zeile(p)).toHaveLength(1);
  });
});
