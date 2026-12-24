import type { Metadata } from 'next';

import { zyklonMetadaten, ZyklonSeite } from '@/app/(zeitung)/zeitung/_seiten/zyklon';
import { sprachParameter, sprachePruefen } from '../sprache';

export const revalidate = 600;

interface Props {
  params: Promise<{ lang: string }>;
}

export function generateStaticParams() {
  return sprachParameter();
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return zyklonMetadaten(sprachePruefen((await params).lang));
}

export default async function Seite({ params }: Props) {
  return <ZyklonSeite sprache={sprachePruefen((await params).lang)} />;
}
