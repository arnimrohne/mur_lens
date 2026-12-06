import { describe, expect, it } from 'vitest';

import { mitSprache, pfadInSprache, sprachAlternativen, zerlegePfad } from '@/lib/zeitung/sprach-pfade';

describe('Sprach-Adressen', () => {
  it('setzt das Präfix nur für FR und EN', () => {
    expect(mitSprache('/', 'de')).toBe('/');
    expect(mitSprache('/', 'fr')).toBe('/fr');
    expect(mitSprache('/thema/x', 'en')).toBe('/en/thema/x');
    expect(mitSprache('/thema/x', 'de')).toBe('/thema/x');
  });

  it('zerlegt Pfade mit und ohne /zeitung', () => {
    expect(zerlegePfad('/fr/thema/x')).toEqual({ basis: '', sprache: 'fr', rest: '/thema/x' });
    expect(zerlegePfad('/zeitung/en')).toEqual({ basis: '/zeitung', sprache: 'en', rest: '/' });
    expect(zerlegePfad('/dossiers')).toEqual({ basis: '', sprache: 'de', rest: '/dossiers' });
    expect(zerlegePfad('/')).toEqual({ basis: '', sprache: 'de', rest: '/' });
  });

  it('wechselt die Sprache derselben Seite', () => {
    expect(pfadInSprache('/fr/thema/x', 'en')).toBe('/en/thema/x');
    expect(pfadInSprache('/en', 'de')).toBe('/');
    expect(pfadInSprache('/zeitung/thema/x', 'fr')).toBe('/zeitung/fr/thema/x');
    expect(pfadInSprache('/zeitung/fr', 'de')).toBe('/zeitung/');
  });

  it('liefert kanonische Adresse und hreflang für alle Sprachen', () => {
    const a = sprachAlternativen('/dossier/chagos', 'fr');
    expect(a.canonical).toBe('/fr/dossier/chagos');
    expect(a.languages).toEqual({ de: '/dossier/chagos', fr: '/fr/dossier/chagos', en: '/en/dossier/chagos', 'x-default': '/dossier/chagos' });
  });
});
