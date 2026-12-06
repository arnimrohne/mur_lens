import type { Metadata } from 'next';

import { SeitenSprache } from '@/components/zeitung/seiten-sprache';
import { SprachVorschlag } from '@/components/zeitung/sprach-vorschlag';
import { SEITEN_NAME } from '@/lib/zeitung/seite';
import { mitSprache, OG_LOCALE, sprachAlternativen, SPRACHEN } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';

/** Metadaten einer Seite mit Sprach-Adresse: Titel, Beschreibung, kanonische Adresse, hreflang, Vorschau. */
export function sprachMetadaten(opt: {
  sprache: Sprache;
  pfad: string;
  titel: string;
  absolut?: boolean;
  beschreibung: string;
  bild: string;
  art?: 'website' | 'article';
  erstellt?: string;
  geaendert?: string;
  rubrik?: string;
}): Metadata {
  const { sprache, pfad, titel, beschreibung, bild } = opt;
  return {
    title: opt.absolut ? { absolute: titel } : titel,
    description: beschreibung,
    alternates: sprachAlternativen(pfad, sprache),
    openGraph: {
      type: opt.art ?? 'website',
      siteName: SEITEN_NAME,
      title: titel,
      description: beschreibung,
      url: mitSprache(pfad, sprache),
      locale: OG_LOCALE[sprache],
      alternateLocale: SPRACHEN.filter((s) => s !== sprache).map((s) => OG_LOCALE[s]),
      images: [{ url: bild, width: 1200, height: 630, alt: titel }],
      ...(opt.art === 'article' ? { publishedTime: opt.erstellt, modifiedTime: opt.geaendert, section: opt.rubrik } : {}),
    },
    twitter: { card: 'summary_large_image', title: titel, description: beschreibung, images: [bild] },
  };
}

/** Rahmen einer Seite mit Sprach-Adresse: Sprache für alle Komponenten, Vorschlag der passenden Fassung. */
export function SprachRahmen({ sprache, startseite = false, children }: { sprache: Sprache; startseite?: boolean; children: React.ReactNode }) {
  return (
    <SeitenSprache sprache={sprache}>
      {children}
      <SprachVorschlag startseite={startseite} />
    </SeitenSprache>
  );
}
