"""
Lernvideo „Wie funktioniert die Gesundheitsversorgung auf Mauritius?“ (Dossier gesundheit, Stand 21.12.2026).
Vorerst nur der Sprechertext (DE) für die Tonprüfung; Bilder folgen nach Freigabe des Tons.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

from PIL import Image

import lernvideo as lv
from lernvideo import Szene, zu_pil, leinwand

STAMM = 'lernvideo-gesundheit'
STAND_DATUM = dt.date(2026, 12, 21)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/gesundheit'


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    """Platzhalter, bis die Animationen nach der Freigabe des Tons gebaut werden."""
    fl, _c = leinwand()
    return zu_pil(fl)


SZENEN = [
    Szene(1, 'Die meisten Menschen auf Mauritius gehen zuerst ins staatliche Krankenhaus. Die Grundversorgung ist '
             'für sie weitgehend kostenlos.', 'Dossier', szene_platzhalter),
    Szene(2, 'Wer sich eine Privatklinik leisten kann, hat eine Alternative. Wer nicht, ist auf die staatlichen '
             'Einrichtungen angewiesen. Stand: Ende Dezember 2026.', 'Dossier', szene_platzhalter, pause_nach=1.4),
    Szene(3, 'Das System ist in Stufen aufgebaut. Es gibt Gesundheitszentren und Area Health Centres. Darüber stehen Regional- '
             'und Bezirkskrankenhäuser sowie Fachkliniken.', 'Jahresbericht 2024/25', szene_platzhalter),
    Szene(4, 'Im Juni 2024 standen 3.604 Betten zur Verfügung. Im Juni 2025 waren es 3.831.',
          'Jahresbericht 2024/25', szene_platzhalter),
    Szene(5, 'Für kostenlose Gesundheitsversorgung sieht der Haushalt 2026 bis 2027 rund 19,8 Milliarden Rupien vor. '
             'Im Haushalt davor waren es 18,5 Milliarden.', 'UN-Policy-Brief', szene_platzhalter),
    Szene(6, 'Rund 1,5 Milliarden Rupien fließen in Modernisierung und Ausbau. Darin enthalten ist der Neubau des '
             'SSRN-Krankenhauses.', 'EY-Synopsis', szene_platzhalter),
    Szene(7, 'Private Kliniken haben eigene Pläne, etwa in Curepipe und Coromandel. Wie weit diese Projekte sind, ist '
             'bisher nicht bestätigt.', 'Trade.gov', szene_platzhalter),
    Szene(8, 'Offen bleibt, wie lang die Wartezeiten für Operationen sind. Dazu gibt es bisher keine aktuellen Zahlen.',
          'offen', szene_platzhalter, pause_nach=1.4),
    Szene(9, 'Mehr dazu gibt es im Dossier auf gazet punkt morisyen punkt D E.', 'Dossier', szene_platzhalter),
]

TEXTE: dict[str, dict[int, str]] = {
    'en': {
        1: 'Most people in Mauritius go to a state hospital first. Basic care is largely free for them.',
        2: 'If you can afford a private clinic, you have an alternative. If not, you depend on state facilities. '
           'As of: end of December 2026.',
        3: 'The system is organised in tiers. There are health centres and Area Health Centres. Above them are '
           'regional and district hospitals, as well as specialist clinics.',
        4: 'In June 2024, 3,604 beds were available. In June 2025, there were 3,831.',
        5: 'For free healthcare, the 2026 to 2027 budget provides about 19.8 billion rupees. The budget before had '
           '18.5 billion.',
        6: 'About 1.5 billion rupees go into modernisation and expansion. This includes the new SSRN Hospital.',
        7: 'Private clinics have their own plans, for example in Curepipe and Coromandel. How far these projects are '
           'has not yet been confirmed.',
        8: 'What remains open is how long the waiting times for surgery are. There are no current figures yet.',
        9: 'More on this is available in the dossier at gazet.morisyen.de.',
    },
}
ANKER: dict[int, list[tuple[str, str, str]]] = {}
