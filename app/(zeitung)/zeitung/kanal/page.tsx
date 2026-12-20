import type { Metadata } from 'next';

import { KopierenKnopf } from '@/components/zeitung/kopieren-knopf';
import { kanalBeitrag } from '@/lib/zeitung/kanal';
import { ladeZeitung } from '@/lib/zeitung/lade-daten';
import { SEITEN_NAME, WHATSAPP_KANAL } from '@/lib/zeitung/seite';
import { istSprache } from '@/lib/zeitung/sprache';
import { themaPfad } from '@/lib/zeitung/teilen';
import type { Sprache } from '@/lib/zeitung/types';

export const dynamic = 'force-dynamic';

export const metadata: Metadata = {
  title: 'WhatsApp-Kanal',
  robots: { index: false, follow: false },
};

const SPRACHNAMEN: Record<Sprache, string> = { de: 'Deutsch', fr: 'Französisch', en: 'Englisch' };

/** Interne Seite (Passwort wie /statistik): fertiger Beitrag für den WhatsApp-Kanal zum Kopieren. */
export default async function Kanal({ searchParams }: { searchParams: Promise<{ sprache?: string }> }) {
  const gewaehlt = (await searchParams).sprache;
  const sprache: Sprache = istSprache(gewaehlt) ? gewaehlt : 'de';
  const daten = await ladeZeitung();
  const { text, themen } = kanalBeitrag(daten, sprache, Date.now());

  return (
    <main className="gz-rahmen gz-statistik gz-kanal">
      <p><a href="/">← {SEITEN_NAME}</a> · <a href="/statistik">Statistik</a></p>
      <h1>Beitrag für den WhatsApp-Kanal</h1>
      <p className="gz-statistik-hinweis">
        Aus den aktuellen Meldungen zusammengestellt (Top-Themen zuerst). Text kopieren, im Kanal einfügen und
        senden. Die Links tragen „?via=whatsapp“, damit die Statistik Leser aus dem Kanal erkennt.
      </p>

      <nav className="gz-statistik-zeitraum" aria-label="Sprache">
        {(['de', 'fr', 'en'] as const).map((s) => (
          <a key={s} href={`?sprache=${s}`} aria-current={s === sprache ? 'page' : undefined}>{SPRACHNAMEN[s]}</a>
        ))}
        {WHATSAPP_KANAL && <a className="gz-statistik-csv" href={WHATSAPP_KANAL} rel="noopener">Kanal öffnen</a>}
      </nav>

      <KopierenKnopf text={text} feldId="kanal-text" />
      <textarea id="kanal-text" className="gz-kanal-text" readOnly value={text} rows={Math.min(30, text.split('\n').length + 1)} />

      <section>
        <h2>Enthaltene Themen</h2>
        {themen.length === 0 ? (
          <p className="gz-statistik-leer">Gerade keine Meldungen.</p>
        ) : (
          <ol>
            {themen.map((t) => (
              <li key={t.id}><a href={themaPfad(t.id)}>{t.titel}</a></li>
            ))}
          </ol>
        )}
      </section>
    </main>
  );
}
