'use client';

import { useState } from 'react';

import { themaUrl } from '@/lib/zeitung/teilen';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Sprache } from '@/lib/zeitung/types';

const KOPIEREN: Record<Sprache, string> = { de: 'Link kopieren', fr: 'Copier le lien', en: 'Copy link' };
const ANZEIGE_MS = 2500;

/** Direkte Knöpfe zum Teilen: einfache Links, vor dem Klick gehen keine Daten an WhatsApp oder Facebook. */
export function TeilenLeiste({ themaId, titel, sprache, texte }: { themaId: string; titel: string; sprache: Sprache; texte: OberflaechenTexte }) {
  const [zustand, setzeZustand] = useState<'bereit' | 'kopiert' | 'fehler'>('bereit');
  const url = themaUrl(themaId, sprache);

  async function kopieren() {
    try {
      await navigator.clipboard.writeText(url);
      setzeZustand('kopiert');
    } catch {
      setzeZustand('fehler');
    }
    window.setTimeout(() => setzeZustand('bereit'), ANZEIGE_MS);
  }

  return (
    <div className="gz-teilen-leiste" role="group" aria-label={texte.teilen}>
      <span aria-hidden="true">{texte.teilen}</span>
      <a href={`https://wa.me/?text=${encodeURIComponent(`${titel}\n${url}`)}`} target="_blank" rel="noopener noreferrer">WhatsApp</a>
      <a href={`https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(url)}`} target="_blank" rel="noopener noreferrer">Facebook</a>
      <button type="button" onClick={kopieren} aria-live="polite">
        {zustand === 'kopiert' ? texte.linkKopiert : zustand === 'fehler' ? texte.linkFehler : KOPIEREN[sprache]}
      </button>
    </div>
  );
}
