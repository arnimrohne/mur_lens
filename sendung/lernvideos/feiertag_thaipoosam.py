"""
Short „Thaipoosam Cavadee: das Fest der Tamilen auf Mauritius“ (Dossier Feiertage, Teil 3 der Feiertags-Shorts).
Hochformat, bis 90 s. Grundlage ist der Eintrag „thaipoosam-cavadee“ im Dossier Feiertage (Stand 27.12.2026).
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt

from PIL import Image

import erzeuge_sendung as es
from lernvideo import Szene, leinwand, text, zu_pil

STAMM = 'lernvideo-feiertag-thaipoosam'
STAND_DATUM = dt.date(2026, 12, 27)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/feiertage#feiertag-thaipoosam-cavadee'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe


def platzhalter(t: float, s: Szene) -> Image.Image:
    """Vorläufiges Bild, bis die Szene gezeichnet ist (der Ton wird vorher freigegeben)."""
    fl, _ = leinwand()
    bild = zu_pil(fl)
    text(bild, (MITTE, 900), f'Szene {s.nr}', es.titel_schrift(96), anker='ma')
    return bild


SZENEN = [
    Szene(1, 'Thaipoosam Cavadee, das wichtigste Fest der Tamilen auf Mauritius.', '', platzhalter),
    Szene(2, 'Es feiert den Sieg des Gottes Murugan über den Dämon Surapadman.', 'Dossier Feiertage', platzhalter),
    Szene(3, 'Gefeiert wird am Vollmond im tamilischen Monat Thai.', 'Dossier Feiertage', platzhalter,
          pause_nach=1.2),
    Szene(4, 'Zehn Tage vorher wird am Tempel eine Fahne gehisst. Die Gläubigen fasten, beten und schlafen auf dem '
             'Boden.', 'Le Mauricien', platzhalter),
    Szene(5, 'Sie tragen den Cavadee, einen geschmückten Bogen aus Holz und Bambus, und bitten Murugan um Hilfe, '
             'oft für kranke Angehörige.', 'Le Mauricien', platzhalter),
    Szene(6, 'Am Festtag baden sie im Fluss und ziehen barfuß, oft schweigend, zum Tempel.', 'Defimedia', platzhalter),
    Szene(7, 'Manche durchstechen Zunge und Körper mit kleinen Lanzen. Am Tempel wird Milch über Murugans Statue '
             'gegossen.', 'Le Mauricien', platzhalter),
    Szene(8, 'Die größte Prozession führt zum Kovil Montagne.', 'Dossier Feiertage', platzhalter),
    Szene(9, 'Die meisten Tamilen kamen nach 1835 als Vertragsarbeiter. Ein Viertel aller indischen '
             'Vertragsarbeiter kam aus der Region Madras.', 'Dossier Feiertage', platzhalter),
    Szene(10, '2022 gaben rund 64.000 Menschen Tamil oder Tamil Hindu als Religion an.',
          'Statistics Mauritius, Volkszählung 2022', platzhalter),
    Szene(11, 'Am Feiertag haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, bekommt '
              'mindestens den doppelten Lohn.', "Workers' Rights Act 2019", platzhalter, pause_nach=1.2),
    Szene(12, '2027 fällt das Fest auf Freitag, den 22. Januar. Alle Feiertage finden Sie im Dossier auf '
              'gazet.morisyen.de.', 'Büro des Premierministers', platzhalter, pause_nach=1.4),
]

# Sprecherstimme Deutsch wie beim Neujahr-Short: ElevenLabs „Helmut – Clear and Confident“; EN/FR Piper.
ELEVENLABS = {'de': 'Cqbq4nsuUe1we6J45miU'}
ELEVENLABS_EINSTELLUNGEN = {'speed': 1.10}  # ausnahmsweise schneller als bei Neujahr (1,06), damit es bei rund 90 s bleibt
# Helmut spricht „Cavadee“ sonst wie „Kawadé“; auf Mauritius sagt man „Kawadi“ (Kavadi)
ELEVENLABS_SPRECHEN = {'de': {'Cavadee': 'Kawadi', '64.000': 'vierundsechzigtausend'}}  # Zahl las er falsch
