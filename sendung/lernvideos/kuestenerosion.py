"""
Lernvideo „Verschwindet Mauritius' Traumküste?“ (Dossier Küstenerosion): Szenen, Texte je Sprache und
YouTube-Metadaten. Gebaut mit dem Baukasten lernvideo.py.

Stand der Arbeit: Sprechertexte (Deutsch). Die Grafik-Animationen folgen nach der Freigabe des Tons;
bis dahin zeigt jede Szene eine Platzhalter-Grafik.
"""

from __future__ import annotations

import datetime as dt

from PIL import Image

import lernvideo as lv
from lernvideo import Szene, leinwand, zu_pil

STAMM = 'lernvideo-kuestenerosion'  # Dateinamen: lernvideo-kuestenerosion.mp4, …-en.mp4, …-fr.mp4
STAND_DATUM = dt.date(2026, 12, 1)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/kuestenerosion'

STAND = {'de': 'Stand: 1. Dezember 2026', 'en': 'As of 1 December 2026', 'fr': 'Situation au 1er décembre 2026'}


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    """Platzhalter, bis die Animationen nach der Freigabe des Tons gebaut werden."""
    fl, _c = leinwand()
    return zu_pil(fl)


SZENEN = [
    # --- Einstieg
    Szene(1, 'Bis Ende April 2026 verliert der Strand von Tamarin rund 30 Meter Breite, auf 150 Metern Länge. '
             'Und Tamarin ist kein Einzelfall.', 'Defimedia', szene_platzhalter),
    Szene(2, 'Verschwindet die Traumküste von Mauritius? Je nach Bericht sind mehr als 32 bis mehr als 37 Kilometer '
             'der Küste von Erosion betroffen. Stand: Anfang Dezember 2026.', 'L\'Express, Defimedia',
          szene_platzhalter, pause_nach=1.4),
    # --- Warum verschwinden Strände?
    Szene(3, 'Ein Strand ist kein festes Land, sondern ein Vorrat aus Sand, der ständig in Bewegung ist.',
          'Defimedia', szene_platzhalter),
    Szene(4, 'Dünung, Gezeiten, Zyklone und Strömungen tragen Sand ab und lagern ihn wieder an. Solange das im '
             'Gleichgewicht bleibt, bleibt der Strand.', 'Defimedia', szene_platzhalter),
    Szene(5, 'Dazu steigt das Meer: seit etwa dreißig Jahren um vier bis sechs Millimeter im Jahr. In Port-Louis '
             'waren es zwischen 1987 und 2020 im Schnitt 4,7 Millimeter.', 'Defimedia (MauRisCot)',
          szene_platzhalter),
    Szene(6, 'Zyklone verstärken das. Nach Belal im Januar 2024 zeigten mehrere Strände Abbruchkanten.',
          'Defimedia', szene_platzhalter, pause_nach=1.4),
    # --- Riffe und natürlicher Schutz
    Szene(7, 'Korallenriffe sind die natürlichen Wellenbrecher der Insel. Sie bremsen die Wellen, bevor sie den '
             'Strand erreichen.', 'Defimedia', szene_platzhalter),
    Szene(8, 'Werden Riffe durch Korallenbleiche geschädigt, kommt mehr Energie an die Küste. In Flic-en-Flac '
             'gelten die Riffe als degradiert.', "L'Express", szene_platzhalter),
    Szene(9, 'Dünen und Küstenpflanzen halten den Sand fest.', 'Defimedia', szene_platzhalter),
    Szene(10, 'Auch Mangroven gehören zum natürlichen Küstenschutz. Der Bericht von L\'Express nennt die '
              'Zerstörung von Mangroven und Dünen ausdrücklich als eine Ursache der Erosion.', "L'Express",
          szene_platzhalter),
    Szene(11, 'Auch Seegraswiesen im flachen Wasser helfen: Sie tragen dazu bei, sandige Strände zu schützen, '
              'indem sie die Küstenerosion begrenzen.', "L'Express (5.7.2026)", szene_platzhalter),
    Szene(12, 'In Roches-Noires läuft seit Juli 2025 ein Versuch mit Seegras, getestet werden drei Techniken. Die '
              'Leitung hat die Organisation Reef Conservation, die EU zahlt, Hotelgruppen sind Partner. Nach etwa '
              'zehn Monaten heißt es, die ersten Ergebnisse seien ermutigend.', "L'Express (5.7.2026)",
          szene_platzhalter, pause_nach=1.4),
    # --- Menschliche Eingriffe
    Szene(13, 'Der Mensch greift ein: Gebäude direkt am Ufer oder auf Dünen, entfernte Pflanzen, Fahrzeuge auf dem '
              'Sand.', "L'Express, Defimedia", szene_platzhalter),
    Szene(14, 'Mauern und Steinschüttungen stören den Sandtransport entlang der Küste. Der Schutz an einer Stelle '
              'kann das Problem zum nächsten Abschnitt verlagern.', 'Defimedia', szene_platzhalter),
    Szene(15, 'In Tamarin wurde im Dezember 2025 ohne Genehmigung ein Kanal an der Flussmündung gegraben, sagt der '
              'Umweltminister. Die Strömung verlagerte sich, der Strand brach ein.', "L'Express",
          szene_platzhalter, pause_nach=1.4),
    # --- Die Studie MauRisCot
    Szene(16, 'Wie groß ist das Risiko? Das zeigt die Studie MauRisCot. Das französische Geologische Institut BRGM '
              'hat sie mit Mauritius erstellt, die Entwicklungsagentur AFD zahlte eine Million Euro.',
          'AFD, Defimedia', szene_platzhalter),
    Szene(17, 'Sie rechnet die Risiken für heute, für 2050 und für 2100 durch. Der Bericht erschien im November '
              '2025.', 'AFD', szene_platzhalter),
    Szene(18, 'Schon 2050 könnten über 4.000 bebaute Einheiten betroffen sein, 2100 rund 19.000. Etwa die Hälfte '
              'sind Wohnungen, der Rest meist Hotels. Eine Einheit ist nicht dasselbe wie ein Gebäude.',
          'Defimedia (MauRisCot)', szene_platzhalter),
    Szene(19, 'In Flic-en-Flac könnte sich die Küste bis 2100 um 75 bis 120 Meter zurückziehen.',
          'Defimedia (MauRisCot)', szene_platzhalter, pause_nach=1.4),
    # --- Beteiligte und Interessen
    Szene(20, 'Wer ist beteiligt? Das Ministerium, Hotels und Eigentümer, Bürgerinitiativen, Anwohner und die '
              'Wissenschaft. Jede Seite hat eigene Interessen.', 'Dossier', szene_platzhalter),
    Szene(21, 'Umweltminister Rajesh Bhagwan sagt: Das Laisser-faire ist keine Option mehr. Er schlägt eine '
              'zentrale Koordinierungsstelle und einen nationalen Verhaltenskodex für Strände vor.', "L'Express",
          szene_platzhalter),
    Szene(22, 'Hotels und Eigentümer wollen Strand und Gebäude erhalten und setzen oft auf Schutzbauten. '
              'MauRisCot empfiehlt, solche Bauten bei Neubauten zu prüfen und Anlagen, wo möglich, '
              'zurückzuverlegen.', 'Defimedia (MauRisCot)', szene_platzhalter),
    Szene(23, 'Initiativen wie AKNL fordern einen strategischen Rückzug. Nur etwa 15 Prozent der Küste sind '
              'offiziell öffentliche Strände. In Bel Ombre verlangt ein Kollektiv 67.000 Quadratmeter Staatsland '
              'als öffentlichen Strand.', "Defimedia, L'Express", szene_platzhalter),
    Szene(24, 'Auch Anwohner wollen schnell handeln. In Tamarin stoppte die Polizei im April Schutzarbeiten eines '
              'Aktivisten, weil sie nicht genehmigt waren.', "L'Express", szene_platzhalter, pause_nach=1.4),
    # --- Rettung und offene Fragen
    Szene(25, 'Was lässt sich tun? Steinschüttungen, Sandsäcke, Gabionen, Mauern, Sandaufspülung und bepflanzte '
              'Dünen.', 'Defimedia', szene_platzhalter),
    Szene(26, 'Die Bilanz ist gemischt: In Flic-en-Flac gewann der Strand von 2009 bis 2018 durch Aufspülung rund '
              '6.571 Quadratmeter. In Mont-Choisy ging er trotz Eingriffen weiter zurück.', 'Defimedia',
          szene_platzhalter),
    Szene(27, 'Das Schutzprogramm der Regierung umfasst 33 Standorte auf 31 Kilometern und soll etwa fünf Milliarden '
              'Rupien kosten. Im Haushalt 2026/27 stehen vier Milliarden Rupien für 11,5 Kilometer an 17 Standorten '
              'bereit.', "L'Express, Defimedia", szene_platzhalter),
    Szene(28, 'MauRisCot empfiehlt, die Pufferzone von heute 30 auf bis zu 100 Meter ab der Hochwasserlinie '
              'auszuweiten. Heute reiche sie nicht aus.', 'Defimedia (MauRisCot)', szene_platzhalter),
    Szene(29, 'Offen bleibt vieles: Sind es 32 oder 37 Kilometer? Wie weit zieht sich die Küste zurück? Und ist das '
              'Schutzprogramm finanziert?', 'Dossier', szene_platzhalter, pause_nach=1.4),
    Szene(30, 'Die Frage ist also nicht nur, ob Strände verschwinden, sondern wer was dagegen unternimmt: schützen '
              'oder zurückweichen. Mehr Hintergründe, alle Quellen und die neuesten Meldungen finden Sie auf '
              'gazet.morisyen.de. Und unsere täglichen Nachrichten aus Mauritius gibt es hier auf unserem Kanal. '
              'Bis bald!', '', szene_platzhalter),
]

TEXTE: dict[str, dict[int, str]] = {'en': {}, 'fr': {}}  # folgen nach der Freigabe der deutschen Tonspur
UI: dict[str, dict[str, str]] = {'en': {}, 'fr': {}}

QUELLEN = [
    ('Defimedia – Érosion : jusqu\'où retenir la mer ? (23.8.2026)',
     'https://defimedia.info/erosion-jusquou-retenir-la-mer'),
    ("L'Express/allAfrica – Un littoral qui recule, un pays face à ses choix (25.4.2026)",
     'https://fr.allafrica.com/stories/202604250220.html'),
    ("L'Express/allAfrica – Tamarin : comment la nature change la plage (6.5.2026)",
     'https://fr.allafrica.com/stories/202605060648.html'),
    ("L'Express/allAfrica – Des solutions pour renforcer la résilience des zones côtières (5.7.2026)",
     'https://fr.allafrica.com/stories/202607060577.html'),
    ("AFD – Financer l'étude du littoral de Maurice et de Rodrigues",
     'https://www.afd.fr/fr/carte-des-projets/financer-letude-du-littoral-de-maurice-et-de-rodrigues'),
    ('Foto: Flic-en-Flac beach, Benoît Prieur (CC0)',
     'https://commons.wikimedia.org/wiki/File:Flic-en-Flac_beach,_March_2020_(4).jpg'),
]

VORSCHAU_FOTO = None  # folgt mit den Vorschaubildern
VORSCHAU: dict = {}
FOTO_SEITE = 'https://commons.wikimedia.org/wiki/File:Flic-en-Flac_beach,_March_2020_(4).jpg'
YOUTUBE: dict = {}  # folgt mit dem Upload
