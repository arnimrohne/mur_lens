import { soArbeitenWirMetadaten, SoArbeitenWirSeite } from '../_seiten/so-arbeiten-wir';

export const metadata = soArbeitenWirMetadaten('de');

export default function Seite() {
  return <SoArbeitenWirSeite sprache="de" />;
}
