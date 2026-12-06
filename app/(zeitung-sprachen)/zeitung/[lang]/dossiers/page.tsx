import type { Metadata } from 'next';

import { dossiersMetadaten, DossiersSeite } from '@/app/(zeitung)/zeitung/_seiten/dossier';
import { sprachePruefen, sprachParameter } from '../sprache';

export const revalidate = 600;
export const generateStaticParams = sprachParameter;

interface Props {
  params: Promise<{ lang: string }>;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return dossiersMetadaten(sprachePruefen((await params).lang));
}

export default async function Seite({ params }: Props) {
  return <DossiersSeite sprache={sprachePruefen((await params).lang)} />;
}
