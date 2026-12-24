import type { Metadata } from 'next';

import { presseMetadaten, PresseSeite } from '@/app/(zeitung)/zeitung/_seiten/presse';
import { sprachParameter, sprachePruefen } from '../sprache';

interface Props {
  params: Promise<{ lang: string }>;
}

export function generateStaticParams() {
  return sprachParameter();
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return presseMetadaten(sprachePruefen((await params).lang));
}

export default async function Seite({ params }: Props) {
  return <PresseSeite sprache={sprachePruefen((await params).lang)} />;
}
