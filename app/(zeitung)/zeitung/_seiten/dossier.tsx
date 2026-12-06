import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import { schlankeDossiers } from '@/lib/zeitung/schlank';

import { DossierAnsicht, DossierUebersicht } from '@/components/zeitung/dossier-ansicht';
import { dossierPfad, DOSSIERS_PFAD, findeDossier, themenZuDossier } from '@/lib/zeitung/dossiers';
import { ladeDossiers, ladeZeitung } from '@/lib/zeitung/lade-daten';
import { alsSkriptJson, dossierDaten } from '@/lib/zeitung/strukturierte-daten';
import { TEXTE } from '@/lib/zeitung/texte';
import type { Sprache } from '@/lib/zeitung/types';
import { vorschauPfad } from '@/lib/zeitung/vorschau';

import { sprachMetadaten, SprachRahmen } from './gemeinsam';

export async function dossierMetadaten(id: string, sprache: Sprache): Promise<Metadata> {
  const dossier = findeDossier(await ladeDossiers(), decodeURIComponent(id));
  if (!dossier) return { title: 'Dossier', robots: { index: false } };
  const titel = dossier.titel[sprache] || dossier.titel.de;
  return sprachMetadaten({
    sprache,
    pfad: dossierPfad(dossier.id),
    titel,
    beschreibung: (dossier.kurz[sprache] || dossier.kurz.de).slice(0, 200),
    bild: vorschauPfad('dossier', dossier.id, sprache),
    art: 'article',
    geaendert: dossier.stand,
    rubrik: TEXTE[sprache].rubriken[dossier.rubrik].lang,
  });
}

export async function DossierSeite({ id, sprache }: { id: string; sprache: Sprache }) {
  const [daten, dossiers] = await Promise.all([ladeZeitung(), ladeDossiers()]);
  const dossier = findeDossier(dossiers, decodeURIComponent(id));
  if (!dossier) notFound();
  return (
    <SprachRahmen sprache={sprache}>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: alsSkriptJson(dossierDaten(dossier, sprache)) }} />
      <DossierAnsicht dossier={dossier} themen={themenZuDossier(daten, dossier)} stand={daten.stand} />
    </SprachRahmen>
  );
}

export function dossiersMetadaten(sprache: Sprache): Metadata {
  return sprachMetadaten({
    sprache,
    pfad: DOSSIERS_PFAD,
    titel: TEXTE[sprache].dossiers,
    beschreibung: TEXTE[sprache].dossiersUntertitel,
    bild: vorschauPfad('seite', 'start', sprache),
  });
}

export async function DossiersSeite({ sprache }: { sprache: Sprache }) {
  const [daten, dossiers] = await Promise.all([ladeZeitung(), ladeDossiers()]);
  const sortiert = [...dossiers].sort((a, b) =>
    (a.titel[sprache] || a.titel.de).localeCompare(b.titel[sprache] || b.titel.de, sprache),
  );
  return (
    <SprachRahmen sprache={sprache}>
      <DossierUebersicht dossiers={schlankeDossiers(sortiert)} stand={daten.stand} />
    </SprachRahmen>
  );
}
