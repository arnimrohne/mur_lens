'use client';

import { useState } from 'react';

import type { Sprache } from '@/lib/zeitung/types';

const TEXT: Record<Sprache, { kopieren: string; fertig: string; fehler: string }> = {
  de: { kopieren: 'Text kopieren', fertig: 'Kopiert', fehler: 'Bitte Text markieren und kopieren' },
  fr: { kopieren: 'Copier le texte', fertig: 'Copié', fehler: 'Veuillez sélectionner et copier le texte' },
  en: { kopieren: 'Copy text', fertig: 'Copied', fehler: 'Please select and copy the text' },
};

/** Fertiger Text zum Übernehmen, mit Kopierknopf. */
export function TextBlock({ text, sprache }: { text: string; sprache: Sprache }) {
  const [zustand, setzeZustand] = useState<'bereit' | 'fertig' | 'fehler'>('bereit');
  const t = TEXT[sprache];

  async function kopieren() {
    try {
      await navigator.clipboard.writeText(text);
      setzeZustand('fertig');
    } catch {
      setzeZustand('fehler');
    }
    window.setTimeout(() => setzeZustand('bereit'), 2500);
  }

  return (
    <div className="gz-textblock">
      <p>{text}</p>
      <button type="button" className="gz-textknopf" onClick={kopieren} aria-live="polite">
        {zustand === 'bereit' ? t.kopieren : t[zustand]}
      </button>
    </div>
  );
}
