import type { Metadata } from 'next';

import { vorschauPfad } from '@/lib/zeitung/vorschau';
import { notFound } from 'next/navigation';

import { DossierAnsicht } from '@/components/zeitung/dossier-ansicht';
import { dossierPfad, findeDossier, themenZuDossier } from '@/lib/zeitung/dossiers';
import { ladeDossiers, ladeZeitung } from '@/lib/zeitung/lade-daten';
import { SEITEN_NAME } from '@/lib/zeitung/seite';
import { alsSkriptJson, dossierDaten } from '@/lib/zeitung/strukturierte-daten';

export const revalidate = 600;
export const dynamicParams = true;

export function generateStaticParams(): { id: string }[] {
  return [];
}

interface DossierSeiteProps {
  params: Promise<{ id: string }>;
}

export async function generateMetadata({ params }: DossierSeiteProps): Promise<Metadata> {
  const { id } = await params;
  const dossier = findeDossier(await ladeDossiers(), decodeURIComponent(id));
  if (!dossier) return { title: 'Dossier nicht gefunden', robots: { index: false } };
  return {
    title: dossier.titel.de,
    description: dossier.kurz.de.slice(0, 200),
    alternates: { canonical: dossierPfad(dossier.id) },
    openGraph: {
      type: 'article',
      siteName: SEITEN_NAME,
      title: dossier.titel.de,
      description: dossier.kurz.de.slice(0, 200),
      url: dossierPfad(dossier.id),
      locale: 'de_DE',
      modifiedTime: dossier.stand,
      images: [{ url: vorschauPfad('dossier', dossier.id), width: 1200, height: 630, alt: dossier.titel.de }],
    },
    twitter: { card: 'summary_large_image', title: dossier.titel.de, images: [vorschauPfad('dossier', dossier.id)] },
  };
}

export default async function DossierSeite({ params }: DossierSeiteProps) {
  const { id } = await params;
  const [daten, dossiers] = await Promise.all([ladeZeitung(), ladeDossiers()]);
  const dossier = findeDossier(dossiers, decodeURIComponent(id));
  if (!dossier) notFound();
  const jsonLd = dossierDaten(dossier);
  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: alsSkriptJson(jsonLd) }} />
      <DossierAnsicht dossier={dossier} themen={themenZuDossier(daten, dossier)} stand={daten.stand} />
    </>
  );
}
