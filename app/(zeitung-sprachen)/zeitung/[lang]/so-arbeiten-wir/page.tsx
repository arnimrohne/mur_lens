import type { Metadata } from 'next';

import { soArbeitenWirMetadaten, SoArbeitenWirSeite } from '@/app/(zeitung)/zeitung/_seiten/so-arbeiten-wir';
import { sprachParameter, sprachePruefen } from '../sprache';

interface Props {
  params: Promise<{ lang: string }>;
}

export function generateStaticParams() {
  return sprachParameter();
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return soArbeitenWirMetadaten(sprachePruefen((await params).lang));
}

export default async function Seite({ params }: Props) {
  return <SoArbeitenWirSeite sprache={sprachePruefen((await params).lang)} />;
}
