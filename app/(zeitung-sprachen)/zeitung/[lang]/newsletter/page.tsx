import type { Metadata } from 'next';

import { newsletterMetadaten, NewsletterAnmeldeSeite } from '@/app/(zeitung)/zeitung/_seiten/newsletter';
import { sprachePruefen } from '../sprache';

export const dynamic = 'force-dynamic';

interface Props {
  params: Promise<{ lang: string }>;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return newsletterMetadaten(sprachePruefen((await params).lang));
}

export default async function Seite({ params }: Props) {
  return <NewsletterAnmeldeSeite sprache={sprachePruefen((await params).lang)} />;
}
