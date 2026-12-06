import type { Metadata } from 'next';

import { dossierMetadaten, DossierSeite } from '@/app/(zeitung)/zeitung/_seiten/dossier';
import { sprachePruefen } from '../../sprache';

export const revalidate = 600;
export const dynamicParams = true;

export function generateStaticParams(): { lang: string; id: string }[] {
  return [];
}

interface Props {
  params: Promise<{ lang: string; id: string }>;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { lang, id } = await params;
  return dossierMetadaten(id, sprachePruefen(lang));
}

export default async function Seite({ params }: Props) {
  const { lang, id } = await params;
  return <DossierSeite id={id} sprache={sprachePruefen(lang)} />;
}
