import { YouTubeSymbol } from './fuss-links';
import { YOUTUBE_PLAYLISTS } from '@/lib/zeitung/seite';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Sprache } from '@/lib/zeitung/types';

interface VideoAbschnittProps {
  sprache: Sprache;
  texte: OberflaechenTexte;
}

/** Hinweis auf die eigene Nachrichtensendung. Fremde Videos zeigen wir hier bewusst nicht. */
export function VideoAbschnitt({ sprache, texte }: VideoAbschnittProps) {
  const playlist = YOUTUBE_PLAYLISTS[sprache];
  if (!playlist) return null;

  return (
    <section className="gz-videos" id="videos" aria-labelledby="h-videos">
      <div className="gz-rubrik-kopf">
        <h2 id="h-videos">{texte.videos}</h2>
        <span className="gz-anzahl">{texte.videosHinweis}</span>
      </div>
      <a className="gz-sendung-abo" href={playlist} target="_blank" rel="noopener noreferrer">
        <YouTubeSymbol />
        <span>
          <strong>{texte.sendungAbo}</strong>
          <small>{texte.sendungAboHinweis}</small>
        </span>
        <span className="gz-sendung-abo-pfeil" aria-hidden="true">→</span>
      </a>
    </section>
  );
}
