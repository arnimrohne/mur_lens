import { describe, expect, it } from 'vitest';

import { kennzahlen } from '@/lib/zeitung/kennzahlen';
import { parseZeitungDaten } from '@/lib/zeitung/parse-daten';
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

  it('ignoriert alte Kennzahlen (älter als 7 Tage), auch wenn das Thema neuer ist', () => {
    const daten = {
      themen: [{ id: 'alt', rubrik: 'umwelt', aktualisiert: '2026-12-05T10:00:00+04:00', updates: [{ zeit: '2026-12-05T10:00:00+04:00' }, { zeit: '2026-11-01T10:00:00+04:00', grafik: { kennzahl: { wert: M('1 %'), text: M('alt') } } }] }],
    } as unknown as ZeitungDaten;
    expect(kennzahlen(daten, [], JETZT).some((k) => k.art === 'aktuell')).toBe(false);
  });

  it('nimmt Zahlen auch ohne Diagramm, neueste zuerst, je Thema eine und höchstens drei', () => {
    const thema = (id: string, tag: number, extra: object = {}) => ({ id, rubrik: 'umwelt', updates: [{ zeit: `2026-12-0${tag}T10:00:00+04:00`, kennzahl: { wert: M(id), text: M('Text') }, ...extra }] });
    const daten = { themen: [thema('a', 2), thema('b', 5, { grafik: { kennzahl: { wert: M('alt'), text: M('alt') } } }), thema('c', 3), thema('d', 4)] } as unknown as ZeitungDaten;
    expect(kennzahlen(daten, [], JETZT).map((z) => z.wert.de)).toEqual(['b', 'd', 'c']);
  });

  it('verwirft Kennzahlen ohne Beschriftung', () => {
    const roh = (kennzahl: unknown) => ({ topics: [{ id: 't', rubrik: 'umwelt', titel: 'T', updates: [{ zeit: '2026-12-05T10:00:00+04:00', titel: 'T', text: 'x', kennzahl }] }] });
    expect(parseZeitungDaten(roh({ wert: M('30 %') })).themen[0].updates[0].kennzahl).toBeUndefined();
    expect(parseZeitungDaten(roh({ wert: '30 %', text: { de: 'Füllstand' } })).themen[0].updates[0].kennzahl).toEqual({ wert: M('30 %'), text: M('Füllstand') });
  });

  it('nennt den Feiertag heute und morgen ohne „bis“', () => {
    const feiertage = dossier('feiertage', [], {
      feiertage: [{ id: 'weihnachten', name: { de: 'Weihnachten', fr: 'Noël', en: 'Christmas' } }],
      termine: [{ datum: '2026-12-25', feiertag: 'weihnachten' }],
    } as Partial<Dossier>);
    const am = (tag: string) => kennzahlen({ themen: [] } as unknown as ZeitungDaten, [feiertage], Date.parse(`2026-12-${tag}T12:00:00+04:00`))[0];
    expect(am('24')).toMatchObject({ wert: { de: 'Morgen' }, text: { de: 'Weihnachten', fr: 'Noël', en: 'Christmas' } });
    expect(am('25')).toMatchObject({ wert: { de: 'Heute' }, text: { de: 'Weihnachten' } });
    expect(am('23')).toMatchObject({ wert: { de: '2 Tage' }, text: { de: 'bis Weihnachten' } });
  });
});
