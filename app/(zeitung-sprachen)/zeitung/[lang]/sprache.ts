import { notFound } from 'next/navigation';

import { PRAEFIX_SPRACHEN } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';

/** Sprache aus dem Pfad (/fr, /en); alles andere gibt es nicht. */
export function sprachePruefen(lang: string): Sprache {
  if (!(PRAEFIX_SPRACHEN as readonly string[]).includes(lang)) notFound();
  return lang as Sprache;
}

export function sprachParameter(): { lang: string }[] {
  return PRAEFIX_SPRACHEN.map((lang) => ({ lang }));
}
