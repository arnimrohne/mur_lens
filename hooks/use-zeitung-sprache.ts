'use client';

import { useCallback, useContext, useEffect, useState } from 'react';

import { SeitenSpracheKontext } from '@/components/zeitung/seiten-sprache';
import { mitSprache, pfadInSprache } from '@/lib/zeitung/sprach-pfade';
import { istSprache, spracheAusBrowser } from '@/lib/zeitung/sprache';
import type { Sprache } from '@/lib/zeitung/types';

const SPEICHER_SCHLUESSEL = 'gazet-sprache';

/** Ausdrücklich gewählte Sprache (Sprachumschalter), falls gespeichert. */
export function gespeicherteSprache(): Sprache | undefined {
  try {
    const wert = window.localStorage.getItem(SPEICHER_SCHLUESSEL);
    return istSprache(wert) ? wert : undefined;
  } catch {
    // Speicher gesperrt (z. B. privater Modus): Browsersprache verwenden.
    return undefined;
  }
}

function speichere(sprache: Sprache): void {
  try {
    window.localStorage.setItem(SPEICHER_SCHLUESSEL, sprache);
  } catch {
    // Ohne Speicher gilt die Wahl nur bis zum Neuladen.
  }
}

/** Bevorzugte Sprache des Besuchers: eigene Wahl, sonst Browsersprache. */
export function bevorzugteSprache(): Sprache {
  const browser = navigator.languages?.length ? navigator.languages : [navigator.language];
  return gespeicherteSprache() ?? spracheAusBrowser(browser);
}

/**
 * Sprache der Zeitung.
 * - Auf Seiten mit Sprach-Adresse (/, /fr, /en …) bestimmt die Adresse die Sprache; ein Wechsel speichert die Wahl
 *   und öffnet dieselbe Seite unter der Adresse der neuen Sprache.
 * - Auf den übrigen Seiten: eigene Wahl, sonst Browsersprache (der Server rendert Deutsch).
 */
export function useZeitungSprache(): [Sprache, (sprache: Sprache) => void] {
  const ausAdresse = useContext(SeitenSpracheKontext);
  const [erkannt, setzeErkannt] = useState<Sprache>('de');
  const sprache = ausAdresse ?? erkannt;

  useEffect(() => {
    if (!ausAdresse) setzeErkannt(bevorzugteSprache());
  }, [ausAdresse]);

  useEffect(() => {
    document.documentElement.lang = sprache;
  }, [sprache]);

  const waehle = useCallback(
    (neu: Sprache) => {
      speichere(neu);
      if (ausAdresse) {
        if (neu !== ausAdresse) {
          const { pathname, search, hash } = window.location;
          window.location.assign(pfadInSprache(pathname, neu) + search + hash);
        }
      } else {
        setzeErkannt(neu);
      }
    },
    [ausAdresse],
  );

  return [sprache, waehle];
}

/** Interne Links in der Sprache der Seite (z. B. '/thema/x' → '/fr/thema/x'). */
export function useSprachLink(): (pfad: string) => string {
  const [sprache] = useZeitungSprache();
  return useCallback((pfad: string) => mitSprache(pfad, sprache), [sprache]);
}
