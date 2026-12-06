import type { Metadata } from 'next';

import { IMPRESSUM, SEITEN_NAME } from '@/lib/zeitung/seite';

export const metadata: Metadata = {
  title: 'So arbeiten wir',
  description: 'Wer hinter Gazet Morisyen steht, wie die Meldungen entstehen, welche Regeln gelten und wie Sie Fehler melden.',
  alternates: { canonical: '/so-arbeiten-wir' },
};

export default function SoArbeitenWirSeite() {
  return (
    <main className="gz-rahmen gz-rechtstext">
      <p><a href="/">← {SEITEN_NAME}</a></p>
      <h1>So arbeiten wir</h1>

      <h2>Wer dahintersteht</h2>
      <p>
        {SEITEN_NAME} ist ein unabhängiges, privat betriebenes Nachrichtenangebot über Mauritius, Rodrigues und die
        Region – auf Deutsch, Französisch und Englisch. Herausgeber ist {IMPRESSUM.name} (siehe{' '}
        <a href="/impressum">Impressum</a>). Wir gehören zu keiner Partei, keinem Unternehmen und keiner Behörde.
      </p>

      <h2>Wie die Meldungen entstehen</h2>
      <p>
        Die Meldungen werden mit künstlicher Intelligenz erstellt. Dreimal täglich – um 9:35, 11:35 und 21:35 Uhr
        mauritischer Zeit – durchsucht ein KI-System (Claude von Anthropic) mauritische Medien und amtliche Stellen
        nach neuen Meldungen, fasst sie in eigenen Worten zusammen und ordnet sie den laufenden Themen zu. Jede
        Meldung nennt und verlinkt ihre Quellen.
      </p>
      <p>
        Zu den Quellen gehören Défi Media, Le Mauricien, ION News, MBC, L’Express und weitere Medien, der Government
        Information Service mit den Kabinettsbeschlüssen, Statistics Mauritius, die Wasser- und Strombehörden, der
        Wetterdienst, die Steuerbehörde sowie Mitteilungen von Unternehmen und Wirtschaftsverbänden. Was Behörden
        oder Unternehmen über sich selbst mitteilen, kennzeichnen wir als deren Angabe („laut Regierung“, „nach
        Angaben der Polizei“).
      </p>
      <p>
        Die französische und die englische Fassung werden automatisch aus der deutschen Zusammenfassung übersetzt.
      </p>

      <h2>Unsere Regeln</h2>
      <ul>
        <li>Wir fassen in eigenen Worten zusammen und übernehmen keine Texte. Zitate sind kurz, gekennzeichnet und mit Quelle.</li>
        <li>Zahlen stammen aus den Quellen; wir schätzen oder ergänzen nichts. Widersprechen sich Quellen, nennen wir beide Angaben.</li>
        <li>Bei Polizei- und Gerichtsmeldungen nennen wir keine Namen von Verdächtigen, Opfern, Zeugen oder anderen Privatpersonen.</li>
        <li>Wir übernehmen keine Bilder aus den Quellen. Fotos in Dossiers stehen unter freier Lizenz und tragen einen Bildnachweis.</li>
        <li>Wir werten nicht. Meinungen geben wir nur als solche wieder, mit Nennung, wer sie vertritt.</li>
      </ul>

      <h2>Was Menschen prüfen – und was nicht</h2>
      <p>
        Die laufenden Meldungen erscheinen ohne vorherige Prüfung durch einen Menschen. Der Herausgeber legt die
        Regeln fest, überwacht die Abläufe und korrigiert Fehler, sobald sie bekannt werden. KI-Systeme können sich
        irren, etwa bei Namen, Zahlen oder Zusammenhängen. Maßgeblich sind die verlinkten Originale.
      </p>

      <h2>Dossiers, Sendung und Lernvideos</h2>
      <p>
        Dossiers bündeln Hintergründe zu Themen, die Mauritius länger beschäftigen. Jede Zahl darin ist mit Quelle
        belegt, und jedes Dossier nennt seinen Stand. Die Nachrichtensendung erscheint mittwochs und freitags auf
        unserem YouTube-Kanal, die Lernvideos „{SEITEN_NAME} erklärt“ entstehen aus den Dossiers. In beiden spricht
        eine synthetische Stimme; YouTube kennzeichnet die Videos als künstlich erzeugte Inhalte.
      </p>

      <h2>Aktualität und Archiv</h2>
      <p>
        Themen ohne neue Meldung seit drei Tagen wandern ins Archiv, nach 60 Tagen werden sie gelöscht. Jede Meldung
        trägt das Datum, an dem sie erschienen ist.
      </p>

      <h2>Fehler melden</h2>
      <p>
        Haben Sie einen Fehler entdeckt? Schreiben Sie uns an <a href={`mailto:${IMPRESSUM.email}`}>{IMPRESSUM.email}</a>{' '}
        mit dem Link zur Meldung. Wir prüfen jeden Hinweis und berichtigen den Text.
      </p>
    </main>
  );
}
