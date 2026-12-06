import type { Metadata } from 'next';

import { dossierMetadaten, DossierSeite } from '../../_seiten/dossier';

export const revalidate = 600;
export const dynamicParams = true;

export function generateStaticParams(): { id: string }[] {
  return [];
}

interface Props {
  params: Promise<{ id: string }>;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return dossierMetadaten((await params).id, 'de');
}

export default async function Seite({ params }: Props) {
  return <DossierSeite id={(await params).id} sprache="de" />;
}
