import { readFile } from 'node:fs/promises';
import path from 'node:path';

import { ImageResponse } from 'next/og';

import { findeDossier } from '@/lib/zeitung/dossiers';
import { ladeDossiers, ladeZeitung } from '@/lib/zeitung/lade-daten';
import { SEITEN_BESCHREIBUNGEN, SEITEN_NAME } from '@/lib/zeitung/seite';
import { istSprache, meldungText } from '@/lib/zeitung/sprache';
import { findeThema } from '@/lib/zeitung/teilen';
import { TEXTE } from '@/lib/zeitung/texte';
import type { RubrikId, Sprache } from '@/lib/zeitung/types';

/**
 * Vorschaubild (1200×630) für Links in Messengern, sozialen Netzen und Google:
 *   /og/thema/<id>, /og/dossier/<id>, /og/seite/start
 * Navy wie die Sendung, Schlagzeile groß, Rubrik in ihrer Farbe, Flaggenlinie unten.
 */
export const revalidate = 600;
export const runtime = 'nodejs';

const BREITE = 1200;
const HOEHE = 630;
const NAVY = '#0d203e';
const HELL = '#c4d2e6';
const MINT = '#35c9a5';
const FLAGGE = ['#c8323c', '#1f4fa3', '#e0a800', '#1f8a4c'];
const RUBRIK_FARBE: Record<RubrikId, string> = {
  politik: '#e0525b',
  wirtschaft: '#6f9bea',
  soziales: '#e0a800',
  umwelt: '#35c9a5',
  justiz: '#b9a7f0',
  sport: '#f08a4b',
  alltag: '#f0c35a',
};

const WURZEL = process.cwd();
let schriften: Promise<{ titel: Buffer; mono: Buffer; logo: string }> | null = null;
function lade() {
  schriften ??= Promise.all([
    readFile(path.join(WURZEL, 'lib/zeitung/schriften/BricolageGrotesque-Bold.ttf')),
    readFile(path.join(WURZEL, 'lib/zeitung/schriften/IBMPlexMono-Medium.ttf')),
    readFile(path.join(WURZEL, 'public/icons/gazet-logo-weiss.png')),
  ]).then(([titel, mono, logo]) => ({ titel, mono, logo: `data:image/png;base64,${logo.toString('base64')}` }));
  return schriften;
}

const LOCALE: Record<Sprache, string> = { de: 'de-DE', fr: 'fr-FR', en: 'en-GB' };
const START_MARKE: Record<Sprache, string> = { de: 'NACHRICHTEN AUS MAURITIUS', fr: "L'ACTUALITÉ DE MAURICE", en: 'NEWS FROM MAURITIUS' };
const STAND: Record<Sprache, string> = { de: 'Stand', fr: 'Mis à jour le', en: 'Updated' };

function datum(iso: string, sprache: Sprache): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '';
  return d.toLocaleDateString(LOCALE[sprache], { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Indian/Mauritius' });
}

/** Auf ganze Wörter kürzen, mit „…“. */
function kuerze(text: string, zeichen: number): string {
  if (text.length <= zeichen) return text;
  return text.slice(0, zeichen).replace(/[\s,;:–-]+\S*$/, '') + ' …';
}

interface Inhalt {
  marke: string;
  farbe: string;
  titel: string;
  unter: string;
  fuss: string;
}

async function inhalt(art: string, id: string, sprache: Sprache): Promise<Inhalt | null> {
  if (art === 'thema') {
    const thema = findeThema(await ladeZeitung(), id);
    if (!thema) return null;
    const u = thema.updates[0];
    return {
      marke: TEXTE[sprache].rubriken[thema.rubrik].lang.toUpperCase() + (thema.ort ? ` · ${thema.ort.toUpperCase()}` : ''),
      farbe: RUBRIK_FARBE[thema.rubrik],
      titel: meldungText(u, 'titel', sprache),
      unter: '',
      fuss: datum(thema.aktualisiert, sprache),
    };
  }
  if (art === 'dossier') {
    const dossier = findeDossier(await ladeDossiers(), id);
    if (!dossier) return null;
    return {
      marke: `DOSSIER · ${TEXTE[sprache].rubriken[dossier.rubrik].lang.toUpperCase()}`,
      farbe: RUBRIK_FARBE[dossier.rubrik],
      titel: dossier.titel[sprache] || dossier.titel.de,
      unter: (dossier.kurz[sprache] || dossier.kurz.de).split(/(?<=[.!?])\s/)[0] ?? '',
      fuss: `${STAND[sprache]} ${datum(dossier.stand, sprache)}`,
    };
  }
  if (art === 'seite') {
    return { marke: START_MARKE[sprache], farbe: MINT, titel: SEITEN_NAME, unter: SEITEN_BESCHREIBUNGEN[sprache], fuss: 'DE · FR · EN' };
  }
  return null;
}

export async function GET(anfrage: Request, { params }: { params: Promise<{ art: string; id: string }> }) {
  const { art, id } = await params;
  const s = new URL(anfrage.url).searchParams.get('s');
  const sprache: Sprache = istSprache(s) ? s : 'de';
  const daten = await inhalt(art, decodeURIComponent(id).replace(/\.png$/, ''), sprache);
  if (!daten) return new Response('Nicht gefunden', { status: 404 });
  const { titel, mono, logo } = await lade();
  const groesse = daten.titel.length > 90 ? 52 : daten.titel.length > 60 ? 60 : 70;

  return new ImageResponse(
    (
      <div style={{ width: BREITE, height: HOEHE, display: 'flex', flexDirection: 'column', background: `linear-gradient(160deg, #16305a 0%, ${NAVY} 60%, #081528 100%)`, padding: '56px 72px 0', color: '#fff' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 20 }}>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={logo} width={72} height={72} alt="" />
          <div style={{ display: 'flex', fontFamily: 'Bricolage', fontSize: 38, fontWeight: 700 }}>{SEITEN_NAME}</div>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', flexGrow: 1, justifyContent: 'center' }}>
          <div style={{ display: 'flex', fontFamily: 'Plex', fontSize: 24, letterSpacing: 3, color: daten.farbe, marginBottom: 18 }}>{daten.marke}</div>
          <div style={{ display: 'flex', borderLeft: `10px solid ${daten.farbe}`, paddingLeft: 28 }}>
            <div style={{ display: 'flex', fontFamily: 'Bricolage', fontSize: groesse, fontWeight: 700, lineHeight: 1.08 }}>{daten.titel}</div>
          </div>
          {daten.unter && (
            <div style={{ display: 'flex', fontFamily: 'Bricolage', fontSize: 28, color: HELL, marginTop: 22, paddingLeft: 38, lineHeight: 1.3 }}>{kuerze(daten.unter, 150)}</div>
          )}
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: 'Plex', fontSize: 24, color: HELL, paddingBottom: 30 }}>
          <span>{daten.fuss}</span>
          <span style={{ color: MINT }}>gazet.morisyen.de</span>
        </div>
        <div style={{ display: 'flex', height: 14, margin: '0 -72px' }}>
          {FLAGGE.map((f) => (
            <div key={f} style={{ flexGrow: 1, background: f }} />
          ))}
        </div>
      </div>
    ),
    {
      width: BREITE,
      height: HOEHE,
      fonts: [
        { name: 'Bricolage', data: titel, weight: 700, style: 'normal' },
        { name: 'Plex', data: mono, weight: 500, style: 'normal' },
      ],
      headers: { 'Cache-Control': 'public, max-age=600, s-maxage=600, stale-while-revalidate=86400' },
    },
  );
}
