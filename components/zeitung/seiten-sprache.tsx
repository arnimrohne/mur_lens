'use client';

import { createContext } from 'react';

import type { Sprache } from '@/lib/zeitung/types';

/**
 * Sprache, die die Adresse festlegt (/, /fr, /en). Seiten ohne Sprach-Adresse (Impressum, Newsletter-Bestätigung …)
 * stellen keinen Kontext bereit; dort gilt weiter die gespeicherte Wahl bzw. die Browsersprache.
 */
export const SeitenSpracheKontext = createContext<Sprache | null>(null);

export function SeitenSprache({ sprache, children }: { sprache: Sprache; children: React.ReactNode }) {
  return <SeitenSpracheKontext.Provider value={sprache}>{children}</SeitenSpracheKontext.Provider>;
}
