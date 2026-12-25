import type { Metadata } from 'next';

import { werbungMetadaten, WerbungSeite } from '@/app/(zeitung)/zeitung/_seiten/werbung';
import { sprachParameter, sprachePruefen } from '../sprache';

interface Props {
  params: Promise<{ lang: string }>;
}

export function generateStaticParams() {
  return sprachParameter();
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return werbungMetadaten(sprachePruefen((await params).lang));
}

export default async function Seite({ params }: Props) {
  return <WerbungSeite sprache={sprachePruefen((await params).lang)} />;
}
