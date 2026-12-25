import { startMetadaten, StartSeite } from './_seiten/start';

/** Seite wird höchstens alle 10 Minuten mit neuen Daten erzeugt. */
export const revalidate = 600;

export const metadata = startMetadaten('de');

export default function ZeitungSeite() {
  return <StartSeite sprache="de" />;
}
