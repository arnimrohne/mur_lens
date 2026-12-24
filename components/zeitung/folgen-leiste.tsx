import { feedPfad } from '@/lib/zeitung/feed';
import { TELEGRAM_KANAL_LINK, WHATSAPP_KANAL, YOUTUBE_KANAL } from '@/lib/zeitung/seite';
import type { Sprache } from '@/lib/zeitung/types';

import { TelegramSymbol, WhatsAppSymbol, YouTubeSymbol } from './fuss-links';

/** Briefumschlag für den Newsletter. */
function BriefSymbol() {
  return (
    <svg className="gz-yt-symbol" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <rect x="2" y="4.5" width="20" height="15" rx="3" fill="#0f6e5c" />
      <path d="M4.5 7.5 12 13l7.5-5.5" fill="none" stroke="#fff" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

/** Übliches RSS-Zeichen (orange, Punkt und zwei Bögen). */
function RssSymbol() {
  return (
    <svg className="gz-yt-symbol" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <rect width="24" height="24" rx="5" fill="#F26522" />
      <circle cx="7" cy="17" r="2" fill="#fff" />
      <path d="M5 11a8 8 0 0 1 8 8M5 6a13 13 0 0 1 13 13" fill="none" stroke="#fff" strokeWidth="2.4" strokeLinecap="round" />
    </svg>
  );
}

interface Kanal {
  name: string;
  text: string;
  href: string;
  symbol: React.ReactNode;
  extern: boolean;
}

const TEXTE: Record<Sprache, { titel: string; unter: string; youtube: string; whatsapp: string; telegram: string; newsletter: string; rss: string; nurDe: string }> = {
  de: {
    titel: 'Gazet Morisyen folgen',
    unter: 'Nachrichten aus Mauritius dort, wo Sie ohnehin lesen – kostenlos und jederzeit abbestellbar.',
    youtube: 'Sendung mittwochs und freitags, dazu Shorts',
    whatsapp: 'Tagesüberblick mit den wichtigsten Themen',
    telegram: 'Tagesüberblick jeden Morgen',
    newsletter: 'Die wichtigsten Nachrichten per E-Mail',
    rss: 'Alle Meldungen im Feedreader',
    nurDe: '',
  },
  fr: {
    titel: 'Suivre Gazet Morisyen',
    unter: 'L’actualité de Maurice là où vous lisez déjà – gratuit et sans engagement.',
    youtube: 'Journal le mercredi et le vendredi, et des Shorts',
    whatsapp: 'Le point du jour avec les sujets clés',
    telegram: 'Le point du jour chaque matin',
    newsletter: 'L’essentiel de l’actualité par e-mail',
    rss: 'Toutes les brèves dans votre lecteur de flux',
    nurDe: ' (en allemand)',
  },
  en: {
    titel: 'Follow Gazet Morisyen',
    unter: 'News from Mauritius wherever you already read – free, and you can stop any time.',
    youtube: 'News programme on Wednesdays and Fridays, plus Shorts',
    whatsapp: 'Daily briefing with the main stories',
    telegram: 'Daily briefing every morning',
    newsletter: 'The main news by email',
    rss: 'Every story in your feed reader',
    nurDe: ' (in German)',
  },
};

/** Alle Wege, Gazet Morisyen zu folgen, an einer Stelle der Startseite. */
export function FolgenLeiste({ sprache, newsletter }: { sprache: Sprache; newsletter: boolean }) {
  const t = TEXTE[sprache];
  const kanaele: Kanal[] = [
    ...(YOUTUBE_KANAL ? [{ name: 'YouTube', text: t.youtube, href: YOUTUBE_KANAL, symbol: <YouTubeSymbol />, extern: true }] : []),
    ...(WHATSAPP_KANAL ? [{ name: 'WhatsApp', text: t.whatsapp + t.nurDe, href: WHATSAPP_KANAL, symbol: <WhatsAppSymbol />, extern: true }] : []),
    ...(TELEGRAM_KANAL_LINK ? [{ name: 'Telegram', text: t.telegram + t.nurDe, href: TELEGRAM_KANAL_LINK, symbol: <TelegramSymbol />, extern: true }] : []),
    ...(newsletter ? [{ name: 'Newsletter', text: t.newsletter, href: '#newsletter', symbol: <BriefSymbol />, extern: false }] : []),
    { name: 'RSS', text: t.rss, href: feedPfad(sprache), symbol: <RssSymbol />, extern: false },
  ];
  return (
    <section className="gz-folgen" aria-labelledby="gz-folgen-titel">
      <h2 id="gz-folgen-titel">{t.titel}</h2>
      <p className="gz-folgen-unter">{t.unter}</p>
      <ul className="gz-folgen-liste">
        {kanaele.map((k) => (
          <li key={k.name}>
            <a
              className="gz-folgen-kachel"
              href={k.href}
              {...(k.extern ? { rel: 'noopener' } : {})}
              {...(k.name === 'RSS' ? { type: 'application/rss+xml' } : {})}
            >
              <span className="gz-folgen-symbol">{k.symbol}</span>
              <span>
                <strong>{k.name}</strong>
                <small>{k.text}</small>
              </span>
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
}
