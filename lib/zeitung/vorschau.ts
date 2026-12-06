/** Pfad des Vorschaubilds (Open Graph, 1200×630) einer Seite; erzeugt von app/zeitung/og/[art]/[id]/route.tsx. */
export function vorschauPfad(art: 'thema' | 'dossier' | 'seite', id: string): string {
  return `/og/${art}/${encodeURIComponent(id)}`;
}
