'use client';

import { useState } from 'react';

/** Kopiert einen Text in die Zwischenablage (mit Rückfall auf Markieren im Textfeld). */
export function KopierenKnopf({ text, feldId }: { text: string; feldId: string }) {
  const [status, setStatus] = useState<'' | 'ok' | 'fehler'>('');
  async function kopieren() {
    try {
      await navigator.clipboard.writeText(text);
      setStatus('ok');
    } catch {
      const feld = document.getElementById(feldId) as HTMLTextAreaElement | null;
      feld?.select();
      setStatus(document.execCommand?.('copy') ? 'ok' : 'fehler');
    }
  }
  return (
    <p className="gz-kanal-knopf">
      <button type="button" onClick={kopieren}>Text kopieren</button>
      <span role="status">
        {status === 'ok' ? 'Kopiert – jetzt im Kanal einfügen.' : status === 'fehler' ? 'Bitte Text markieren und kopieren.' : ''}
      </span>
    </p>
  );
}
