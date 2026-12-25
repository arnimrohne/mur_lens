import { dossierPfad, DOSSIERS_PFAD } from '@/lib/zeitung/dossiers';
import { ladeDossiers, ladeZeitung } from '@/lib/zeitung/lade-daten';
import { SEITEN_URL } from '@/lib/zeitung/seite';
import { sprachUrl, SPRACHEN } from '@/lib/zeitung/sprach-pfade';
import { themaPfad } from '@/lib/zeitung/teilen';

export const revalidate = 600;

interface Eintrag {
  pfad: string;
  geaendert: string;
  haeufigkeit: string;
  prioritaet: string;
  /** In allen drei Sprachen (mit hreflang-Verweisen) oder nur auf Deutsch (Rechtstexte). */
  sprachen: boolean;
}

/** Sitemap für gazet.morisyen.de (per Middleware unter /sitemap.xml erreichbar), je Seite alle Sprachfassungen. */
export async function GET(): Promise<Response> {
  const [daten, dossiers] = await Promise.all([ladeZeitung(), ladeDossiers()]);
  const stand = daten.stand || new Date().toISOString();
  const eintraege: Eintrag[] = [
    { pfad: '/', geaendert: stand, haeufigkeit: 'hourly', prioritaet: '1.0', sprachen: true },
    { pfad: '/newsletter', geaendert: stand, haeufigkeit: 'monthly', prioritaet: '0.3', sprachen: true },
    { pfad: '/so-arbeiten-wir', geaendert: stand, haeufigkeit: 'monthly', prioritaet: '0.3', sprachen: true },
    { pfad: '/presse', geaendert: stand, haeufigkeit: 'monthly', prioritaet: '0.3', sprachen: true },
    { pfad: '/werbung', geaendert: stand, haeufigkeit: 'monthly', prioritaet: '0.3', sprachen: true },
    { pfad: '/zyklon', geaendert: stand, haeufigkeit: 'daily', prioritaet: '0.5', sprachen: true },
    { pfad: '/impressum', geaendert: stand, haeufigkeit: 'yearly', prioritaet: '0.1', sprachen: false },
    { pfad: '/datenschutz', geaendert: stand, haeufigkeit: 'yearly', prioritaet: '0.1', sprachen: false },
    { pfad: '/nutzungsbedingungen', geaendert: stand, haeufigkeit: 'yearly', prioritaet: '0.1', sprachen: false },
    ...(dossiers.length > 0
      ? [{ pfad: DOSSIERS_PFAD, geaendert: stand, haeufigkeit: 'weekly', prioritaet: '0.6', sprachen: true }]
      : []),
    ...dossiers.map((d) => ({ pfad: dossierPfad(d.id), geaendert: d.stand, haeufigkeit: 'weekly', prioritaet: '0.6', sprachen: true })),
    ...daten.themen.map((thema) => ({
      pfad: themaPfad(thema.id),
      geaendert: thema.aktualisiert,
      haeufigkeit: 'daily',
      prioritaet: thema.status === 'archiv' ? '0.4' : '0.7',
      sprachen: true,
    })),
  ];
  const zeilen: string[] = [];
  for (const e of eintraege) {
    const zeit = new Date(e.geaendert).toISOString();
    const varianten = e.sprachen
      ? [...SPRACHEN.map((s) => `<xhtml:link rel="alternate" hreflang="${s}" href="${sprachUrl(e.pfad, s)}"/>`),
         `<xhtml:link rel="alternate" hreflang="x-default" href="${sprachUrl(e.pfad, 'de')}"/>`].join('')
      : '';
    for (const s of e.sprachen ? SPRACHEN : (['de'] as const)) {
      const loc = e.sprachen ? sprachUrl(e.pfad, s) : `${SEITEN_URL}${e.pfad}`;
      zeilen.push(
        `  <url><loc>${loc}</loc><lastmod>${zeit}</lastmod>` +
          `<changefreq>${e.haeufigkeit}</changefreq><priority>${e.prioritaet}</priority>${varianten}</url>`,
      );
    }
  }
  const xml = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ...zeilen,
    '</urlset>',
  ].join('\n');
  return new Response(xml, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
