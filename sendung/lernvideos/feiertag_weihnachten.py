"""
Short „Weihnachten auf Mauritius: Fest im Hochsommer“ (Dossier Feiertage, Teil 1 der Feiertags-Shorts).
Hochformat, bis 90 s. Grundlage ist allein der Eintrag „weihnachten“ im Dossier Feiertage.
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt

from PIL import Image

import lernvideo as lv
from lernvideo import Szene, leinwand, zu_pil

STAMM = 'lernvideo-feiertag-weihnachten'
STAND_DATUM = dt.date(2026, 11, 29)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/feiertage#feiertag-weihnachten'


def platzhalter(t: float, s: Szene) -> Image.Image:
    """Vorläufig, bis die Animation nach Freigabe des Tons entsteht."""
    fl, _ = leinwand()
    return zu_pil(fl)


SZENEN = [
    Szene(1, 'Weihnachten auf Mauritius, ein Fest im Hochsommer.', '', platzhalter),
    Szene(2, 'Weihnachten feiert die Geburt Jesu Christi. Es ist eines der wichtigsten Feste der Christen.',
          'Wikipedia', platzhalter),
    Szene(3, 'Die Vorbereitung beginnt mit dem Advent, gefeiert wird am 25. Dezember.', 'Wikipedia', platzhalter),
    Szene(4, 'Mauritius liegt auf der Südhalbkugel, dort ist im Dezember Hochsommer.', 'Dossier Feiertage',
          platzhalter, pause_nach=1.2),
    Szene(5, 'Rund 398.000 Menschen im Land sind Christen, das sind 32,3 Prozent. Die meisten, rund 308.000, '
             'sind katholisch.', 'Statistics Mauritius, Volkszählung 2022', platzhalter),
    Szene(6, 'Gefeiert wird aber weit über die christliche Gemeinschaft hinaus.', 'Dossier Feiertage', platzhalter,
          pause_nach=1.2),
    Szene(7, 'Die Hauptkirche der Katholiken ist die Kathedrale Saint-Louis in Port-Louis, Bischofssitz seit 1847. '
             'Dort und in den anderen Kirchen gibt es Weihnachtsmessen.', 'allAfrica', platzhalter),
    Szene(8, 'Im Dezember gibt es große Märkte, etwa am Caudan Waterfront.', 'Expat.com', platzhalter,
          pause_nach=1.2),
    Szene(9, 'Am Feiertag haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, bekommt '
             'mindestens den doppelten Lohn.', "Workers' Rights Act 2019", platzhalter, pause_nach=1.2),
    Szene(10, 'Weihnachten ist jedes Jahr am 25. Dezember. Alle Feiertage finden Sie im Dossier auf '
              'gazet.morisyen.de.', 'Büro des Premierministers', platzhalter, pause_nach=1.4),
]

TEXTE = {
    'en': {
        1: 'Christmas in Mauritius, a midsummer feast.',
        2: 'Christmas celebrates the birth of Jesus Christ. It is one of the most important Christian festivals.',
        3: 'Preparation begins with Advent, and Christmas is celebrated on 25 December.',
        4: 'Mauritius lies in the southern hemisphere, where December is high summer.',
        5: 'Around 398,000 people in the country are Christians, or 32.3 percent. Most of them, around 308,000, '
           'are Catholic.',
        6: 'But it is celebrated well beyond the Christian community.',
        7: "The main Catholic church is Saint-Louis Cathedral in Port Louis, a bishop's seat since 1847. "
           'Christmas masses are held there and in the other churches.',
        8: 'In December there are big markets, for example at Caudan Waterfront.',
        9: 'On the public holiday, government offices, schools and bank branches are closed. Anyone who has to '
           'work gets at least double pay.',
        10: 'Christmas is on 25 December every year. You can find all public holidays in the explainer at '
            'gazet.morisyen.de.',
    },
    'fr': {
        1: 'Noël à Maurice, une fête en plein été.',
        2: "Noël célèbre la naissance de Jésus-Christ. C'est l'une des plus grandes fêtes chrétiennes.",
        3: "La préparation commence avec l'Avent, et la fête a lieu le 25 décembre.",
        4: "Maurice se trouve dans l'hémisphère sud, où décembre est en plein été.",
        5: 'Environ 398 000 personnes dans le pays sont chrétiennes, soit 32,3 pour cent. La plupart, quelque '
           '308 000, sont catholiques.',
        6: 'Mais la fête est célébrée bien au-delà de la communauté chrétienne.',
        7: 'La principale église catholique est la cathédrale Saint-Louis à Port-Louis, siège épiscopal depuis '
           '1847. Des messes de Noël y sont célébrées, comme dans les autres églises.',
        8: 'En décembre ont lieu de grands marchés, par exemple au Caudan Waterfront.',
        9: 'Les jours fériés, les administrations, les écoles et les agences bancaires sont fermées. Qui doit '
           'travailler est payé au moins le double.',
        10: 'Noël tombe chaque année le 25 décembre. Tous les jours fériés sont dans le dossier sur '
            'gazet.morisyen.de.',
    },
}

UI: dict[str, dict[str, str]] = {'en': {}, 'fr': {}}

QUELLEN = [
    'Wikipedia – Christmas: https://en.wikipedia.org/wiki/Christmas',
    'Statistics Mauritius – 2022 Housing and Population Census, Vol. II: '
    'https://statsmauritius.govmu.org/Documents/Census_and_Surveys/Census2022/HPC_TR_Vol2_Demography_Yr22.pdf',
    'allAfrica – Kathedrale Saint-Louis: https://fr.allafrica.com/stories/202508270483.html',
    'Expat.com – Réveillon à Maurice: '
    'https://www.expat.com/fr/expat-mag/12252-votre-premier-reveillon-a-maurice-idees-et-bons-plans-pour-les-fetes.html',
    "Workers' Rights Act 2019 (konsolidiert, Stand 9. August 2025): https://labour.govmu.org/",
    'Büro des Premierministers – Public Holidays 2027: https://pmo.govmu.org/Communique/Public_Holidays_2027.pdf',
]
