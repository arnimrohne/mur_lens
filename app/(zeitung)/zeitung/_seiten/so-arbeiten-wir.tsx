import type { Metadata } from 'next';

import { IMPRESSUM, SEITEN_NAME } from '@/lib/zeitung/seite';
import { mitSprache } from '@/lib/zeitung/sprach-pfade';
import type { Sprache } from '@/lib/zeitung/types';
import { vorschauPfad } from '@/lib/zeitung/vorschau';

import { sprachMetadaten, SprachRahmen } from './gemeinsam';

export const SO_ARBEITEN_WIR_PFAD = '/so-arbeiten-wir';

const TITEL: Record<Sprache, string> = { de: 'So arbeiten wir', fr: 'Notre méthode', en: 'How we work' };

const BESCHREIBUNG: Record<Sprache, string> = {
  de: 'Wer hinter Gazet Morisyen steht, warum und für wen es die Seite gibt, wie die Meldungen entstehen, welche Regeln gelten und wie Sie Fehler melden.',
  fr: 'Qui est derrière Gazet Morisyen, pourquoi et pour qui le site existe, comment naissent les brèves, quelles règles s’appliquent et comment signaler une erreur.',
  en: 'Who is behind Gazet Morisyen, why and for whom the site exists, how the stories are produced, which rules apply and how to report an error.',
};

export function soArbeitenWirMetadaten(sprache: Sprache): Metadata {
  return sprachMetadaten({
    sprache,
    pfad: SO_ARBEITEN_WIR_PFAD,
    titel: TITEL[sprache],
    beschreibung: BESCHREIBUNG[sprache],
    bild: vorschauPfad('seite', 'start', sprache),
  });
}

export function SoArbeitenWirSeite({ sprache }: { sprache: Sprache }) {
  const Inhalt = INHALT[sprache];
  return (
    <SprachRahmen sprache={sprache}>
      <main className="gz-rahmen gz-rechtstext">
        <p><a href={mitSprache('/', sprache)}>← {SEITEN_NAME}</a></p>
        <h1>{TITEL[sprache]}</h1>
        <Inhalt />
      </main>
    </SprachRahmen>
  );
}

const mail = <a href={`mailto:${IMPRESSUM.email}`}>{IMPRESSUM.email}</a>;

function Deutsch() {
  return (
    <>
      <h2>Wer dahintersteht</h2>
      <p>
        {SEITEN_NAME} ist ein unabhängiges, privat betriebenes Nachrichtenangebot über Mauritius, Rodrigues und die
        Region – auf Deutsch, Französisch und Englisch. Herausgeber ist {IMPRESSUM.name} (siehe{' '}
        <a href="/impressum">Impressum</a>). Wir gehören zu keiner Partei, keinem Unternehmen und keiner Behörde.
      </p>

      <h2>Warum es {SEITEN_NAME} gibt – und für wen</h2>
      <p>
        Am Anfang stand eigenes Interesse: Mauritius ist für uns mehr als ein Reiseziel, und wir wollten
        verlässlich und ohne langes Suchen verfolgen, was auf der Insel passiert. Mauritische Nachrichten erscheinen
        überwiegend auf Französisch und Englisch, verteilt auf viele Zeitungen, Sender und amtliche Seiten. Wir
        bündeln sie, ordnen sie Themen zu und erklären in Dossiers die Hintergründe – damit Zusammenhänge sichtbar
        werden, die in einer einzelnen Meldung untergehen.
      </p>
      <p>Daraus ist ein Angebot für alle geworden, die die Insel besser verstehen wollen:</p>
      <ul>
        <li>Expats und alle, die schon länger auf Mauritius oder Rodrigues leben,</li>
        <li>Auswanderer, die dorthin ziehen wollen oder es sich überlegen,</li>
        <li>Touristen, die ihre Reise planen oder gerade auf der Insel sind,</li>
        <li>
          und alle, die mehr wissen wollen als die Schlagzeile: warum das Wasser knapp wird, wie sich Preise und
          Wirtschaft entwickeln oder was Entscheidungen der Regierung für den Alltag bedeuten.
        </li>
      </ul>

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

      <h2>Dossiers, Sendung und Lernvideos</h2>
      <p>
        Dossiers bündeln Hintergründe zu Themen, die Mauritius länger beschäftigen. Jede Zahl darin ist mit Quelle
        belegt, und jedes Dossier nennt seinen Stand. Die Nachrichtensendung erscheint mittwochs und freitags auf
        unserem YouTube-Kanal, die Lernvideos „{SEITEN_NAME} erklärt“ entstehen aus den Dossiers. In beiden spricht
        eine synthetische Stimme; YouTube kennzeichnet die Videos als künstlich erzeugte Inhalte.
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

      <h2>Aktualität und Archiv</h2>
      <p>
        Themen ohne neue Meldung seit drei Tagen wandern ins Archiv. Nach 60 Tagen verschwinden sie von der
        Startseite, bleiben aber unter ihrer Adresse lesbar. Jede Meldung trägt das Datum, an dem sie erschienen ist.
      </p>

      <h2>Fehler melden</h2>
      <p>
        Haben Sie einen Fehler entdeckt? Schreiben Sie uns an {mail} mit dem Link zur Meldung. Wir prüfen jeden
        Hinweis und berichtigen den Text.
      </p>
    </>
  );
}

function Franzoesisch() {
  return (
    <>
      <h2>Qui est derrière le site</h2>
      <p>
        {SEITEN_NAME} est un service d’information indépendant et privé consacré à Maurice, à Rodrigues et à la
        région – en allemand, en français et en anglais. L’éditeur est {IMPRESSUM.name} (voir les{' '}
        <a href="/impressum">mentions légales</a>, en allemand). Nous n’appartenons à aucun parti, aucune entreprise
        ni aucune administration.
      </p>

      <h2>Pourquoi {SEITEN_NAME} existe – et pour qui</h2>
      <p>
        Au départ, il y avait un intérêt personnel : Maurice est pour nous bien plus qu’une destination de voyage, et
        nous voulions suivre de manière fiable, sans longues recherches, ce qui se passe sur l’île. L’actualité
        mauricienne paraît surtout en français et en anglais, répartie entre de nombreux journaux, chaînes et sites
        officiels. Nous la rassemblons, la classons par thèmes et expliquons le contexte dans des dossiers – pour
        faire apparaître des liens qui se perdent dans une brève isolée.
      </p>
      <p>Le site s’adresse ainsi à toutes celles et ceux qui veulent mieux comprendre l’île :</p>
      <ul>
        <li>les expatriés et toutes les personnes installées depuis un certain temps à Maurice ou à Rodrigues,</li>
        <li>celles et ceux qui souhaitent s’y installer ou y réfléchissent,</li>
        <li>les touristes qui préparent leur voyage ou se trouvent déjà sur l’île,</li>
        <li>
          et tous ceux qui veulent en savoir plus que le gros titre : pourquoi l’eau manque, comment évoluent les
          prix et l’économie, ou ce que les décisions du gouvernement changent au quotidien.
        </li>
      </ul>

      <h2>Comment naissent les brèves</h2>
      <p>
        Les brèves sont rédigées à l’aide de l’intelligence artificielle. Trois fois par jour – à 9 h 35, 11 h 35 et
        21 h 35, heure de Maurice – un système d’IA (Claude, d’Anthropic) parcourt les médias mauriciens et les
        sources officielles à la recherche de nouvelles informations, les résume avec ses propres mots et les
        rattache aux thèmes en cours. Chaque brève cite ses sources et renvoie vers elles.
      </p>
      <p>
        Parmi les sources figurent Défi Media, Le Mauricien, ION News, la MBC, L’Express et d’autres médias, le
        Government Information Service avec les décisions du Conseil des ministres, Statistics Mauritius, les
        organismes de l’eau et de l’électricité, les services météorologiques, l’administration fiscale ainsi que
        les communiqués d’entreprises et d’organisations professionnelles. Ce que les autorités ou les entreprises
        disent d’elles-mêmes est présenté comme leur déclaration (« selon le gouvernement », « d’après la police »).
      </p>
      <p>
        Les versions française et anglaise sont traduites automatiquement à partir du résumé rédigé en allemand.
      </p>

      <h2>Dossiers, émission et vidéos explicatives</h2>
      <p>
        Les dossiers rassemblent le contexte de sujets qui occupent Maurice dans la durée. Chaque chiffre y est
        sourcé et chaque dossier indique sa date de mise à jour. Le journal vidéo paraît le mercredi et le vendredi
        sur notre chaîne YouTube ; les vidéos explicatives « {SEITEN_NAME} explique » sont tirées des dossiers. Dans
        les deux cas, la voix est synthétique ; YouTube signale ces vidéos comme contenus générés artificiellement.
      </p>

      <h2>Nos règles</h2>
      <ul>
        <li>Nous résumons avec nos propres mots et ne reprenons pas de textes. Les citations sont courtes, signalées et sourcées.</li>
        <li>Les chiffres proviennent des sources ; nous n’estimons ni ne complétons rien. Si des sources se contredisent, nous donnons les deux versions.</li>
        <li>Dans les affaires policières et judiciaires, nous ne nommons ni suspects, ni victimes, ni témoins, ni autres particuliers.</li>
        <li>Nous ne reprenons pas d’images des sources. Les photos des dossiers sont sous licence libre et créditées.</li>
        <li>Nous ne prenons pas parti. Les opinions sont présentées comme telles, en précisant qui les défend.</li>
      </ul>

      <h2>Ce que des personnes vérifient – et ce qu’elles ne vérifient pas</h2>
      <p>
        Les brèves sont publiées sans relecture humaine préalable. L’éditeur fixe les règles, surveille le
        fonctionnement et corrige les erreurs dès qu’il en a connaissance. Les systèmes d’IA peuvent se tromper,
        notamment sur des noms, des chiffres ou des liens de cause à effet. Les articles originaux liés font foi.
      </p>

      <h2>Actualité et archives</h2>
      <p>
        Les thèmes sans nouvelle brève depuis trois jours passent aux archives. Au bout de 60 jours, ils quittent
        la page d’accueil mais restent lisibles à leur adresse. Chaque brève porte sa date de publication.
      </p>

      <h2>Signaler une erreur</h2>
      <p>
        Vous avez repéré une erreur ? Écrivez-nous à {mail} avec le lien vers la brève. Nous examinons chaque
        signalement et corrigeons le texte.
      </p>
    </>
  );
}

function Englisch() {
  return (
    <>
      <h2>Who is behind it</h2>
      <p>
        {SEITEN_NAME} is an independent, privately run news service covering Mauritius, Rodrigues and the region – in
        German, French and English. The publisher is {IMPRESSUM.name} (see the <a href="/impressum">legal notice</a>,
        in German). We are not affiliated with any party, company or public authority.
      </p>

      <h2>Why {SEITEN_NAME} exists – and who it is for</h2>
      <p>
        It started out of personal interest: Mauritius means more to us than a holiday destination, and we wanted a
        reliable way to follow what is happening on the island without searching for it. Mauritian news is published
        mostly in French and English and spread across many newspapers, broadcasters and official websites. We bring
        it together, organise it by topic and explain the background in dossiers – so that connections become
        visible that get lost in a single news item.
      </p>
      <p>It has become a service for everyone who wants to understand the island better:</p>
      <ul>
        <li>expats and anyone who has been living in Mauritius or Rodrigues for a while,</li>
        <li>people who want to move there or are thinking about it,</li>
        <li>tourists planning their trip or already on the island,</li>
        <li>
          and anyone who wants more than the headline: why water is running short, how prices and the economy are
          developing, or what government decisions mean for everyday life.
        </li>
      </ul>

      <h2>How the stories are produced</h2>
      <p>
        The stories are produced with artificial intelligence. Three times a day – at 9:35, 11:35 and 21:35
        Mauritius time – an AI system (Claude by Anthropic) searches Mauritian media and official sources for new
        reports, summarises them in its own words and assigns them to ongoing topics. Every story names and links
        its sources.
      </p>
      <p>
        Sources include Défi Media, Le Mauricien, ION News, MBC, L’Express and other media, the Government
        Information Service with Cabinet decisions, Statistics Mauritius, the water and electricity authorities, the
        weather service, the tax authority, and announcements from companies and business associations. What
        authorities or companies say about themselves is attributed to them (“according to the government”,
        “police said”).
      </p>
      <p>The French and English versions are translated automatically from the German summary.</p>

      <h2>Dossiers, news programme and explainer videos</h2>
      <p>
        Dossiers bring together the background on topics that keep Mauritius busy over time. Every figure in them is
        sourced, and every dossier states when it was last updated. The news programme is published on Wednesdays
        and Fridays on our YouTube channel; the explainer videos “{SEITEN_NAME} explains” are based on the dossiers.
        Both use a synthetic voice, and YouTube labels the videos as altered or synthetic content.
      </p>

      <h2>Our rules</h2>
      <ul>
        <li>We summarise in our own words and do not copy texts. Quotes are short, marked and sourced.</li>
        <li>Figures come from the sources; we do not estimate or add anything. If sources contradict each other, we give both figures.</li>
        <li>In police and court reports we do not name suspects, victims, witnesses or other private individuals.</li>
        <li>We do not reuse images from the sources. Photos in dossiers are freely licensed and credited.</li>
        <li>We do not take sides. Opinions are presented as such, stating who holds them.</li>
      </ul>

      <h2>What humans check – and what they don’t</h2>
      <p>
        Stories are published without prior review by a human. The publisher sets the rules, monitors the process
        and corrects errors as soon as they become known. AI systems can make mistakes, for example with names,
        figures or context. The linked originals are authoritative.
      </p>

      <h2>Timeliness and archive</h2>
      <p>
        Topics with no new story for three days move to the archive. After 60 days they leave the home page
        but can still be read at their address. Every story carries the date it was published.
      </p>

      <h2>Report an error</h2>
      <p>
        Spotted a mistake? Write to us at {mail} with a link to the story. We look into every report and correct the
        text.
      </p>
    </>
  );
}

const INHALT: Record<Sprache, () => React.JSX.Element> = { de: Deutsch, fr: Franzoesisch, en: Englisch };
