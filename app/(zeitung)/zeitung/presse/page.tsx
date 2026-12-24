import { presseMetadaten, PresseSeite } from '../_seiten/presse';

export const metadata = presseMetadaten('de');

export default function Seite() {
  return <PresseSeite sprache="de" />;
}
