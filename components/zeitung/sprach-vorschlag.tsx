'use client';

import { useContext, useEffect, useState } from 'react';

import { bevorzugteSprache, gespeicherteSprache } from '@/hooks/use-zeitung-sprache';
import { pfadInSprache } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';

import { SeitenSpracheKontext } from './seiten-sprache';

const AUS_SCHLUESSEL = 'gazet-sprachvorschlag-aus';

const TEXT: Record<Sprache, { frage: string; ja: string; nein: string }> = {
  de: { frage: 'Diese Seite gibt es auch auf Deutsch.', ja: 'Auf Deutsch lesen', nein: 'Schließen' },
  fr: { frage: 'Cette page existe aussi en français.', ja: 'Lire en français', nein: 'Fermer' },
  en: { frage: 'This page is also available in English.', ja: 'Read in English', nein: 'Close' },
};

function ziel(sprache: Sprache): string {
  const { pathname, search, hash } = window.location;
  return pfadInSprache(pathname, sprache) + search + hash;
}

/**
 * Passt die Sprache der Adresse nicht zur Sprache des Besuchers, schlägt ein kleiner Hinweis die passende Fassung vor.
 * Nur auf der Startseite und nur bei ausdrücklich gewählter Sprache wird direkt weitergeleitet. Suchmaschinen
 * (ohne gespeicherte Wahl) sehen so immer die Fassung ihrer Adresse.
 */
export function SprachVorschlag({ startseite = false }: { startseite?: boolean }) {
  const seite = useContext(SeitenSpracheKontext);
  const [vorschlag, setzeVorschlag] = useState<Sprache | null>(null);

  useEffect(() => {
    if (!seite) return;
    const gewaehlt = gespeicherteSprache();
    if (startseite && gewaehlt && gewaehlt !== seite) {
      window.location.replace(ziel(gewaehlt));
      return;
    }
    const bevorzugt = bevorzugteSprache();
    let aus = false;
    try {
      aus = window.sessionStorage.getItem(AUS_SCHLUESSEL) === '1';
    } catch {
      // ohne Speicher: Hinweis zeigen
    }
    if (bevorzugt !== seite && !aus) setzeVorschlag(bevorzugt);
  }, [seite, startseite]);

  if (!vorschlag) return null;
  const t = TEXT[vorschlag];
  const schliessen = () => {
    try {
      window.sessionStorage.setItem(AUS_SCHLUESSEL, '1');
    } catch {
      // egal
    }
    setzeVorschlag(null);
  };
  return (
    <div className="gz-sprachvorschlag" role="region" aria-label={t.frage} lang={vorschlag}>
      <span>{t.frage}</span>
      <a href={ziel(vorschlag)} hrefLang={vorschlag} onClick={() => {
        try {
          window.localStorage.setItem('gazet-sprache', vorschlag);
        } catch {
          // egal
        }
      }}>{t.ja}</a>
      <button type="button" onClick={schliessen} aria-label={t.nein}>×</button>
    </div>
  );
}
