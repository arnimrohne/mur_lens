"""
Short „Warum fällt gerade der Strom aus?“ (Dossier energie-ceb, Stand 27.12.2026 abends), Hochformat 1080 × 1920,
rund 45 Sekunden. Grundlage sind allein Angaben aus dem Dossier. Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt

import cairo
from PIL import Image

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import HELL, L, ROT, Szene, T, WASSER, leinwand, phase, runde_box, text, zu_pil
from lernvideos.strom import GELB, GELB_PIL, MINT_PIL, ROT_PIL, haken, kasten, passend
from lernvideos.wasser_short import pfeil_hoch

STAMM = 'lernvideo-stromausfall-short'
STAND_DATUM = dt.date(2026, 12, 27)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/energie-ceb#kurz'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe

# Einsatzzeiten der Grafiken je Szene (Sekunden ab Szenenbeginn, an der deutschen Tonspur); lernvideo.T bildet sie über
# ANKER auf EN/FR ab.
CUES: dict[int, list[float]] = {
    1: [0.5, 3.7, 4.7],
    2: [0.5, 1.0, 3.8, 4.3],
    3: [0.5, 2.4, 4.1],
    4: [0.5, 2.0, 4.2],
    5: [0.5, 6.7, 9.6],
    6: [0.5, 0.8, 4.0],
    7: [0.5, 1.1, 1.6],
}


def Z(s: Szene, i: int) -> float:
    return T(s, CUES[s.nr][i])


def mono_passend(bild, xy, inhalt, breite, groesse, farbe, anker='ma', a=1.0):
    passend(bild, xy, inhalt, breite, groesse, farbe, anker, a, schrift=lambda g: es.mono(g, True))


def kopf(bild: Image.Image, inhalt: str, t: float, start: float, y: int = 250, farbe=es.HELLBLAU) -> None:
    mono_passend(bild, (MITTE, y), L(inhalt), 860, 34, farbe, 'ma', phase(t, start, 0.5))


def mw(wert: int) -> str:
    return f'{wert} MW'


# ----------------------------------------------------------------- Zeichenhilfen

def blitz(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=GELB) -> None:
    """Blitz; x, y = Mitte, g = Höhe."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*farbe, a)
    punkte = [(0.12, -0.5), (-0.28, 0.06), (-0.02, 0.06), (-0.14, 0.5), (0.3, -0.12), (0.03, -0.12), (0.22, -0.5)]
    c.move_to(x + punkte[0][0] * g, y + punkte[0][1] * g)
    for px, py in punkte[1:]:
        c.line_to(x + px * g, y + py * g)
    c.close_path()
    c.fill()
    c.restore()


def haus(c: cairo.Context, x: float, y: float, g: float, a: float, hell: bool) -> None:
    """Haus; x = Mitte, y = Boden, g = Breite. hell = Fenster leuchtet."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*HELL, (0.9 if hell else 0.35) * a)
    c.move_to(x - g * 0.56, y - g * 0.55)
    c.line_to(x, y - g * 1.0)
    c.line_to(x + g * 0.56, y - g * 0.55)
    c.close_path()
    c.fill()
    c.rectangle(x - g * 0.42, y - g * 0.55, g * 0.84, g * 0.55)
    c.fill()
    c.set_source_rgba(*(GELB if hell else lv.NAVY), a)
    c.rectangle(x - g * 0.14, y - g * 0.4, g * 0.28, g * 0.26)
    c.fill()
    c.restore()


def haeuser(c: cairo.Context, y: float, a: float, aus: float) -> None:
    """Zwei Reihen Häuser; aus = Anteil der Häuser ohne Licht (0 bis 1, blendet von links nach rechts)."""
    for i in range(8):
        x = MITTE - 330 + (i % 4) * 220
        yy = y + (i // 4) * 230
        haus(c, x, yy, 150, a, hell=not (aus * 8 > i))


# ----------------------------------------------------------------- Szene 1: Tausende ohne Strom

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, Z(s, 0), 0.5)
    haeuser(c, 560, a, phase(t, Z(s, 1), 1.2))
    bild = zu_pil(fl)
    kopf(bild, '27. DEZEMBER 2026', t, Z(s, 0), 250)
    passend(bild, (MITTE, 950), L('Tausende Haushalte'), 900, 92, es.WEISS, 'ma', phase(t, Z(s, 1), 0.5))
    passend(bild, (MITTE, 1070), L('ohne Strom'), 900, 110, ROT_PIL, 'ma', phase(t, Z(s, 2), 0.5))
    passend(bild, (MITTE, 1260), L('Warum fällt gerade der Strom aus?'), 900, 48, GELB_PIL, 'ma', phase(t, Z(s, 2), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 2: Störung in Wooton

def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    p, p1, p2 = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5), phase(t, Z(s, 3), 0.5)
    kasten(c, 100, 400, 880, 420, p, ROT)
    blitz(c, 260, 610, 260, p, GELB)
    kasten(c, 100, 920, 420, 180, p1, WASSER)
    kasten(c, 560, 920, 420, 180, p2, WASSER)
    bild = zu_pil(fl)
    kopf(bild, 'DIE URSACHE', t, Z(s, 0), 250)
    passend(bild, (420, 540), L('Umspannwerk'), 520, 60, es.WEISS, 'lm', p)
    passend(bild, (420, 630), 'Wooton', 520, 84, ROT_PIL, 'lm', p)
    passend(bild, (420, 730), L('Störung'), 520, 44, es.HELLBLAU, 'lm', p, schrift=es.text_schrift)
    passend(bild, (310, 1010), 'Vacoas', 360, 60, es.WEISS, 'mm', p1)
    passend(bild, (770, 1010), 'Curepipe', 360, 60, es.WEISS, 'mm', p2)
    mono_passend(bild, (MITTE, 1150), L('UNTER ANDEREM BETROFFEN'), 860, 28, es.HELLBLAU, 'ma', p1)
    return bild


# ----------------------------------------------------------------- Szene 3: Strom zurück, Reparatur läuft

def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa, pb = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5)
    kasten(c, 100, 420, 880, 320, pa, WASSER)
    haken(c, 230, 580, 80, pa)
    kasten(c, 100, 840, 880, 320, pb, GELB)
    blitz(c, 230, 1000, 170, pb, GELB)
    bild = zu_pil(fl)
    kopf(bild, 'AM ABEND', t, Z(s, 0), 250)
    passend(bild, (380, 540), L('Alle wieder'), 560, 64, es.WEISS, 'lm', pa)
    passend(bild, (380, 630), L('mit Strom'), 560, 64, MINT_PIL, 'lm', pa)
    passend(bild, (380, 960), L('Reparatur'), 560, 64, es.WEISS, 'lm', pb)
    passend(bild, (380, 1050), L('läuft noch'), 560, 64, GELB_PIL, 'lm', pb)
    mono_passend(bild, (MITTE, 1220), L('ANGABEN DES VERSORGERS CEB'), 860, 28, es.HELLBLAU, 'ma', pa)
    return bild


# ----------------------------------------------------------------- Szene 4: Norden, Netz überlastet

def szene_04(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa, pb = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5)
    haeuser(c, 640, pa, pa)
    kasten(c, 100, 980, 880, 300, pb, ROT)
    bild = zu_pil(fl)
    kopf(bild, 'SCHON ÜBER WEIHNACHTEN', t, Z(s, 0), 250)
    passend(bild, (MITTE, 330), L('Ausfälle im Norden'), 900, 72, es.WEISS, 'ma', pa)
    passend(bild, (MITTE + 20, 1060), L('Netz überlastet'), 800, 80, ROT_PIL, 'ma', pb)
    passend(bild, (MITTE + 20, 1180), L('bei der Hitze, laut Versorger'), 800, 42, es.HELLBLAU, 'ma', pb,
            schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 5: 606 MW Bedarf, 9 MW Reserve

def szene_05(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa, pb = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5)
    kasten(c, 100, 400, 880, 400, pa, GELB)
    kasten(c, 100, 880, 880, 400, pb, ROT)
    bild = zu_pil(fl)
    kopf(bild, '22. DEZEMBER 2026', t, Z(s, 0), 250)
    passend(bild, (MITTE + 20, 450), mw(606), 800, 170, GELB_PIL, 'ma', pa)
    passend(bild, (MITTE + 20, 680), L('Bedarf, ein Rekord'), 800, 48, es.WEISS, 'ma', pa, schrift=es.text_schrift)
    passend(bild, (MITTE + 20, 930), mw(9), 800, 170, ROT_PIL, 'ma', pb)
    passend(bild, (MITTE + 20, 1160), L('Reserve'), 800, 48, es.WEISS, 'ma', pb, schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 6: Ausblick

def szene_06(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa, pb = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5)
    kasten(c, 100, 440, 880, 560, pa, GELB)
    pfeil_hoch(c, MITTE, 1180, 190, pb, hoch=True, farbe=ROT)
    bild = zu_pil(fl)
    kopf(bild, 'UND JETZT?', t, Z(s, 0), 250, GELB_PIL)
    passend(bild, (MITTE + 20, 520), L('Ab 28. Dezember'), 800, 84, es.WEISS, 'ma', pa)
    passend(bild, (MITTE + 20, 680), L('mehr Druck'), 800, 100, ROT_PIL, 'ma', pb)
    passend(bild, (MITTE + 20, 810), L('aufs Netz erwartet'), 800, 56, es.WEISS, 'ma', pb, schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 7: Schlusskarte

def szene_07(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    schluss = phase(t, Z(s, 0), 0.6)
    c.set_source_rgba(*GELB, schluss)
    runde_box(c, MITTE - 60, 1180, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    logo = es.logo_weiss(220, round(schluss, 2))
    bild.paste(logo, (MITTE - 110, 560), logo)
    text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=phase(t, Z(s, 1), 0.6))
    passend(bild, (MITTE, 980), L('Dossier Energie und Stromversorgung'), 900, 44, es.HELLBLAU, 'ma',
            phase(t, Z(s, 1), 0.6), schrift=es.text_schrift)
    text(bild, (MITTE, 1060), L('Stand: 27.12.2026, abends').upper(), es.mono(28, True), GELB_PIL, 'ma',
         phase(t, Z(s, 2), 0.6))
    return bild


SZENEN = [
    Szene(1, 'Am 27. Dezember waren auf Mauritius Tausende Haushalte ohne Strom.', '', szene_01),
    Szene(2, 'Im Umspannwerk Wooton gab es eine Störung. Betroffen waren unter anderem Vacoas und Curepipe.',
          'Défi Media', szene_02),
    Szene(3, 'Am Abend hatten laut Versorger alle wieder Strom. Die Reparatur lief da aber noch.', 'Défi Media',
          szene_03, pause_nach=1.2),
    Szene(4, 'Schon über Weihnachten fiel im Norden der Strom aus. Laut Versorger war das Netz bei der Hitze '
             'überlastet.', 'MBC', szene_04, pause_nach=1.2),
    Szene(5, 'Wie eng es ist, zeigte der 22. Dezember. Der Bedarf erreichte einen Rekord von 606 Megawatt, die '
             'Reserve lag bei nur 9 Megawatt.', 'Défi Media', szene_05, pause_nach=1.2),
    Szene(6, 'Ab dem 28. Dezember rechnet der Versorger wieder mit mehr Druck aufs Netz.', 'Dossier', szene_06,
          pause_nach=1.2),
    Szene(7, 'Mehr im Dossier auf gazet.morisyen.de.', '', szene_07, pause_nach=1.4),
]

TEXTE = {
    'en': {
        1: 'On the 27th of December, thousands of homes in Mauritius were without power.',
        2: 'The cause was a fault at the Wooton substation. Vacoas and Curepipe were among the areas hit.',
        3: 'By the evening, the electricity board said everyone had power again. But repairs were still under way.',
        4: 'The north had already suffered cuts over Christmas. According to the board, the network was overloaded '
           'in the heat.',
        5: 'The 22nd of December showed how thin the margin is. Demand hit a record 606 megawatts, with just 9 '
           'megawatts in reserve.',
        6: 'From the 28th of December, the board expects more pressure on the grid again.',
        7: 'More in our explainer at gazet.morisyen.de.',
    },
    'fr': {
        1: 'Le 27 décembre, des milliers de foyers mauriciens étaient privés de courant.',
        2: 'En cause, une panne à la sous-station de Wooton. Curepipe et Vacoas, notamment, ont été touchées.',
        3: 'Le soir, selon le CEB, tout le monde avait retrouvé le courant. Mais les réparations se poursuivaient.',
        4: 'À Noël, déjà, des coupures avaient frappé le Nord. Selon le CEB, le réseau était surchargé à cause de la '
           'chaleur.',
        5: 'Le 22 décembre a montré combien la marge est mince. La demande a atteint un record de 606 mégawatts, avec '
           'seulement 9 mégawatts de réserve.',
        6: "À partir du 28 décembre, le CEB s'attend de nouveau à plus de pression sur le réseau.",
        7: "Plus d'informations dans notre dossier sur gazet.morisyen.de.",
    },
}
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('Tausende', 'thousands', 'milliers'), ('ohne', 'without', 'privés')],
    2: [('Umspannwerk', 'fault', 'panne')],
    3: [('alle', 'everyone', 'tout')],
    4: [('Norden', 'North', 'Nord')],
    5: [('606', '600', '606'), ('9', '9', '9')],
    6: [('mehr', 'more', 'plus')],
}

UI_EN: dict[str, str] = {
    '27. DEZEMBER 2026': '27 DECEMBER 2026', 'Tausende Haushalte': 'Thousands of homes', 'ohne Strom': 'without power',
    'Warum fällt gerade der Strom aus?': 'Why is the power going out right now?',
    'DIE URSACHE': 'THE CAUSE', 'Umspannwerk': 'Substation', 'Störung': 'Fault',
    'UNTER ANDEREM BETROFFEN': 'AMONG THE AREAS HIT',
    'AM ABEND': 'BY THE EVENING', 'Alle wieder': 'Everyone has', 'mit Strom': 'power again',
    'Reparatur': 'Repairs', 'läuft noch': 'still under way', 'ANGABEN DES VERSORGERS CEB': 'ACCORDING TO THE ELECTRICITY BOARD CEB',
    'SCHON ÜBER WEIHNACHTEN': 'ALREADY OVER CHRISTMAS', 'Ausfälle im Norden': 'Power cuts in the north',
    'Netz überlastet': 'Network overloaded', 'bei der Hitze, laut Versorger': 'in the heat, the board says',
    '22. DEZEMBER 2026': '22 DECEMBER 2026', 'Bedarf, ein Rekord': 'demand, a record', 'Reserve': 'in reserve',
    'UND JETZT?': 'WHAT NEXT?', 'Ab 28. Dezember': 'From 28 December', 'mehr Druck': 'more pressure',
    'aufs Netz erwartet': 'on the grid expected',
    'Dossier Energie und Stromversorgung': 'Explainer: energy and electricity supply',
    'Stand: 27.12.2026, abends': 'As of 27 Dec 2026, evening',
}
UI_FR: dict[str, str] = {
    '27. DEZEMBER 2026': '27 DÉCEMBRE 2026', 'Tausende Haushalte': 'Des milliers de foyers', 'ohne Strom': 'sans courant',
    'Warum fällt gerade der Strom aus?': 'Pourquoi le courant saute-t-il en ce moment ?',
    'DIE URSACHE': 'LA CAUSE', 'Umspannwerk': 'Sous-station', 'Störung': 'Panne',
    'UNTER ANDEREM BETROFFEN': 'NOTAMMENT TOUCHÉES',
    'AM ABEND': 'LE SOIR', 'Alle wieder': 'Courant', 'mit Strom': 'rétabli partout',
    'Reparatur': 'Réparations', 'läuft noch': 'en cours', 'ANGABEN DES VERSORGERS CEB': 'SELON LE CEB',
    'SCHON ÜBER WEIHNACHTEN': 'DÉJÀ À NOËL', 'Ausfälle im Norden': 'Coupures dans le Nord',
    'Netz überlastet': 'Réseau surchargé', 'bei der Hitze, laut Versorger': 'à cause de la chaleur, selon le CEB',
    '22. DEZEMBER 2026': '22 DÉCEMBRE 2026', 'Bedarf, ein Rekord': 'de demande, un record', 'Reserve': 'de réserve',
    'UND JETZT?': 'ET MAINTENANT ?', 'Ab 28. Dezember': 'Dès le 28 décembre', 'mehr Druck': 'plus de pression',
    'aufs Netz erwartet': 'attendue sur le réseau',
    'Dossier Energie und Stromversorgung': "Dossier : énergie et électricité",
    'Stand: 27.12.2026, abends': 'Situation au 27.12.2026 au soir',
}
UI: dict[str, dict[str, str]] = {'en': UI_EN, 'fr': UI_FR}


def _verschoben(f, dy: int = 110):
    """Szeneninhalt etwas nach unten schieben: im oberen Drittel liegt die Kopfzeile, unten die Bedienknöpfe von YouTube."""
    def zeichne(t: float, s: Szene) -> Image.Image:
        bild = f(t, s)
        fl, _c = leinwand()
        grund = zu_pil(fl)
        grund.paste(bild.crop((0, 0, bild.width, bild.height - dy)), (0, dy))
        return grund
    return zeichne


for _sz in SZENEN:
    _sz.zeichne = _verschoben(_sz.zeichne)


QUELLEN = [
    ('Défi Media – Störung in Wooton, alle Haushalte wieder versorgt (27.12.2026)',
     'https://defimedia.info/panne-delectricite-tous-les-foyers-concernes-realimentes'),
    ('MBC – Ausfälle im Norden, überlastetes Netz',
     'https://www.mbc.mu/reportage/coupures-delectricite-dans-le-nord-le-ceb-evoque-une-surcharge-du-reseau-liee-la-forte'),
    ('Défi Media – Rekord von 606 Megawatt (22.12.2026)',
     'https://defimedia.info/electricite-un-record-de-606-megawatts-enregistre-mardi-soir'),
]


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: Häuser ohne Licht und ein Blitz."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    verlauf = cairo.LinearGradient(0, 0, 0, hoehe)
    verlauf.add_color_stop_rgb(0, *lv.hex_rgb(es.NAVY))
    verlauf.add_color_stop_rgb(1, *lv.hex_rgb(es.NAVY_TIEF))
    c.set_source(verlauf)
    c.paint()
    xm = breite / 2
    blitz(c, xm, hoehe * 0.3, hoehe * 0.42, 1.0, GELB)
    for i in range(4):
        haus(c, xm - 330 + i * 220, hoehe * 0.86, 160, 1.0, hell=(i == 3))
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Warum fällt', 'gerade der', 'Strom aus?'],
           'zahl': '9 MW', 'zahl_text': 'Reserve am 22. Dezember', 'stand': 'STAND: 27. DEZ. 2026', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Why is the', 'power going', 'out?'],
           'zahl': '9 MW', 'zahl_text': 'in reserve on 22 December', 'stand': 'AS OF 27 DEC 2026', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Pourquoi le', 'courant', 'saute-t-il ?'],
           'zahl': '9 MW', 'zahl_text': 'de réserve le 22 décembre', 'stand': 'SITUATION : 27 DÉC. 2026', 'foto': ''},
}

YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Mauritius: Warum fällt gerade der Strom aus? #Shorts | Gazet Morisyen erklärt',
        'text': ('Stromausfälle auf Mauritius: Was in Wooton passiert ist und warum das Netz gerade unter Druck '
                 'steht.\n\n'
                 f'Stand: 27. Dezember 2026, abends. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Stromausfall', 'Strom', 'CEB', 'Wooton', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Mauritius: Why is the power going out right now? #Shorts | Gazet Morisyen explains',
        'text': ('Power cuts in Mauritius: what happened at Wooton and why the grid is under pressure.\n\n'
                 f'As of the evening of 27 December 2026. All figures, sources and latest news in our explainer:\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'power cut', 'electricity', 'CEB', 'Wooton', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Maurice : pourquoi le courant saute-t-il en ce moment ? #Shorts | Gazet Morisyen explique',
        'text': ("Coupures de courant à Maurice : ce qui s'est passé à Wooton et pourquoi le réseau est sous "
                 'pression.\n\n'
                 f'Situation au 27 décembre 2026 au soir. Chiffres, sources et dernières informations dans notre dossier :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'coupure de courant', 'électricité', 'CEB', 'Wooton', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
