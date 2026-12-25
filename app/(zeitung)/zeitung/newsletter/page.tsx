import { newsletterMetadaten, NewsletterAnmeldeSeite } from '../_seiten/newsletter';

export const metadata = newsletterMetadaten('de');

export const dynamic = 'force-dynamic';

export default function NewsletterAnmeldung() {
  return <NewsletterAnmeldeSeite sprache="de" />;
}
