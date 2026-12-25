import { werbungMetadaten, WerbungSeite } from '../_seiten/werbung';

export const metadata = werbungMetadaten('de');

export default function Seite() {
  return <WerbungSeite sprache="de" />;
}
