import { GrafikBalken } from './grafik-balken';
import { fehltUebersetzung, meldungText, meldungZeit } from '@/lib/zeitung/sprache';
import type { OberflaechenTexte } from '@/lib/zeitung/texte';
import type { Meldung, Sprache } from '@/lib/zeitung/types';

interface MeldungFolieProps {
  meldung: Meldung;
  sprache: Sprache;
  texte: OberflaechenTexte;
  /** Hinweis neben dem Datum, z. B. „Neu“ oder „Älterer Stand“. */
  marke?: { text: string; art: 'neu' | 'aktualisiert' | 'alt' };
  /** Kennzeichnung als (ehemaliges) Top-Thema. */
  topMarke?: string;
  /** Auf der Themenseite ist die Schlagzeile die Hauptüberschrift der Seite (h1). */
  hauptTitel?: boolean;
  /** Schlagzeile verlinkt auf die Themenseite (Startseite). */
  href?: string;
  /** Ort vor dem Datum, z. B. „Port-Louis“. */
  ort?: string;
}

export function MeldungFolie({ meldung, sprache, texte, marke, topMarke, hauptTitel = false, href, ort }: MeldungFolieProps) {
  const Titel = hauptTitel ? 'h1' : 'h3';
  const titel = meldungText(meldung, 'titel', sprache);
  const absaetze = meldungText(meldung, 'text', sprache)
    .split(/\n\s*\n/)
    .map((absatz) => absatz.trim())
    .filter(Boolean);

  return (
    <div className={`gz-folie${marke?.art === 'alt' ? ' gz-folie-alt' : ''}`}>
      <div className="gz-stempel">
        {topMarke && <span className="gz-marke gz-marke-top">{topMarke}</span>}
        {marke && <span className={`gz-marke gz-marke-${marke.art}`}>{marke.text}</span>}
        {ort && <span className="gz-stempel-ort">{ort}</span>}
        <time dateTime={meldung.zeit}>{meldungZeit(meldung, sprache)}</time>
        {fehltUebersetzung(meldung, sprache) && (
          <span className="gz-marke gz-marke-alt">{texte.nurDeutsch}</span>
        )}
      </div>
      <Titel className="gz-folie-titel">{href ? <a href={href}>{titel}</a> : titel}</Titel>
      {absaetze.map((absatz) => (
        <p key={absatz}>{absatz}</p>
      ))}
      {meldung.grafik && <GrafikBalken grafik={meldung.grafik} sprache={sprache} />}
      {meldung.quellen.length > 0 && (
        <div className="gz-meta">
          <span>{texte.quellen}</span>
          {meldung.quellen.map((quelle) => (
            <a key={quelle.url} href={quelle.url} target="_blank" rel="noopener noreferrer">
              {quelle.name}
            </a>
          ))}
        </div>
      )}
    </div>
  );
}
