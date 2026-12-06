import Link from 'next/link';

import { SEITEN_NAME } from '@/lib/zeitung/seite';

/** 404-Seite der Zeitung, dreisprachig (die Sprache der fehlenden Adresse ist hier nicht bekannt). */
export function NichtGefunden() {
  return (
    <main className="gz-rahmen gz-nicht-gefunden">
      <p className="gz-abschnitt-titel">404</p>
      <h1>Seite nicht gefunden</h1>
      <p lang="fr">Page introuvable · <span lang="en">Page not found</span></p>
      <p>
        <Link href="/">{SEITEN_NAME} – Startseite</Link> · <Link href="/fr" lang="fr">Accueil</Link> · <Link href="/en" lang="en">Home</Link>
      </p>
    </main>
  );
}
