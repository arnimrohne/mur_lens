"""
Short „Neujahr auf Mauritius: ein Fest für alle“ (Dossier Feiertage, Teil 2 der Feiertags-Shorts).
Hochformat, bis 90 s. Grundlage ist allein der Eintrag „neujahr“ im Dossier Feiertage (Stand 25.12.2026).
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt

from PIL import Image

import erzeuge_sendung as es
from lernvideo import Szene, leinwand, text, zu_pil

STAMM = 'lernvideo-feiertag-neujahr'
STAND_DATUM = dt.date(2026, 12, 25)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/feiertage#feiertag-neujahr'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe


def platzhalter(t: float, s: Szene) -> Image.Image:
    """Vorläufiges Bild, bis die Szene gezeichnet ist (der Ton wird vorher freigegeben)."""
    fl, _ = leinwand()
    bild = zu_pil(fl)
    text(bild, (MITTE, 900), f'Szene {s.nr}', es.titel_schrift(96), anker='ma')
    return bild


SZENEN = [
    Szene(1, 'Neujahr auf Mauritius, ein Fest für alle.', '', platzhalter),
    Szene(2, 'Neujahr folgt dem gregorianischen Kalender. Am 1. Januar beginnt das neue Jahr.',
          'Dossier Feiertage', platzhalter),
    Szene(3, 'Mauritius gönnt sich dafür zwei Feiertage, den 1. und den 2. Januar.', 'Dossier Feiertage',
          platzhalter),
    Szene(4, 'Es ist eines der wenigen Feste, die alle Gemeinschaften der Insel gemeinsam feiern.',
          'Dossier Feiertage', platzhalter),
    Szene(5, 'Der Jahreswechsel fällt in den Südsommer.', 'Dossier Feiertage', platzhalter, pause_nach=1.2),
    Szene(6, 'Viele Familien verbringen die Silvesternacht zusammen.', 'Dossier Feiertage', platzhalter),
    Szene(7, 'Viele feiern am Strand, etwa in Albion. Manche bauen ihr Zelt schon am 30. Dezember auf.',
          "L'Express", platzhalter, pause_nach=1.2),
    Szene(8, 'Um Mitternacht gibt es überall auf der Insel Feuerwerk. Viele Hotels veranstalten eigene.',
          "L'Express", platzhalter),
    Szene(9, 'In Grand-Baie wird das Feuerwerk oft von Booten abgeschossen.', "L'Express", platzhalter),
    Szene(10, 'Von der Citadelle über Port-Louis sieht man mehrere Feuerwerke gleichzeitig.', "L'Express",
          platzhalter, pause_nach=1.2),
    Szene(11, 'Die Polizei ist in dieser Nacht verstärkt unterwegs. Die Feuerwehr hatte zum Jahreswechsel 2026 '
              'mehr als 250 Kräfte im Einsatz.', "L'Express", platzhalter, pause_nach=1.2),
    Szene(12, 'An beiden Feiertagen haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, '
              'bekommt mindestens den doppelten Lohn.', "Workers' Rights Act 2019", platzhalter, pause_nach=1.2),
    Szene(13, 'Neujahr ist jedes Jahr am 1. und 2. Januar. Alle Feiertage finden Sie im Dossier auf '
              'gazet.morisyen.de.', 'Büro des Premierministers', platzhalter, pause_nach=1.4),
]

# Sprecherstimme Deutsch: ElevenLabs „Helmut – Clear and Confident“ (Stimmenbibliothek, Nachrichtenstil),
# gewählt am 26.12.2026 statt Piper/Thorsten. EN/FR vorerst Piper wie bei Weihnachten.
ELEVENLABS = {'de': 'Cqbq4nsuUe1we6J45miU'}
ELEVENLABS_EINSTELLUNGEN = {'speed': 1.06}  # Helmut spricht ruhig; so bleibt das Short unter 90 s
