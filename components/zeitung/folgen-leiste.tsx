import { feedPfad } from '@/lib/zeitung/feed';
import { TELEGRAM_KANAL_LINK, WHATSAPP_KANAL, YOUTUBE_KANAL } from '@/lib/zeitung/seite';
import type { Sprache } from '@/lib/zeitung/types';

import { KanalSymbol } from './kanal-symbol';

const TITEL: Record<Sprache, string> = { de: 'Gazet Morisyen folgen', fr: 'Suivre Gazet Morisyen', en: 'Follow Gazet Morisyen' };
/** WhatsApp- und Telegram-Kanal sind deutschsprachig; auf FR/EN steht das dabei. */
const NUR_DEUTSCH: Record<Sprache, string> = { de: '', fr: ' (en allemand)', en: ' (in German)' };

/** Eigene Kanäle direkt unter den Top-Themen. */
export function FolgenLeiste({ sprache, newsletter }: { sprache: Sprache; newsletter: boolean }) {
  return (
    <nav className="gz-folgen" aria-label={TITEL[sprache]}>
      <span aria-hidden="true">{TITEL[sprache]}</span>
      {WHATSAPP_KANAL && <a href={WHATSAPP_KANAL} rel="noopener" className="gz-folgen-whatsapp"><KanalSymbol kanal="whatsapp" />WhatsApp{NUR_DEUTSCH[sprache]}</a>}
      {TELEGRAM_KANAL_LINK && <a href={TELEGRAM_KANAL_LINK} rel="noopener" className="gz-folgen-telegram"><KanalSymbol kanal="telegram" />Telegram{NUR_DEUTSCH[sprache]}</a>}
      {YOUTUBE_KANAL && <a href={YOUTUBE_KANAL} rel="noopener" className="gz-folgen-youtube"><KanalSymbol kanal="youtube" />YouTube</a>}
      {newsletter && <a href="#newsletter" className="gz-folgen-newsletter"><KanalSymbol kanal="newsletter" />Newsletter</a>}
      <a href={feedPfad(sprache)} type="application/rss+xml" className="gz-folgen-rss"><KanalSymbol kanal="rss" />RSS</a>
    </nav>
  );
}
