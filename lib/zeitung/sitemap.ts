/**
 * Baut die Sitemap. <lastmod> steht nur dort, wo wir die letzte inhaltliche Änderung wirklich kennen:
 * Suchmaschinen misstrauen der Angabe sonst auf der ganzen Website.
 */

import { dossierPfad, DOSSIERS_PFAD } from './dossiers';
import { SEITEN_URL } from './seite';
import { sprachUrl, SPRACHEN } from './sprach-pfade';
import { themaPfad } from './teilen';
import type { ArchivVerweis, Dossier, ZeitungDaten } from './types';

interface Eintrag {
  pfad: string;
  /** Letzte inhaltliche Änderung (ISO); weglassen, wenn unbekannt. */
  geaendert?: string;
  haeufigkeit: string;
  prioritaet: string;
  /** In allen drei Sprachen (mit hreflang-Verweisen) oder nur auf Deutsch (Rechtstexte). */
  sprachen: boolean;
}

function juengste(zeiten: string[]): string | undefined {
  return zeiten.reduce<string | undefined>((a, b) => (a === undefined || Date.parse(b) > Date.parse(a) ? b : a), undefined);
}

export function sitemapXml(daten: ZeitungDaten, dossiers: Dossier[], archiv: ArchivVerweis[]): string {
  const aktuelle = new Set(daten.themen.map((t) => t.id));
  const eintraege: Eintrag[] = [
    { pfad: '/', geaendert: daten.stand, haeufigkeit: 'hourly', prioritaet: '1.0', sprachen: true },
    { pfad: '/newsletter', haeufigkeit: 'monthly', prioritaet: '0.3', sprachen: true },
    { pfad: '/so-arbeiten-wir', haeufigkeit: 'monthly', prioritaet: '0.3', sprachen: true },
    { pfad: '/presse', haeufigkeit: 'monthly', prioritaet: '0.3', sprachen: true },
    { pfad: '/werbung', haeufigkeit: 'monthly', prioritaet: '0.3', sprachen: true },
    { pfad: '/zyklon', haeufigkeit: 'daily', prioritaet: '0.5', sprachen: true },
    { pfad: '/impressum', haeufigkeit: 'yearly', prioritaet: '0.1', sprachen: false },
    { pfad: '/datenschutz', haeufigkeit: 'yearly', prioritaet: '0.1', sprachen: false },
    { pfad: '/nutzungsbedingungen', haeufigkeit: 'yearly', prioritaet: '0.1', sprachen: false },
    ...(dossiers.length > 0
      ? [{ pfad: DOSSIERS_PFAD, geaendert: juengste(dossiers.map((d) => d.stand)), haeufigkeit: 'weekly', prioritaet: '0.6', sprachen: true }]
      : []),
    ...dossiers.map((d) => ({ pfad: dossierPfad(d.id), geaendert: d.stand, haeufigkeit: 'weekly', prioritaet: '0.6', sprachen: true })),
    ...daten.themen.map((thema) => ({
      pfad: themaPfad(thema.id),
      geaendert: thema.aktualisiert,
      haeufigkeit: 'daily',
      prioritaet: thema.status === 'archiv' ? '0.4' : '0.7',
      sprachen: true,
    })),
    ...archiv
      .filter((t) => !aktuelle.has(t.id))
      .map((t) => ({ pfad: themaPfad(t.id), geaendert: t.aktualisiert, haeufigkeit: 'yearly', prioritaet: '0.3', sprachen: true })),
  ];
  const zeilen: string[] = [];
  for (const e of eintraege) {
    const lastmod = e.geaendert ? `<lastmod>${new Date(e.geaendert).toISOString()}</lastmod>` : '';
    const varianten = e.sprachen
      ? [...SPRACHEN.map((s) => `<xhtml:link rel="alternate" hreflang="${s}" href="${sprachUrl(e.pfad, s)}"/>`),
         `<xhtml:link rel="alternate" hreflang="x-default" href="${sprachUrl(e.pfad, 'de')}"/>`].join('')
      : '';
    for (const s of e.sprachen ? SPRACHEN : (['de'] as const)) {
      const loc = e.sprachen ? sprachUrl(e.pfad, s) : `${SEITEN_URL}${e.pfad}`;
      zeilen.push(
        `  <url><loc>${loc}</loc>${lastmod}` +
          `<changefreq>${e.haeufigkeit}</changefreq><priority>${e.prioritaet}</priority>${varianten}</url>`,
      );
    }
  }
  return [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ...zeilen,
    '</urlset>',
  ].join('\n');
}
