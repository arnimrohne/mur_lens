import type { Metadata } from 'next';
import { schlankeDaten, schlankeDossiers } from '@/lib/zeitung/schlank';

import { ZeitungAnsicht } from '@/components/zeitung/zeitung-ansicht';
import { newsletterBereit } from '@/lib/newsletter/konfiguration';
import { ladeDossiers, ladeSendung, ladeZeitung } from '@/lib/zeitung/lade-daten';
import { ladeWetter } from '@/lib/zeitung/lade-wetter';
import { SEITEN_BESCHREIBUNGEN, SEITEN_TITEL } from '@/lib/zeitung/seite';
import { alsSkriptJson, strukturierteDaten } from '@/lib/zeitung/strukturierte-daten';
import type { Sprache } from '@/lib/zeitung/types';
import { vorschauPfad } from '@/lib/zeitung/vorschau';

import { sprachMetadaten, SprachRahmen } from './gemeinsam';

export function startMetadaten(sprache: Sprache): Metadata {
  return sprachMetadaten({
    sprache,
    pfad: '/',
    titel: SEITEN_TITEL[sprache],
    absolut: true,
    beschreibung: SEITEN_BESCHREIBUNGEN[sprache],
    bild: vorschauPfad('seite', 'start', sprache),
  });
}

export async function StartSeite({ sprache }: { sprache: Sprache }) {
  const [daten, wetter, dossiers, sendung] = await Promise.all([ladeZeitung(), ladeWetter(), ladeDossiers(), ladeSendung()]);
  const jsonLd = strukturierteDaten(daten, Date.parse(daten.stand) || Date.now(), sprache);
  return (
    <SprachRahmen sprache={sprache} startseite>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: alsSkriptJson(jsonLd) }} />
      <ZeitungAnsicht daten={schlankeDaten(daten, sprache)} wetter={wetter} newsletterBereit={newsletterBereit()} dossiers={schlankeDossiers(dossiers)} sendung={sendung} />
    </SprachRahmen>
  );
}
