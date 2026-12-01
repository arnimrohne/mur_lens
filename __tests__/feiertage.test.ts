import { describe, expect, it } from 'vitest';

import dossierDatei from '../data/zeitung/dossiers.json';
import { baueMail } from '../lib/newsletter/mail';
import { feiertagAm, FEIERTAGE_DOSSIER, feiertagHeuteOderMorgen, tagInMauritius } from '../lib/zeitung/feiertage';
import { parseDossiers } from '../lib/zeitung/parse-daten';
import type { Thema } from '../lib/zeitung/types';

const t = (s: string) => ({ de: s, fr: s, en: s });
const basis = { id: FEIERTAGE_DOSSIER, rubrik: 'alltag', stand: '2026-11-29T00:00:00Z', titel: t('Feiertage'), kurz: t('Kurz') };
const divali = { id: 'divali', gruppe: 'hinduistisch', name: t('Divali'), text: t('Lichterfest') };

describe('Feiertags-Dossier', () => {
  it('liest Feiertage und sortiert die Termine', () => {
    const [d] = parseDossiers({
      dossiers: [{ ...basis, feiertage: [divali], termine: [{ datum: '2027-10-29', feiertag: 'divali' }, { datum: '2026-11-08', feiertag: 'divali', vorlaeufig: true }] }],
    });
    expect(d.feiertage?.map((f) => f.id)).toEqual(['divali']);
    expect(d.termine?.map((x) => x.datum)).toEqual(['2026-11-08', '2027-10-29']);
    expect(d.termine?.[0].vorlaeufig).toBe(true);
  });

  it('verwirft unbekannte Feiertage, falsche Daten und Gruppen', () => {
    const [d] = parseDossiers({
      dossiers: [{
        ...basis,
        feiertage: [divali, { ...divali, id: 'x', gruppe: 'unbekannt' }, { ...divali }],
        termine: [{ datum: '2027-13-40', feiertag: 'divali' }, { datum: '29.10.2027', feiertag: 'divali' }, { datum: '2027-10-29', feiertag: 'gibtsnicht' }],
      }],
    });
    expect(d.feiertage).toHaveLength(1);
    expect(d.termine).toEqual([]);
  });

  it('Dossier ohne Feiertage hat keine Felder dafür', () => {
    const [d] = parseDossiers({ dossiers: [{ ...basis, id: 'anderes' }] });
    expect(d.feiertage).toBeUndefined();
    expect(d.termine).toBeUndefined();
  });

  it('findet den Feiertag nach dem Kalendertag in Mauritius', () => {
    const dossiers = parseDossiers({ dossiers: [{ ...basis, feiertage: [divali], termine: [{ datum: '2027-10-29', feiertag: 'divali' }] }] });
    // 28.10. 21:00 UTC ist in Mauritius schon der 29.10. (UTC+4)
    expect(tagInMauritius(Date.parse('2027-10-28T21:00:00Z'))).toBe('2027-10-29');
    expect(feiertagAm(dossiers, '2027-10-29')?.feiertag.id).toBe('divali');
    expect(feiertagAm(dossiers, '2027-10-30')).toBeUndefined();
  });

  it('mitgeliefertes Feiertags-Dossier ist vollständig', () => {
    const d = parseDossiers(dossierDatei).find((x) => x.id === FEIERTAGE_DOSSIER);
    expect(d?.feiertage?.length).toBeGreaterThanOrEqual(15);
    expect(d?.termine?.length).toBeGreaterThanOrEqual(16);
    for (const f of d?.feiertage ?? []) {
      expect(f.quelle).toMatch(/^https:\/\//);
      expect(f.hintergrund?.de.length).toBeGreaterThan(200);
      expect(f.wo?.de.length).toBeGreaterThan(10);
      for (const q of f.quellen ?? []) expect(q.url).toMatch(/^https:\/\//);
    }
  });
});

describe('Feiertag heute oder morgen', () => {
  const dossiers = parseDossiers({
    dossiers: [{ ...basis, feiertage: [divali], termine: [{ datum: '2027-10-29', feiertag: 'divali' }] }],
  });

  it('meldet am Vortag „morgen“ und am Feiertag „heute“', () => {
    expect(feiertagHeuteOderMorgen(dossiers, Date.parse('2027-10-28T18:00:00+04:00'))?.wann).toBe('morgen');
    expect(feiertagHeuteOderMorgen(dossiers, Date.parse('2027-10-29T07:00:00+04:00'))?.wann).toBe('heute');
    expect(feiertagHeuteOderMorgen(dossiers, Date.parse('2027-10-30T07:00:00+04:00'))).toBeUndefined();
  });

  it('Newsletter am Vorabend nennt den Feiertag mit Link ins Dossier', () => {
    const jetzt = Date.parse('2027-10-28T17:50:00+04:00');
    const zeit = new Date(jetzt).toISOString();
    const thema: Thema = {
      id: 'a', rubrik: 'alltag', titel: 'T', status: 'aktiv', erstellt: zeit, aktualisiert: zeit, top: false, warTop: false,
      updates: [{ zeit, nurDatum: false, titel: 'T', text: 'Text', quellen: [], i18n: {} }],
    };
    const html = baueMail({ stand: new Date(jetzt).toISOString(), themen: [thema], videos: [] }, undefined, 'abend', jetzt, dossiers)?.html ?? '';
    expect(html).toContain('Morgen ist Feiertag auf Mauritius');
    expect(html).toContain('Divali');
    expect(html).toContain('/dossier/feiertage#feiertag-divali');
  });
});
