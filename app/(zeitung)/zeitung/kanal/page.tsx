import type { Metadata } from 'next';

import { KopierenKnopf } from '@/components/zeitung/kopieren-knopf';
import { kanalBeitrag } from '@/lib/zeitung/kanal';
import { ladeZeitung } from '@/lib/zeitung/lade-daten';
import { SEITEN_NAME, WHATSAPP_KANAL } from '@/lib/zeitung/seite';
import { istSprache } from '@/lib/zeitung/sprache';
import { heuteGesendet, telegramEinstellungen } from '@/lib/zeitung/telegram';
import { themaPfad } from '@/lib/zeitung/teilen';
import type { Sprache } from '@/lib/zeitung/types';

export const dynamic = 'force-dynamic';

export const metadata: Metadata = {
  title: 'WhatsApp-Kanal',
  robots: { index: false, follow: false },
};

const TELEGRAM_STATUS: Record<string, string> = {
  gesendet: 'Der Beitrag ist im Telegram-Kanal.',
  heute_schon: 'Heute wurde schon ein Beitrag gesendet.',
  keine_themen: 'Gerade keine Meldungen – nichts gesendet.',
  nicht_eingerichtet: 'Telegram ist noch nicht eingerichtet.',
  fehler: 'Senden fehlgeschlagen – meist fehlt dem Bot das Admin-Recht im Kanal oder TELEGRAM_KANAL stimmt nicht.',
};

/** Häufige Antworten von Telegram mit dem passenden Hinweis. */
const TELEGRAM_HILFE: [RegExp, string][] = [
  [/chat not found/i, ' – TELEGRAM_KANAL prüfen: genau @gazetmorisyn, mit @, ohne t.me-Link.'],
  [/not enough rights|administrator|need administrator/i, ' – den Bot im Kanal als Administrator mit „Nachrichten senden“ eintragen.'],
  [/bot is not a member|kicked/i, ' – den Bot dem Kanal als Administrator hinzufügen.'],
  [/unauthorized|not found/i, ' – TELEGRAM_BOT_TOKEN prüfen (beim BotFather neu kopieren).'],
  [/fetch failed|timeout/i, ' – Telegram war nicht erreichbar, später erneut versuchen.'],
];

const SPRACHNAMEN: Record<Sprache, string> = { de: 'Deutsch', fr: 'Französisch', en: 'Englisch' };

/** Interne Seite (Passwort wie /statistik): fertiger Beitrag für den WhatsApp-Kanal zum Kopieren. */
export default async function Kanal({ searchParams }: { searchParams: Promise<{ sprache?: string; telegram?: string; meldung?: string }> }) {
  const { sprache: gewaehlt, telegram, meldung } = await searchParams;
  const sprache: Sprache = istSprache(gewaehlt) ? gewaehlt : 'de';
  const daten = await ladeZeitung();
  const { text, themen } = kanalBeitrag(daten, sprache, Date.now());
  const telegramBereit = telegramEinstellungen() !== null;
  const schonGesendet = telegramBereit && (await heuteGesendet().catch(() => false));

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
        <h2>Telegram</h2>
        {telegram && (
          <p className="gz-statistik-hinweis" role="status">
            {TELEGRAM_STATUS[telegram] ?? telegram}
            {meldung && <><br />Antwort von Telegram: <code>{meldung.slice(0, 200)}</code>{TELEGRAM_HILFE.find(([m]) => m.test(meldung))?.[1]}</>}
          </p>
        )}
        {!telegramBereit ? (
          <p className="gz-statistik-leer">Noch nicht eingerichtet (TELEGRAM_BOT_TOKEN und TELEGRAM_KANAL in Vercel).</p>
        ) : (
          <>
            <p className="gz-statistik-hinweis">
              Der deutsche Beitrag geht jeden Morgen zwischen 07 und 08 Uhr Mauritius-Zeit (04–05 Uhr in Deutschland) automatisch in den Kanal.
              {schonGesendet ? ' Heute ist er schon gesendet.' : ' Heute ist er noch nicht gesendet.'}
            </p>
            {!schonGesendet && (
              <form method="post" action="kanal/telegram" className="gz-kanal-knopf">
                <button type="submit">Jetzt an Telegram senden</button>
              </form>
            )}
          </>
        )}
      </section>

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
