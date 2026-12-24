import type { Metadata, Viewport } from 'next';
import { Bricolage_Grotesque, IBM_Plex_Mono, Source_Serif_4 } from 'next/font/google';

import { Analyse } from '@/components/zeitung/analyse';
import { impressumVollstaendig, SEITEN_BESCHREIBUNG, SEITEN_NAME, SEITEN_URL, SUCHBEGRIFFE } from '@/lib/zeitung/seite';

import '@/app/globals.css';
import '@/app/(zeitung)/zeitung/zeitung.css';

// Schriften werden beim Build heruntergeladen und von der eigenen Domain
// ausgeliefert: Besucher stellen keine Verbindung zu Google her.
const display = Bricolage_Grotesque({ subsets: ['latin'], weight: ['500', '700', '800'], variable: '--font-gz-display' });
const body = Source_Serif_4({ subsets: ['latin'], weight: ['400', '600'], variable: '--font-gz-body' });
const mono = IBM_Plex_Mono({ subsets: ['latin'], weight: ['400', '500'], variable: '--font-gz-mono' });

const indexierbar = impressumVollstaendig();

export const ZEITUNG_METADATEN: Metadata = {
  metadataBase: new URL(SEITEN_URL),
  title: {
    default: `${SEITEN_NAME} – Nachrichten aus Mauritius`,
    template: `%s – ${SEITEN_NAME}`,
  },
  description: SEITEN_BESCHREIBUNG,
  keywords: SUCHBEGRIFFE,
  applicationName: SEITEN_NAME,
  manifest: null,
  alternates: { canonical: '/', types: { 'application/rss+xml': '/feed.xml' } },
  openGraph: {
    type: 'website',
    siteName: SEITEN_NAME,
    title: `${SEITEN_NAME} – Nachrichten aus Mauritius`,
    description: SEITEN_BESCHREIBUNG,
    url: '/',
    locale: 'de_DE',
    alternateLocale: ['fr_FR', 'en_GB'],
    images: [{ url: '/og/seite/start', width: 1200, height: 630, alt: SEITEN_NAME }],
  },
  twitter: {
    card: 'summary_large_image',
    title: `${SEITEN_NAME} – Nachrichten aus Mauritius`,
    description: SEITEN_BESCHREIBUNG,
    images: ['/og/seite/start'],
  },
  // Google Search Console (Property https://gazet.morisyen.de/, Bestätigung per HTML-Tag; öffentlicher Wert)
  verification: { google: '41dn6z2n--fPriCAmB5vwq-dWfrLdLFDiFpsPw4fooE' },
  appleWebApp: { capable: true, title: SEITEN_NAME, statusBarStyle: 'default' },
  robots: indexierbar
    ? { index: true, follow: true, googleBot: { index: true, follow: true, 'max-snippet': -1 } }
    : { index: false, follow: false },
};

export const ZEITUNG_VIEWPORT: Viewport = {
  themeColor: [
    { media: '(prefers-color-scheme: light)', color: '#fdfaf5' },
    { media: '(prefers-color-scheme: dark)', color: '#101418' },
  ],
  width: 'device-width',
  initialScale: 1,
  maximumScale: 5,
  userScalable: true,
  viewportFit: 'cover',
};

/** HTML-Grundgerüst der Zeitung; lang folgt der Sprache der Seite (DE ohne Präfix, /fr, /en). */
export function ZeitungHtml({ lang, children }: { lang: string; children: React.ReactNode }) {
  return (
    <html lang={lang}>
      <body>
        <div className={`gazet ${display.variable} ${body.variable} ${mono.variable}`}>
          {children}
          <Analyse />
        </div>
      </body>
    </html>
  );
}
