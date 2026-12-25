import { feedPfad } from '@/lib/zeitung/feed';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';
import { TELEGRAM_KANAL_LINK, WHATSAPP_KANAL, YOUTUBE_KANAL } from '@/lib/zeitung/seite';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';

interface FussLinksProps {
  sprache?: Sprache;
  texte: OberflaechenTexte;
  newsletter?: boolean;
}

/** YouTube-Symbol (rotes Abspielfeld) nach den Markenrichtlinien, nur als Link zum eigenen Kanal. */
export function YouTubeSymbol() {
  return (
    <svg className="gz-yt-symbol" viewBox="0 0 28 20" width="28" height="20" aria-hidden="true">
      <rect width="28" height="20" rx="5" fill="#FF0000" />
      <path d="M11 5.5v9l8-4.5z" fill="#FFFFFF" />
    </svg>
  );
}

/** Der Kanal ist deutschsprachig; auf FR/EN steht das dabei. */
/** Schlichte Sprechblase in WhatsApp-Grün (kein Markenlogo nachgebaut). */
function WhatsAppSymbol() {
  return (
    <svg className="gz-yt-symbol" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <path d="M12 2.5a9.5 9.5 0 0 0-8.2 14.3L2.5 21.5l4.8-1.3A9.5 9.5 0 1 0 12 2.5z" fill="#25D366" />
      <path d="M8 9.2c0-.6.5-1.2 1-1.2h.6c.3 0 .5.2.6.4l.7 1.6c.1.3 0 .6-.2.8l-.5.5c.6 1.2 1.5 2.1 2.7 2.7l.5-.5c.2-.2.5-.3.8-.2l1.6.7c.2.1.4.3.4.6v.6c0 .6-.6 1-1.2 1C11.2 16.2 8 13 8 9.2z" fill="#FFFFFF" />
    </svg>
  );
}

const TELEGRAM_TEXT: Record<Sprache, string> = {
  de: 'Telegram-Kanal',
  fr: 'Chaîne Telegram (en allemand)',
  en: 'Telegram channel (in German)',
};

/** Schlichter Papierflieger im Telegram-Blau. */
function TelegramSymbol() {
  return (
    <svg className="gz-yt-symbol" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <circle cx="12" cy="12" r="10" fill="#2AABEE" />
      <path d="M6.2 11.6l9.9-3.9c.5-.2.9.1.8.7l-1.7 8c-.1.5-.5.7-.9.4l-2.6-1.9-1.3 1.2c-.1.1-.3.2-.5.2l.2-2.7 4.8-4.4c.2-.2 0-.3-.3-.1l-5.9 3.7-2.5-.8c-.6-.2-.6-.6 0-.9z" fill="#FFFFFF" />
    </svg>
  );
}

const WHATSAPP_TEXT: Record<Sprache, string> = {
  de: 'WhatsApp-Kanal',
  fr: 'Chaîne WhatsApp (en allemand)',
  en: 'WhatsApp channel (in German)',
};

const ZYKLON: Record<Sprache, string> = { de: 'Zyklon-Lage', fr: 'Cyclones', en: 'Cyclone watch' };
const SO_ARBEITEN_WIR: Record<Sprache, string> = { de: 'So arbeiten wir', fr: 'Notre méthode', en: 'How we work' };
const WERBEN: Record<Sprache, string> = { de: 'Werben', fr: 'Publicité', en: 'Advertise' };
const PRESSE: Record<Sprache, string> = { de: 'Presse', fr: 'Presse', en: 'Press' };

/** Fußzeilen-Links: Impressum, Datenschutz, Nutzungsbedingungen, YouTube- und WhatsApp-Kanal, Newsletter. */
export function FussLinks({ texte, newsletter = false, sprache = 'de' }: FussLinksProps) {
  return (
    <p className="gz-fuss-links">
      <a href={mitSprache('/zyklon', sprache)}>{ZYKLON[sprache]}</a>
      <a href={mitSprache('/so-arbeiten-wir', sprache)}>{SO_ARBEITEN_WIR[sprache]}</a>
      <a href={mitSprache('/presse', sprache)}>{PRESSE[sprache]}</a>
      <a href={mitSprache('/werbung', sprache)}>{WERBEN[sprache]}</a>
      <a href="/impressum">{texte.impressum}</a>
      <a href="/datenschutz">{texte.datenschutz}</a>
      <a href="/nutzungsbedingungen">{texte.nutzungsbedingungen}</a>
      {newsletter && <a href={mitSprache('/newsletter', sprache)}>Newsletter</a>}
      <a href={feedPfad(sprache)} type="application/rss+xml">RSS</a>
      {YOUTUBE_KANAL && (
        <a className="gz-yt-link" href={YOUTUBE_KANAL} rel="noopener">
          <YouTubeSymbol />
          {texte.youtube}
        </a>
      )}
      {WHATSAPP_KANAL && (
        <a className="gz-yt-link" href={WHATSAPP_KANAL} rel="noopener">
          <WhatsAppSymbol />
          {WHATSAPP_TEXT[sprache]}
        </a>
      )}
      {TELEGRAM_KANAL_LINK && (
        <a className="gz-yt-link" href={TELEGRAM_KANAL_LINK} rel="noopener">
          <TelegramSymbol />
          {TELEGRAM_TEXT[sprache]}
        </a>
      )}
    </p>
  );
}
