import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';
import { ZustimmungLink } from './analyse';
import { YOUTUBE_KANAL } from '@/lib/zeitung/seite';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';

interface FussLinksProps {
  sprache?: Sprache;
  texte: OberflaechenTexte;
  newsletter?: boolean;
}

/** YouTube-Symbol (rotes Abspielfeld) nach den Markenrichtlinien, nur als Link zum eigenen Kanal. */
export function YouTubeSymbol() {
  return (
    <svg className="gz-yt-symbol" viewBox="0 0 28 20" width="28" height="20" aria-hidden="true">
      <rect width="28" height="20" rx="5" fill="#FF0000" />
      <path d="M11 5.5v9l8-4.5z" fill="#FFFFFF" />
    </svg>
  );
}

const SO_ARBEITEN_WIR: Record<Sprache, string> = { de: 'So arbeiten wir', fr: 'Notre méthode', en: 'How we work' };

/** Fußzeilen-Links: Impressum, Datenschutz, Nutzungsbedingungen, YouTube-Kanal, Newsletter. */
export function FussLinks({ texte, newsletter = false, sprache = 'de' }: FussLinksProps) {
  return (
    <p className="gz-fuss-links">
      <a href={mitSprache('/so-arbeiten-wir', sprache)}>{SO_ARBEITEN_WIR[sprache]}</a>
      <a href="/impressum">{texte.impressum}</a>
      <a href="/datenschutz">{texte.datenschutz}</a>
      <a href="/nutzungsbedingungen">{texte.nutzungsbedingungen}</a>
      <ZustimmungLink text={texte.analyseEinstellungen} />
      {newsletter && <a href={mitSprache('/newsletter', sprache)}>Newsletter</a>}
      {YOUTUBE_KANAL && (
        <a className="gz-yt-link" href={YOUTUBE_KANAL} rel="noopener">
          <YouTubeSymbol />
          {texte.youtube}
        </a>
      )}
    </p>
  );
}
