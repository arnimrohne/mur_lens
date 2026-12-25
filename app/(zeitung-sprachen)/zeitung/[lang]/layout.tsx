import { ZEITUNG_METADATEN, ZEITUNG_VIEWPORT, ZeitungHtml } from '@/components/zeitung/zeitung-rahmen';
import { PRAEFIX_SPRACHEN } from '@/lib/zeitung/sprach-pfade';

// Wurzel-Layout der Sprachfassungen /fr und /en, damit <html lang> zur Sprache der Seite passt.
export const metadata = ZEITUNG_METADATEN;
export const viewport = ZEITUNG_VIEWPORT;

export default async function SprachLayout({ children, params }: { children: React.ReactNode; params: Promise<{ lang: string }> }) {
  const { lang } = await params;
  const sprache = (PRAEFIX_SPRACHEN as readonly string[]).includes(lang) ? lang : 'de';
  return <ZeitungHtml lang={sprache}>{children}</ZeitungHtml>;
}
