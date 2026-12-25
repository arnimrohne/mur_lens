import type { Sprache } from './types';

/** Pfad des Vorschaubilds (Open Graph, 1200×630) einer Seite; erzeugt von app/(zeitung)/zeitung/og/[art]/[id]/route.tsx. */
export function vorschauPfad(art: 'thema' | 'dossier' | 'seite', id: string, sprache: Sprache = 'de'): string {
  const pfad = `/og/${art}/${encodeURIComponent(id)}`;
  return sprache === 'de' ? pfad : `${pfad}?s=${sprache}`;
}
