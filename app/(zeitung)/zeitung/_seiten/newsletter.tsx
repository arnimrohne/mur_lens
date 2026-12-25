import type { Metadata } from 'next';

import { NewsletterSeite } from '@/components/newsletter/newsletter-seite';
import { newsletterBereit } from '@/lib/newsletter/konfiguration';
import { NEWSLETTER_BESCHREIBUNG } from '@/lib/zeitung/seite';
import type { Sprache } from '@/lib/zeitung/types';
import { vorschauPfad } from '@/lib/zeitung/vorschau';

import { sprachMetadaten, SprachRahmen } from './gemeinsam';

export function newsletterMetadaten(sprache: Sprache): Metadata {
  return sprachMetadaten({
    sprache,
    pfad: '/newsletter',
    titel: 'Newsletter',
    beschreibung: NEWSLETTER_BESCHREIBUNG[sprache],
    bild: vorschauPfad('seite', 'start', sprache),
  });
}

export function NewsletterAnmeldeSeite({ sprache }: { sprache: Sprache }) {
  return (
    <SprachRahmen sprache={sprache}>
      <NewsletterSeite art="anmelden" bereit={newsletterBereit()} />
    </SprachRahmen>
  );
}
