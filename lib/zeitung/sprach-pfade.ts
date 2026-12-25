/**
 * Sprach-Adressen: Deutsch ohne Präfix (/thema/x), Französisch und Englisch mit /fr bzw. /en (/fr/thema/x).
 * So hat jede Sprachfassung eine eigene Adresse, die Suchmaschinen erfassen können.
 */

import type { Metadata } from 'next';

import { SEITEN_URL } from './seite';
import type { Sprache } from './types';

export const SPRACHEN: Sprache[] = ['de', 'fr', 'en'];
/** Sprachen mit eigenem Pfad-Präfix (Deutsch ist die Grundfassung ohne Präfix). */
export const PRAEFIX_SPRACHEN = ['fr', 'en'] as const;

const PRAEFIX: Record<Sprache, string> = { de: '', fr: '/fr', en: '/en' };
export const OG_LOCALE: Record<Sprache, string> = { de: 'de_DE', fr: 'fr_FR', en: 'en_GB' };

/** Pfad in einer Sprache, z. B. mitSprache('/thema/x', 'fr') → '/fr/thema/x', mitSprache('/', 'en') → '/en'. */
export function mitSprache(pfad: string, sprache: Sprache): string {
  const p = pfad.startsWith('/') ? pfad : `/${pfad}`;
  if (sprache === 'de') return p;
  return p === '/' ? PRAEFIX[sprache] : `${PRAEFIX[sprache]}${p}`;
}

/** Sprache und Pfad ohne Präfix aus einem Pfad lesen (ein /zeitung davor bleibt als „basis“ erhalten). */
export function zerlegePfad(pfad: string): { basis: string; sprache: Sprache; rest: string } {
  const treffer = /^(\/zeitung)?(?:\/(fr|en))?(\/.*)?$/.exec(pfad);
  if (!treffer) return { basis: '', sprache: 'de', rest: pfad || '/' };
  return { basis: treffer[1] ?? '', sprache: (treffer[2] as Sprache | undefined) ?? 'de', rest: treffer[3] || '/' };
}

/** Derselbe Pfad in einer anderen Sprache (für den Sprachwechsel im Browser). */
export function pfadInSprache(pfad: string, sprache: Sprache): string {
  const { basis, rest } = zerlegePfad(pfad);
  return `${basis}${mitSprache(rest, sprache)}` || '/';
}

/** Kanonische Adresse und hreflang-Verweise auf alle Sprachfassungen eines Pfads (für Next-Metadaten). */
export function sprachAlternativen(pfad: string, sprache: Sprache): NonNullable<Metadata['alternates']> {
  return {
    canonical: mitSprache(pfad, sprache),
    languages: {
      de: mitSprache(pfad, 'de'),
      fr: mitSprache(pfad, 'fr'),
      en: mitSprache(pfad, 'en'),
      'x-default': mitSprache(pfad, 'de'),
    },
    // RSS-Feed der Sprache, damit Feedreader ihn auf jeder Seite finden
    types: { 'application/rss+xml': mitSprache('/feed.xml', sprache) },
  };
}

/** Volle Adresse eines Pfads in einer Sprache. */
export function sprachUrl(pfad: string, sprache: Sprache): string {
  return `${SEITEN_URL}${mitSprache(pfad, sprache)}`;
}
