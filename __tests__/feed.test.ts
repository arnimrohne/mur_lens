import { describe, expect, it } from 'vitest';

import { rssFeed } from '@/lib/zeitung/feed';
import type { Thema, ZeitungDaten } from '@/lib/zeitung/types';

const jetzt = Date.parse('2026-12-24T08:00:00Z');
const meldung = (zeit: string, titel: string) => ({
  zeit, nurDatum: false, titel, text: `Text zu ${titel} & mehr <b>`, quellen: [{ name: 'Défi Media', url: 'https://defimedia.info/a?x=1&y=2' }],
  i18n: { fr: { titel: `FR ${titel}` } },
});
const thema = (id: string, updates: ReturnType<typeof meldung>[]): Thema => ({
  id, rubrik: 'politik', titel: id, status: 'aktiv', erstellt: updates.at(-1)!.zeit, aktualisiert: updates[0].zeit,
  top: false, warTop: false, updates,
});
const daten: ZeitungDaten = {
  stand: '2026-12-24T07:35:00Z',
  themen: [
    thema('a', [meldung('2026-12-24T06:00:00Z', 'Neu A'), meldung('2026-12-22T06:00:00Z', 'Alt A')]),
    thema('b', [meldung('2026-12-23T06:00:00Z', 'B')]),
    thema('uralt', [meldung('2026-11-01T06:00:00Z', 'Uralt')]),
  ],
  videos: [],
};

describe('RSS-Feed', () => {
  it('jede Meldung ein Eintrag, neueste zuerst, ohne Altes', () => {
    const feed = rssFeed(daten, 'de', jetzt);
    const titel = [...feed.matchAll(/<item>\s*<title>([^<]*)<\/title>/g)].map((m) => m[1]);
    expect(titel).toEqual(['Neu A', 'B', 'Alt A']);
    expect(feed).toContain('<link>https://gazet.morisyen.de/thema/a?via=rss</link>');
    expect(feed).toContain('<atom:link href="https://gazet.morisyen.de/feed.xml" rel="self"');
    expect(feed).toContain('<pubDate>Thu, 24 Dec 2026 06:00:00 GMT</pubDate>');
  });

  it('maskiert Text und Quellen, Übersetzung je Sprache', () => {
    const fr = rssFeed(daten, 'fr', jetzt);
    expect(fr).toContain('<title>FR Neu A</title>');
    expect(fr).toContain('<link>https://gazet.morisyen.de/fr/thema/a?via=rss</link>');
    expect(fr).toContain('&lt;p&gt;Text zu Neu A &amp;amp; mehr &amp;lt;b&amp;gt;&lt;/p&gt;');
    expect(fr).toContain('<language>fr</language>');
    expect(fr).not.toMatch(/<b>/);
  });
});
