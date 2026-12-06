import type { Metadata } from 'next';

import { startMetadaten, StartSeite } from '../_seiten/start';
import { sprachePruefen, sprachParameter } from './sprache';

export const revalidate = 600;
export const dynamicParams = false;
export const generateStaticParams = sprachParameter;

interface Props {
  params: Promise<{ lang: string }>;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return startMetadaten(sprachePruefen((await params).lang));
}

export default async function Seite({ params }: Props) {
  return <StartSeite sprache={sprachePruefen((await params).lang)} />;
}
