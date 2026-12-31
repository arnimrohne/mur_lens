import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import { schlankeDossiers, schlankesThema } from '@/lib/zeitung/schlank';

import { ThemaAnsicht } from '@/components/zeitung/thema-ansicht';
import { ladeDossiers, ladeThema, ladeZeitung } from '@/lib/zeitung/lade-daten';
import { meldungText } from '@/lib/zeitung/sprache';
import { alsSkriptJson, artikelDaten } from '@/lib/zeitung/strukturierte-daten';
import { themaPfad } from '@/lib/zeitung/teilen';
import { TEXTE } from '@/lib/zeitung/texte';
import type { Sprache } from '@/lib/zeitung/types';
import { neuesteThemen, verwandteThemen } from '@/lib/zeitung/verwandt';
import { vorschauPfad } from '@/lib/zeitung/vorschau';

import { sprachMetadaten, SprachRahmen } from './gemeinsam';

const MAX_BESCHREIBUNG = 200;

export async function themaMetadaten(id: string, sprache: Sprache): Promise<Metadata> {
  const thema = await ladeThema(await ladeZeitung(), decodeURIComponent(id));
  if (!thema) return { title: 'Gazet Morisyen', robots: { index: false } };
  const neueste = thema.updates[0];
  const titel = meldungText(neueste, 'titel', sprache);
  return sprachMetadaten({
    sprache,
    pfad: themaPfad(thema.id),
    titel,
    beschreibung: meldungText(neueste, 'text', sprache).replace(/\s+/g, ' ').slice(0, MAX_BESCHREIBUNG),
    bild: vorschauPfad('thema', thema.id, sprache),
    art: 'article',
    erstellt: thema.erstellt,
    geaendert: thema.aktualisiert,
    rubrik: TEXTE[sprache].rubriken[thema.rubrik].lang,
  });
}

export async function ThemaSeite({ id, sprache }: { id: string; sprache: Sprache }) {
  const [daten, dossiers] = await Promise.all([ladeZeitung(), ladeDossiers()]);
  const thema = await ladeThema(daten, decodeURIComponent(id));
  if (!thema) notFound();
  const verwandt = verwandteThemen(daten, thema, dossiers, sprache);
  const neueste = neuesteThemen(daten, [thema.id, ...verwandt.map((t) => t.id)], sprache);
  return (
    <SprachRahmen sprache={sprache}>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: alsSkriptJson(artikelDaten(thema, sprache)) }} />
      <ThemaAnsicht thema={schlankesThema(thema, sprache)} stand={daten.stand} dossiers={schlankeDossiers(dossiers)} verwandt={verwandt} neueste={neueste} />
    </SprachRahmen>
  );
}
