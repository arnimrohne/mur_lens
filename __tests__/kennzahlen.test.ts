import { describe, expect, it } from 'vitest';

import { kennzahlen } from '@/lib/zeitung/kennzahlen';
import type { Dossier, ZeitungDaten } from '@/lib/zeitung/types';

const M = (de: string) => ({ de, fr: de, en: de });
const JETZT = Date.parse('2026-12-06T12:00:00+04:00');

function dossier(id: string, werte: string[], extra: Partial<Dossier> = {}): Dossier {
  return { id, rubrik: 'umwelt', stand: '2026-12-01T10:00:00+04:00', titel: M(id), kurz: M(id), zahlen: werte.map((w) => ({ wert: M(w), text: M(`Text ${w}`) })), themen: [], ...extra } as unknown as Dossier;
}

describe('Mauritius in Zahlen', () => {
  it('nimmt aktuelle Kennzahlen, den nächsten Feiertag und füllt mit Dossier-Zahlen auf vier auf', () => {
    const daten = {
      themen: [{ id: 'wasser', rubrik: 'umwelt', aktualisiert: '2026-12-05T10:00:00+04:00', updates: [{ zeit: '2026-12-05T10:00:00+04:00', grafik: { kennzahl: { wert: M('42,9 %'), text: M('Füllstand') } } }] }],
    } as unknown as ZeitungDaten;
    const feiertage = dossier('feiertage', [], {
      feiertage: [{ id: 'weihnachten', name: { de: 'Weihnachten', fr: 'Noël', en: 'Christmas' } }],
      termine: [{ datum: '2026-12-25', feiertag: 'weihnachten' }],
    } as Partial<Dossier>);
    const z = kennzahlen(daten, [feiertage, dossier('kueste', ['23 %']), dossier('strom', ['520 MW'])], JETZT);
    expect(z).toHaveLength(4);
    expect(z[0]).toMatchObject({ art: 'aktuell', pfad: '/thema/wasser' });
    expect(z[1]).toMatchObject({ art: 'feiertag', wert: { de: '19 Tage' }, text: { fr: 'avant Noël' } });
    expect(z.slice(2).every((k) => k.art === 'dossier')).toBe(true);
  });

  it('ignoriert alte Kennzahlen (älter als 14 Tage)', () => {
    const daten = {
      themen: [{ id: 'alt', rubrik: 'umwelt', aktualisiert: '2026-11-01T10:00:00+04:00', updates: [{ zeit: '2026-11-01T10:00:00+04:00', grafik: { kennzahl: { wert: M('1 %'), text: M('alt') } } }] }],
    } as unknown as ZeitungDaten;
    expect(kennzahlen(daten, [], JETZT).some((k) => k.art === 'aktuell')).toBe(false);
  });
});
