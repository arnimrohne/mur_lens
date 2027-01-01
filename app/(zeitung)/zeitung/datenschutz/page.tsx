import type { Metadata } from 'next';

import { IMPRESSUM, SEITEN_NAME } from '@/lib/zeitung/seite';

export const metadata: Metadata = {
  title: 'Datenschutz',
  alternates: { canonical: '/datenschutz' },
};

export default function DatenschutzSeite() {
  const verantwortlich = [IMPRESSUM.name, IMPRESSUM.anschrift, IMPRESSUM.email].filter((s) => s.trim());

  return (
    <main className="gz-rahmen gz-rechtstext">
      <p><a href="/">← {SEITEN_NAME}</a></p>
      <h1>Datenschutzerklärung</h1>

      <h2>Verantwortlicher</h2>
      <p>
        {verantwortlich.length > 0 ? verantwortlich.join(', ') : <span className="gz-offen">noch nicht ausgefüllt</span>}
      </p>

      <h2>Hosting und Server-Protokolle</h2>
      <p>
        Diese Website wird bei Vercel Inc., 440 N Barranca Ave #4133, Covina, CA 91723, USA, gehostet.
        Beim Aufruf verarbeitet Vercel technisch notwendige Daten wie IP-Adresse, Zeitpunkt, aufgerufene
        Seite und Browserkennung, um die Seite auszuliefern und vor Missbrauch zu schützen
        (Art. 6 Abs. 1 lit. f DSGVO). Die Übermittlung in die USA erfolgt auf Grundlage des
        EU-US Data Privacy Framework bzw. von Standardvertragsklauseln.
      </p>

      <h2 id="analytics">Reichweitenmessung mit Vercel Web Analytics (ohne Cookies)</h2>
      <p>
        Um zu sehen, welche Seiten wie oft gelesen werden, nutzen wir Vercel Web Analytics unseres Hosters
        Vercel Inc. (Anschrift oben). Dabei werden keine Cookies gesetzt und keine Informationen auf Ihrem Gerät
        gespeichert oder ausgelesen. Erfasst werden aufgerufene Seite, verweisende Seite, Zeitpunkt, Land sowie
        Browser-, Betriebssystem- und Gerätetyp. Um mehrfache Aufrufe derselben Person an einem Tag zusammenzufassen,
        bildet Vercel aus der Anfrage einen Hash-Wert, der nach 24 Stunden verworfen wird; daraus lässt sich nicht
        auf Sie als Person schließen. Wir sehen nur zusammengefasste Zahlen.
      </p>
      <p>
        Rechtsgrundlage ist unser berechtigtes Interesse an einer bedarfsgerechten Gestaltung des Angebots
        (Art. 6 Abs. 1 lit. f DSGVO). Die Übermittlung in die USA erfolgt auf Grundlage des EU-US Data Privacy
        Framework bzw. von Standardvertragsklauseln. Google Analytics setzen wir nicht mehr ein.
      </p>

      <h2 id="statistik">Eigene Zugriffsstatistik (ohne Cookies)</h2>
      <p>
        Damit wir die Entwicklung der Leserzahlen über längere Zeit verfolgen können, zählen wir Seitenaufrufe
        zusätzlich selbst. Beim Aufruf einer Seite sendet Ihr Browser die Adresse der Seite und der verweisenden
        Seite an unseren Server. Daraus werden ausschließlich Tagessummen gebildet: Anzahl der Aufrufe je Seite,
        Art der Herkunft (zum Beispiel Suchmaschine, soziales Netzwerk oder direkter Aufruf), Land, ungefähre
        Stadt (von unserem Hoster aus der IP-Adresse abgeleitet, die IP-Adresse selbst wird nicht gespeichert), Gerätetyp
        (Handy, Tablet, Computer) und Sprachfassung. IP-Adressen, vollständige Browserkennungen oder sonstige
        Merkmale, die einzelne Personen wiedererkennbar machen, werden nicht gespeichert; es werden keine Cookies
        gesetzt und nichts auf Ihrem Gerät gespeichert.
      </p>
      <p>
        Links in unserem RSS-Feed, unseren Kanälen und YouTube-Beschreibungen tragen einen Zusatz wie
        „?via=rss“; er dient nur dazu, die Herkunft eines Aufrufs in diesen Tagessummen zu zählen.
      </p>
      <p>
        Die Tagessummen werden bei Upstash, Inc. (Rechenzentrum Frankfurt am Main) als Auftragsverarbeiter
        gespeichert. Rechtsgrundlage ist unser berechtigtes Interesse an einer bedarfsgerechten Gestaltung des
        Angebots (Art. 6 Abs. 1 lit. f DSGVO).
      </p>
      <p>
        <strong>Anzeigen:</strong> Werbeflächen sind fest in die Seite eingebaut und als „Anzeige“ gekennzeichnet; Bild und
        Text kommen von unserem eigenen Server. Wir zählen nur als Tagessumme, wie oft eine Anzeige zu sehen war und
        angeklickt wurde. Werbekunden erhalten ausschließlich diese Summen. Erst wenn Sie eine Anzeige anklicken, öffnet
        sich die Website des Werbekunden; dort gelten dessen Datenschutzbestimmungen.
      </p>
      <p>
        Diese Website setzt keine Cookies und verwendet keine Werbedienste. Schriftarten werden
        von unserem eigenen Server geladen, nicht von Google.
      </p>

      <h2>Wetterdaten</h2>
      <p>
        Die Wetteranzeige wird von unserem Server beim Norwegischen Meteorologischen Institut
        (MET Norway, api.met.no) abgerufen. Dabei werden keine Daten der Besucherinnen und Besucher
        übermittelt; Ihr Browser verbindet sich nicht mit dem Wetterdienst.
      </p>

      <h2 id="e-mail">Kontakt per E-Mail</h2>
      <p>
        Wenn Sie uns an {IMPRESSUM.email} schreiben, verarbeiten wir Ihre E-Mail-Adresse, Ihren Namen, den Betreff,
        den Text und mögliche Anhänge, um Ihre Nachricht zu bearbeiten und zu beantworten.
      </p>
      <p>
        <strong>Speicherung:</strong> Unser Postfach liegt bei der goneo Internet GmbH, Dresdener Straße 18, 32423
        Minden. Zur Bearbeitung werden die E-Mails zusätzlich auf einem Server der Hetzner Online GmbH,
        Industriestr. 25, 91710 Gunzenhausen, in Helsinki (Finnland) gespeichert. Beide Unternehmen sind für uns als
        Auftragsverarbeiter tätig.
      </p>
      <p>
        <strong>Unterstützung durch künstliche Intelligenz:</strong> Wir nutzen das KI-System Claude des Anbieters
        Anthropic (Anthropic Ireland, Limited, Irland), um E-Mails einzuordnen und Antworten zu entwerfen. Dafür
        werden Betreff, Text und Absendername an Anthropic übermittelt. Die E-Mail-Adresse des Absenders und Anhänge
        übermitteln wir nicht. Angaben, die Sie selbst in den Text schreiben, zum Beispiel eine Telefonnummer in der
        Unterschrift, sind darin enthalten. Claude verschickt keine E-Mails: Jede Antwort wird von einem Menschen
        abgeschickt. Eine automatisierte Entscheidung im Sinne von Art. 22 DSGVO findet nicht statt. Dabei können
        Daten in die USA übermittelt werden; Grundlage sind die Standardvertragsklauseln der EU-Kommission
        (Art. 46 Abs. 2 Buchst. c DSGVO).
      </p>
      <p>
        <strong>Dauer:</strong> Erledigte Gespräche löschen wir auf dem Server in Helsinki nach 180 Tagen. Im Postfach
        bei goneo bleiben E-Mails, bis wir sie nicht mehr brauchen. Gesetzliche Aufbewahrungspflichten, zum Beispiel
        bei Anzeigenaufträgen, bleiben unberührt.
      </p>
      <p>
        <strong>Rechtsgrundlage:</strong> Unser berechtigtes Interesse, Anfragen zu beantworten (Art. 6 Abs. 1 lit. f
        DSGVO). Geht es um einen Vertrag, zum Beispiel über eine Anzeige, ist es Art. 6 Abs. 1 lit. b DSGVO.
      </p>
      <p>
        <strong>Widerspruch und vertrauliche Hinweise:</strong> Sie können der Verarbeitung widersprechen, auch der
        Nutzung von Claude; eine kurze Nachricht an {IMPRESSUM.email} genügt. Bitte senden Sie uns keine besonders
        vertraulichen Angaben per E-Mail.
      </p>

      <h2>Newsletter</h2>
      <p>
        Für den Newsletter verarbeiten wir Ihre E-Mail-Adresse sowie Ihre gewählte Sprache, Häufigkeit und,
        falls angekreuzt, Ihre Einwilligung zu Hinweisen auf den Morisyen-Shop (Art. 6 Abs. 1 lit. a DSGVO).
        Die Anmeldung erfolgt im Double-Opt-in-Verfahren: Erst nach Klick auf den Link in der Bestätigungsmail
        sind Sie angemeldet. Versand und Verwaltung der Adressen übernimmt Sendinblue GmbH (Brevo),
        Köpenicker Straße 126, 10179 Berlin, als Auftragsverarbeiter. Brevo protokolliert die Anmeldung und
        Bestätigung (Zeitpunkt, IP-Adresse) als Nachweis der Einwilligung und kann Öffnungen und Klicks
        statistisch auswerten. Sie können sich jederzeit über den Link in jeder Mail abmelden; Ihre Daten werden
        dann aus der Empfängerliste gelöscht bzw. gesperrt, soweit keine Nachweispflichten entgegenstehen.
      </p>

      <h2>Spracheinstellung</h2>
      <p>
        Wenn Sie eine Sprache wählen, wird diese Wahl ausschließlich in Ihrem Browser gespeichert
        (localStorage), damit die Seite beim nächsten Besuch in Ihrer Sprache erscheint. Diese Angabe
        wird nicht an uns übertragen und lässt sich über die Browser-Einstellungen löschen.
      </p>

      <h2 id="whatsapp">WhatsApp-Kanal</h2>
      <p>
        Wir veröffentlichen ausgewählte Meldungen in einem öffentlichen WhatsApp-Kanal. Auf dieser Website ist der
        Kanal nur verlinkt; es werden keine Inhalte oder Skripte von WhatsApp geladen. Erst wenn Sie dem Link folgen,
        gelten die Datenschutzbestimmungen von WhatsApp (WhatsApp Ireland Limited, Merrion Road, Dublin 4, Irland).
        Als Betreiber eines Kanals sehen wir weder Ihre Telefonnummer noch Ihren Namen; wir erhalten nur
        zusammengefasste Zahlen wie die Anzahl der Follower. Links aus dem Kanal tragen den Zusatz
        „?via=whatsapp“; er dient nur dazu, in unserer eigenen Zugriffsstatistik die Herkunft „WhatsApp“ zu zählen.
      </p>

      <h2 id="telegram">Telegram-Kanal</h2>
      <p>
        Dieselben Beiträge erscheinen automatisch in unserem öffentlichen Telegram-Kanal. Auf dieser Website ist der
        Kanal nur verlinkt; es werden keine Inhalte oder Skripte von Telegram geladen. Erst wenn Sie dem Link folgen,
        gelten die Datenschutzbestimmungen von Telegram (Telegram Messenger Inc.). Als Betreiber eines Kanals sehen wir
        nur zusammengefasste Zahlen wie die Anzahl der Abonnenten. Links aus dem Kanal tragen den Zusatz
        „?via=telegram“ für unsere eigene Zugriffsstatistik.
      </p>

      <h2>Externe Links und Videos</h2>
      <p>
        Quellen und Videos sind als einfache Links eingebunden. Erst wenn Sie einen Link anklicken,
        stellt Ihr Browser eine Verbindung zum jeweiligen Anbieter her (z. B. YouTube, Nachrichtenseiten);
        dort gelten deren Datenschutzbestimmungen.
      </p>
      <p>
        <strong>Videos in Dossiers:</strong> Auf Dossier-Seiten können wir unsere eigenen Erklärvideos zeigen. Dort sehen
        Sie zunächst nur ein Vorschaubild von unserem eigenen Server; es wird keine Verbindung zu YouTube aufgebaut.
        Erst wenn Sie auf „Video abspielen“ klicken, lädt Ihr Browser den Player von YouTube im erweiterten
        Datenschutzmodus (youtube-nocookie.com). Dabei werden insbesondere Ihre IP-Adresse und die besuchte Seite an
        Google übertragen; es gelten die Datenschutzbestimmungen von Google. Rechtsgrundlage ist Ihre Einwilligung durch
        den Klick (Art. 6 Abs. 1 lit. a DSGVO).
      </p>

      <h2 id="youtube">YouTube-Kanal und YouTube API Services</h2>
      <p>
        Wir veröffentlichen zweimal wöchentlich eine Nachrichtensendung auf unserem YouTube-Kanal. Die Videos werden von
        unserem Server automatisch über die YouTube API Services (ein Dienst von Google) hochgeladen und in
        Playlists sortiert. Dabei verwenden wir ausschließlich den Zugang zu unserem eigenen Kanal. Daten von
        Besucherinnen und Besuchern dieser Website oder von anderen YouTube-Nutzern werden über die API weder
        abgerufen noch gespeichert oder weitergegeben. Gelesen wird nur die Liste unserer eigenen Uploads und
        Playlists, um doppelte Uploads zu vermeiden; diese Angaben werden nach dem jeweiligen Lauf nicht
        aufbewahrt.
      </p>
      <p>
        Wer unsere Videos auf YouTube ansieht, nutzt YouTube. Es gelten die{' '}
        <a href="https://www.youtube.com/t/terms" rel="noopener">Nutzungsbedingungen von YouTube</a> und die{' '}
        <a href="https://policies.google.com/privacy" rel="noopener">Datenschutzerklärung von Google</a>.
      </p>
      <p>
        <strong>Widerruf und Löschung:</strong> Der Zugriff unserer Anwendung auf ein Google-Konto lässt sich
        jederzeit unter{' '}
        <a href="https://security.google.com/settings/security/permissions" rel="noopener">
          security.google.com/settings/security/permissions
        </a>{' '}
        widerrufen. Da wir über die API keine personenbezogenen Daten speichern, fallen keine Daten zur Löschung an;
        Anfragen dazu beantworten wir unter {IMPRESSUM.email} innerhalb von 30 Tagen.
      </p>

      <section lang="en" aria-labelledby="youtube-en">
        <h2 id="youtube-en">YouTube channel and YouTube API Services (English)</h2>
        <p>
          We publish a twice-weekly news bulletin on our YouTube channel. The videos are uploaded automatically by our
          server using the YouTube API Services (a Google service) and added to playlists. We only use access to
          our own channel. No data of visitors to this website or of other YouTube users is accessed, stored or
          shared through the API. We only read the list of our own uploads and playlists to avoid duplicate
          uploads; this information is not kept after each run.
        </p>
        <p>
          <strong>Videos on explainer pages:</strong> Our own explainer videos may be shown on explainer (dossier) pages.
          At first you only see a preview image from our own server; no connection to YouTube is made. Only when you
          click “Play video” does your browser load the YouTube player in privacy-enhanced mode (youtube-nocookie.com),
          which sends your IP address and the page visited to Google. The legal basis is your consent given by that
          click (Art. 6(1)(a) GDPR).
        </p>
        <p>
          By watching our videos on YouTube you use YouTube and agree to the{' '}
          <a href="https://www.youtube.com/t/terms" rel="noopener">YouTube Terms of Service</a>; see also the{' '}
          <a href="https://policies.google.com/privacy" rel="noopener">Google Privacy Policy</a>.
        </p>
        <p>
          <strong>Revocation and deletion:</strong> Access granted to our application can be revoked at any time at{' '}
          <a href="https://security.google.com/settings/security/permissions" rel="noopener">
            security.google.com/settings/security/permissions
          </a>
          . As we store no personal data obtained through the API, there is no such data to delete; requests are
          answered at {IMPRESSUM.email} within 30 days.
        </p>
      </section>

      <h2>Ihre Rechte</h2>
      <p>
        Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung,
        Widerspruch sowie auf Beschwerde bei einer Datenschutz-Aufsichtsbehörde.
      </p>
    </main>
  );
}
