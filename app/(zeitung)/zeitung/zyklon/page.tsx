import { zyklonMetadaten, ZyklonSeite } from '../_seiten/zyklon';

export const revalidate = 600;
export const metadata = zyklonMetadaten('de');

export default function Seite() {
  return <ZyklonSeite sprache="de" />;
}
