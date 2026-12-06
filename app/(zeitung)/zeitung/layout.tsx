import { ZEITUNG_METADATEN, ZEITUNG_VIEWPORT, ZeitungHtml } from '@/components/zeitung/zeitung-rahmen';

// Eigenes Wurzel-Layout der deutschen Zeitung (lang="de"); /fr und /en haben ihr eigenes in (zeitung-sprachen).
export const metadata = ZEITUNG_METADATEN;
export const viewport = ZEITUNG_VIEWPORT;

export default function ZeitungLayout({ children }: { children: React.ReactNode }) {
  return <ZeitungHtml lang="de">{children}</ZeitungHtml>;
}
