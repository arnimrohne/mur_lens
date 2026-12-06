import { dossiersMetadaten, DossiersSeite } from '../_seiten/dossier';

export const revalidate = 600;

export const metadata = dossiersMetadaten('de');

export default function Seite() {
  return <DossiersSeite sprache="de" />;
}
