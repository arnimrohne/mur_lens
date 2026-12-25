import type { Metadata } from 'next';

import { themaMetadaten, ThemaSeite } from '../../_seiten/thema';

/** Themenseiten werden beim ersten Aufruf erzeugt und alle 10 Minuten erneuert. */
export const revalidate = 600;
export const dynamicParams = true;

/** Keine Vorab-Erzeugung beim Build; jede Themenseite entsteht beim ersten Aufruf (ISR). */
export function generateStaticParams(): { id: string }[] {
  return [];
}

interface Props {
  params: Promise<{ id: string }>;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return themaMetadaten((await params).id, 'de');
}

export default async function Seite({ params }: Props) {
  return <ThemaSeite id={(await params).id} sprache="de" />;
}
