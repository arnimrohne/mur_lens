'use client';

import Image from 'next/image';
import { useState } from 'react';

import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { DossierVideo, Sprache } from '@/lib/zeitung/types';

const REIHENFOLGE: Sprache[] = ['de', 'en', 'fr'];

interface VideoProps {
  video: DossierVideo;
  sprache: Sprache;
  texte: OberflaechenTexte;
}

/**
 * Player mit Zwei-Klick-Lösung: zuerst nur das eigene Vorschaubild, YouTube (youtube-nocookie.com) wird erst nach
 * dem Klick auf „Abspielen“ geladen. Gibt es das Video nicht in der gewählten Sprache, läuft eine andere Fassung.
 */
export function VideoFlaeche({ video, sprache, texte, titel, hochformat = false }: VideoProps & { titel: string; hochformat?: boolean }) {
  const [laeuft, setLaeuft] = useState<string | null>(null);
  const eigene = video.youtube[sprache];
  const id = eigene ?? REIHENFOLGE.map((s) => video.youtube[s]).find(Boolean);
  if (!id) return null;
  const vorschau = (eigene ? video.vorschau[sprache] : undefined) ?? REIHENFOLGE.map((s) => video.vorschau[s]).find(Boolean);
  const abspielen = laeuft === id;

  return (
    <>
      <div className={`gz-dossier-video-flaeche${hochformat ? ' gz-dossier-video-hoch' : ''}`}>
        {abspielen ? (
          <iframe
            src={`https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0&hl=${sprache}&cc_lang_pref=${sprache}`}
            title={titel}
            allow="autoplay; encrypted-media; picture-in-picture; fullscreen"
            allowFullScreen
            referrerPolicy="strict-origin-when-cross-origin"
          />
        ) : (
          <button type="button" className="gz-dossier-video-start" onClick={() => setLaeuft(id)} aria-label={`${texte.dossierVideoStart}: ${titel}`}>
            {vorschau && <Image src={vorschau} alt="" fill sizes={hochformat ? '320px' : '(max-width: 800px) 100vw, 760px'} />}
            <span className="gz-dossier-video-play" aria-hidden="true" />
            <span className="gz-dossier-video-label" aria-hidden="true">{texte.dossierVideoStart}</span>
          </button>
        )}
      </div>
      <p className="gz-dossier-video-hinweis">
        {!eigene && <strong>{texte.dossierVideoAndereSprache}. </strong>}
        {texte.dossierVideoHinweis} <a href="/datenschutz#youtube">{texte.dossierVideoDatenschutz}</a>
      </p>
    </>
  );
}

/** Lernvideo im Dossier, in der gewählten Sprache. */
export function DossierVideoBlock({ video, sprache, texte }: VideoProps) {
  if (!Object.values(video.youtube).some(Boolean)) return null;
  return (
    <section id="video" className="gz-dossier-abschnitt gz-dossier-video" aria-labelledby="h-dossier-video">
      <h2 id="h-dossier-video">{texte.dossierVideo}</h2>
      <VideoFlaeche video={video} sprache={sprache} texte={texte} titel={texte.dossierVideo} />
    </section>
  );
}

/** Kurzvideo (Short, Hochformat) im Dossier, zusätzlich zum Lernvideo. */
export function DossierKurzvideoBlock({ video, sprache, texte }: VideoProps) {
  if (!Object.values(video.youtube).some(Boolean)) return null;
  return (
    <section id="kurzvideo" className="gz-dossier-abschnitt gz-dossier-video gz-dossier-kurzvideo" aria-labelledby="h-dossier-kurzvideo">
      <h2 id="h-dossier-kurzvideo">{texte.feiertagVideo}</h2>
      <VideoFlaeche video={video} sprache={sprache} texte={texte} titel={texte.feiertagVideo} hochformat />
    </section>
  );
}

/** Short-Video im Eintrag eines Feiertags (Hochformat). */
export function FeiertagVideo({ video, sprache, texte, name }: VideoProps & { name: string }) {
  if (!Object.values(video.youtube).some(Boolean)) return null;
  return (
    <div className="gz-feiertag-video">
      <VideoFlaeche video={video} sprache={sprache} texte={texte} titel={`${texte.feiertagVideo}: ${name}`} hochformat />
    </div>
  );
}
