import { VideoFlaeche } from './dossier-video';
import { YOUTUBE_PLAYLISTS } from '@/lib/zeitung/seite';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Sendung, Sprache } from '@/lib/zeitung/types';

const TITEL: Record<Sprache, string> = {
  de: 'Die aktuelle Sendung',
  fr: 'Le dernier journal vidéo',
  en: 'The latest news programme',
};
const UNTER: Record<Sprache, string> = {
  de: 'Nachrichten aus Mauritius im Video – neu am Mittwoch und Freitag',
  fr: 'L’actualité de Maurice en vidéo – chaque mercredi et vendredi',
  en: 'News from Mauritius on video – new every Wednesday and Friday',
};
const ALLE: Record<Sprache, string> = { de: 'Alle Sendungen', fr: 'Tous les journaux', en: 'All programmes' };
const LOCALE: Record<Sprache, string> = { de: 'de-DE', fr: 'fr-FR', en: 'en-GB' };

function sendeDatum(datum: string, sprache: Sprache): string {
  // Mittag auf Mauritius: auf jedem Server und Gerät derselbe Kalendertag.
  return new Intl.DateTimeFormat(LOCALE[sprache], {
    weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Indian/Mauritius',
  }).format(new Date(`${datum}T12:00:00+04:00`));
}

/** Neueste Nachrichtensendung zum direkten Abspielen (Zwei-Klick-Player wie bei den Lernvideos). */
export function AktuelleSendung({ sendung, sprache, texte }: { sendung?: Sendung; sprache: Sprache; texte: OberflaechenTexte }) {
  if (!sendung) return null;
  const datum = sendeDatum(sendung.datum, sprache);
  const titel = sendung.titel[sprache] ?? `${TITEL[sprache]} · ${datum}`;
  return (
    <section className="gz-sendung" aria-labelledby="h-sendung">
      <div className="gz-erklaer-kopf">
        <h2 id="h-sendung" className="gz-abschnitt-titel">{TITEL[sprache]}</h2>
        <span className="gz-erklaer-unter">{UNTER[sprache]}</span>
      </div>
      <div className="gz-sendung-player">
        <VideoFlaeche video={sendung.video} sprache={sprache} texte={texte} titel={titel} />
      </div>
      <p className="gz-sendung-zeile">
        <time dateTime={sendung.datum}>{datum}</time>
        <a href={YOUTUBE_PLAYLISTS[sprache]} target="_blank" rel="noopener noreferrer">{ALLE[sprache]} →</a>
      </p>
    </section>
  );
}
