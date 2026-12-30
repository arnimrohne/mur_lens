"""
Short „Chinesisches Frühlingsfest: das Neujahr der Sino-Mauritier“ (Dossier Feiertage, Teil 4 der Feiertags-Shorts).
Hochformat, rund 90 s. Grundlage ist der Eintrag „fruehlingsfest“ im Dossier Feiertage (Stand 30.12.2026).
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt

from PIL import Image

import erzeuge_sendung as es
from lernvideo import Szene, leinwand, text, zu_pil

STAMM = 'lernvideo-feiertag-fruehlingsfest'
STAND_DATUM = dt.date(2026, 12, 30)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/feiertage#feiertag-fruehlingsfest'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe


def platzhalter(t: float, s: Szene) -> Image.Image:
    """Vorläufiges Bild, bis die Szene gezeichnet ist (der Ton wird vorher freigegeben)."""
    fl, _ = leinwand()
    bild = zu_pil(fl)
    text(bild, (MITTE, 900), f'Szene {s.nr}', es.titel_schrift(96), anker='ma')
    return bild


SZENEN = [
    Szene(1, 'Das chinesische Frühlingsfest, das Neujahr der Sino-Mauritier.', '', platzhalter),
    Szene(2, 'Es folgt dem chinesischen Mondkalender.', 'Dossier Feiertage', platzhalter),
    Szene(3, 'Vor dem Fest wird das Haus geputzt, alte Sachen kommen weg. Dekoration und Kleidung sind rot, die '
             'Farbe des Glücks.', "L'Express", platzhalter),
    Szene(4, 'Am Vorabend isst die ganze Familie zusammen. Danach vertreiben Knallkörper die bösen Geister.',
          "L'Express", platzhalter),
    Szene(5, 'Am Morgen beten viele in den Pagoden, etwa in der Pagode Kwan Tee in Port-Louis.', "L'Express",
          platzhalter),
    Szene(6, 'Die Älteren schenken den Kindern rote Umschläge mit Geld, die Fung Pao.', "L'Express", platzhalter),
    Szene(7, 'Freunde und Nachbarn bekommen Gato lasir, den Wachskuchen.', "L'Express", platzhalter),
    Szene(8, 'Der Löwentanz soll Glück und Schutz bringen. Vorher werden die Augen neuer Löwen rot bemalt.',
          "L'Express", platzhalter, pause_nach=1.2),
    Szene(9, 'Die ersten Chinesen kamen in den 1780er-Jahren aus Kanton. Mauritius ist das einzige Land Afrikas, in '
             'dem das Fest Feiertag ist.', 'Dossier Feiertage', platzhalter, pause_nach=1.2),
    Szene(10, 'Am Feiertag haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, bekommt '
              'mindestens den doppelten Lohn.', "Workers' Rights Act 2019", platzhalter, pause_nach=1.2),
    Szene(11, 'Im Jahr 2027 fällt das Fest auf Samstag, den 6. Februar. Dann beginnt das Jahr der Ziege. Alle '
              'Feiertage finden Sie im Dossier auf gazet.morisyen.de.', 'Büro des Premierministers', platzhalter,
          pause_nach=1.4),
]

# Deutsch spricht die Standardstimme Helmut (lernvideo.STANDARD_ELEVENLABS); gesprochene Schreibweisen:
ELEVENLABS_SPRECHEN = {'de': {'2027': 'Zweitausendsiebenundzwanzig', '1780er-Jahren': 'siebzehnhundertachtziger Jahren'}}
