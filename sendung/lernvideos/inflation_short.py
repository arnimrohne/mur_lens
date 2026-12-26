"""
Short „Warum steigen die Preise wieder schneller?“ (Dossier Preise, Inflation und Rupie, Stand 25.12.2026),
Hochformat 1080 × 1920, knapp eine Minute. Grundlage sind allein Angaben aus dem Dossier.
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt

import cairo
from PIL import Image

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import HELL, L, ROT, Szene, T, WASSER, leinwand, phase, runde_box, text, zahl_de, zu_pil
from lernvideos.strom import GELB, GELB_PIL, MINT_PIL, ROT_PIL, kasten, passend
from lernvideos.wasser_short import pfeil_hoch

STAMM = 'lernvideo-inflation-short'
STAND_DATUM = dt.date(2026, 12, 25)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/inflation-rupie#kurz'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe

# Einsatzzeiten der Grafiken je Szene (Sekunden ab Szenenbeginn, an der deutschen Tonspur); lernvideo.T bildet sie über
# ANKER auf EN/FR ab.
CUES: dict[int, list[float]] = {
    1: [0.5, 1.5, 2.6],
    2: [0.5, 2.5, 6.2],
    3: [0.5, 1.3, 4.3, 5.2, 6.1],
    4: [0.5, 2.7, 4.0],
    5: [0.5, 2.9, 4.4],
    6: [0.5, 2.8, 3.1],
    7: [0.5, 3.2, 4.2],
    8: [0.5, 1.1, 1.6],
}


def Z(s: Szene, i: int) -> float:
    return T(s, CUES[s.nr][i])


def pzt(wert: float, vorzeichen: str = '', stellen: int = 1) -> str:
    zahl = zahl_de(wert, stellen)
    return f'{vorzeichen}{zahl}%' if lv.SPRACHE == 'en' else f'{vorzeichen}{zahl} %'


def mono_passend(bild, xy, inhalt, breite, groesse, farbe, anker='ma', a=1.0):
    passend(bild, xy, inhalt, breite, groesse, farbe, anker, a, schrift=lambda g: es.mono(g, True))


def kopf(bild: Image.Image, inhalt: str, t: float, start: float, y: int = 250, farbe=es.HELLBLAU) -> None:
    mono_passend(bild, (MITTE, y), L(inhalt), 860, 34, farbe, 'ma', phase(t, start, 0.5))


def balken(c: cairo.Context, xm: float, basis: float, hoehe: float, breite: float, p: float, farbe) -> None:
    if p <= 0:
        return
    c.set_source_rgba(*farbe, 0.95)
    runde_box(c, xm - breite / 2, basis - hoehe * p, breite, hoehe * p + 0.01, 14)
    c.fill()


def grosse_zahl(t: float, s: Szene, kopfzeile: str, zahl: str, zeile1: str, zeile2: str, farbe_pil, akzent,
                pfeil: str = '') -> Image.Image:
    """Eine große Kennzahl im Kasten: Kopfzeile, Zahl, zwei Zeilen darunter; cues = (Kopf, Zahl, Zeile 2)."""
    fl, c = leinwand()
    p, q = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5)
    kasten(c, 100, 420, 880, 640, p, akzent)
    if pfeil:
        pfeil_hoch(c, MITTE, 1240, 170, q, hoch=(pfeil == 'hoch'), farbe=akzent)
    bild = zu_pil(fl)
    kopf(bild, kopfzeile, t, Z(s, 0), 250)
    passend(bild, (MITTE, 520), zahl, 800, 210, farbe_pil, 'ma', p)
    passend(bild, (MITTE, 800), L(zeile1), 800, 64, es.WEISS, 'ma', p)
    passend(bild, (MITTE, 920), L(zeile2), 800, 40, es.HELLBLAU, 'ma', q, schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 1: Titel

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    for i, (wert, farbe) in enumerate([(4.0, WASSER), (4.9, WASSER), (6.4, WASSER), (6.5, ROT)]):
        balken(c, MITTE - 240 + i * 160, 900, wert * 78, 110, phase(t, Z(s, 0) + i * 0.25, 0.6), farbe)
    bild = zu_pil(fl)
    passend(bild, (MITTE, 1010), L('Warum steigen'), 900, 96, es.WEISS, 'ma', phase(t, Z(s, 1), 0.5))
    passend(bild, (MITTE, 1130), L('die Preise'), 900, 96, ROT_PIL, 'ma', phase(t, Z(s, 1), 0.5))
    passend(bild, (MITTE, 1250), L('wieder schneller?'), 900, 96, ROT_PIL, 'ma', phase(t, Z(s, 2), 0.5))
    mono_passend(bild, (MITTE, 1420), L('MAURITIUS · STAND: 25. DEZEMBER 2026'), 860, 30, es.HELLBLAU, 'ma',
                 phase(t, Z(s, 2), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 2: 6,5 % nach 4,0 %

def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa, pb = phase(t, Z(s, 2), 0.8), phase(t, Z(s, 1), 0.8)
    basis = 1180
    balken(c, 300, basis, 4.0 * 100, 260, pa, WASSER)
    balken(c, 740, basis, 6.5 * 100, 260, pb, ROT)
    c.set_source_rgba(*HELL, 0.6)
    c.set_line_width(4)
    c.move_to(120, basis + 2)
    c.line_to(920, basis + 2)
    c.stroke()
    bild = zu_pil(fl)
    kopf(bild, 'TEUERUNG IM JAHRESVERGLEICH', t, Z(s, 0), 250)
    passend(bild, (300, basis - 400 - 110), pzt(4.0), 300, 84, es.WEISS, 'ma', min(1, pa * 2))
    passend(bild, (740, basis - 650 - 110), pzt(6.5), 300, 84, ROT_PIL, 'ma', min(1, pb * 2))
    mono_passend(bild, (300, basis + 30), L('NOV. 2025'), 300, 34, es.HELLBLAU, 'ma', min(1, pa * 2))
    mono_passend(bild, (740, basis + 30), L('NOV. 2026'), 300, 34, es.WEISS, 'ma', min(1, pb * 2))
    return bild


# ----------------------------------------------------------------- Szene 3: eine Insel, die viel einführt

def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    p1, p2, p3 = phase(t, Z(s, 2), 0.5), phase(t, Z(s, 3), 0.5), phase(t, Z(s, 4), 0.5)
    kasten(c, 100, 440, 420, 220, p1, GELB)
    kasten(c, 560, 440, 420, 220, p2, GELB)
    pfeil_hoch(c, MITTE, 800, 150, p3, hoch=False, farbe=HELL)
    kasten(c, 100, 940, 880, 280, p3, ROT)
    bild = zu_pil(fl)
    kopf(bild, 'EINE INSEL, DIE VIEL EINFÜHRT', t, Z(s, 0), 250)
    mono_passend(bild, (MITTE, 330), L('WAREN UND ENERGIE KOMMEN VON AUSSEN'), 860, 28, GELB_PIL, 'ma',
                 phase(t, Z(s, 1), 0.5))
    passend(bild, (310, 550), L('Öl teurer'), 360, 56, es.WEISS, 'mm', p1)
    passend(bild, (770, 550), L('Fracht teurer'), 360, 56, es.WEISS, 'mm', p2)
    passend(bild, (MITTE + 20, 1030), L('Preise auf der Insel'), 800, 64, ROT_PIL, 'ma', p3)
    passend(bild, (MITTE + 20, 1130), L('steigen direkt mit'), 800, 44, es.WEISS, 'ma', p3, schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szenen 4 bis 7: je eine Kennzahl

def szene_04(t: float, s: Szene) -> Image.Image:
    return grosse_zahl(t, s, 'TREIBSTOFFE', pzt(17.5, '+ '), 'Treibstoffe', 'Oktober 2026, im Jahresvergleich',
                       ROT_PIL, ROT)


def szene_05(t: float, s: Szene) -> Image.Image:
    return grosse_zahl(t, s, 'DIE WÄHRUNG', pzt(3.4, '− '), 'Rupie zum US-Dollar', 'Januar bis November 2026',
                       ROT_PIL, ROT, pfeil='tief')


def szene_06(t: float, s: Szene) -> Image.Image:
    return grosse_zahl(t, s, 'DIE NOTENBANK REAGIERT', pzt(5, stellen=0), 'Leitzins', 'seit November 2026',
                       GELB_PIL, GELB, pfeil='hoch')


def szene_07(t: float, s: Szene) -> Image.Image:
    return grosse_zahl(t, s, 'PROGNOSE DER NOTENBANK', pzt(5.5), 'Inflation 2027', 'erwartet: rund 5,5 Prozent',
                       MINT_PIL, WASSER)


# ----------------------------------------------------------------- Szene 8: Schlusskarte

def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    schluss = phase(t, Z(s, 0), 0.6)
    c.set_source_rgba(*GELB, schluss)
    runde_box(c, MITTE - 60, 1180, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    logo = es.logo_weiss(220, round(schluss, 2))
    bild.paste(logo, (MITTE - 110, 560), logo)
    text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=phase(t, Z(s, 1), 0.6))
    passend(bild, (MITTE, 980), L('Dossier Preise, Inflation und Rupie'), 900, 44, es.HELLBLAU, 'ma',
            phase(t, Z(s, 1), 0.6), schrift=es.text_schrift)
    text(bild, (MITTE, 1060), L('Stand: 25.12.2026').upper(), es.mono(28, True), GELB_PIL, 'ma', phase(t, Z(s, 2), 0.6))
    return bild


SZENEN = [
    Szene(1, 'Auf Mauritius steigen die Preise wieder schneller.', '', szene_01),
    Szene(2, 'Im November lag die Teuerung bei 6,5 Prozent. Ein Jahr zuvor waren es 4,0 Prozent.', 'ION News',
          szene_02, pause_nach=1.2),
    Szene(3, 'Die Insel führt viele Waren und ihre Energie ein. Teures Öl und teure Fracht kommen deshalb direkt an.',
          'ION News', szene_03),
    Szene(4, 'Im Oktober kosteten Treibstoffe 17,5 Prozent mehr als ein Jahr zuvor.', 'ION News', szene_04,
          pause_nach=1.2),
    Szene(5, 'Dazu hat die Rupie von Januar bis November 3,4 Prozent zum Dollar verloren.', 'Défi Media', szene_05,
          pause_nach=1.2),
    Szene(6, 'Die Notenbank hat den Leitzins auf 5 Prozent angehoben.', 'ION News', szene_06),
    Szene(7, 'Für 2027 erwartet sie rund 5,5 Prozent Inflation.', 'ION News', szene_07, pause_nach=1.2),
    Szene(8, 'Mehr im Dossier auf gazet.morisyen.de.', '', szene_08, pause_nach=1.4),
]

TEXTE = {
    'en': {
        1: 'In Mauritius, prices are rising faster again.',
        2: 'In November, inflation stood at 6.5 percent. A year earlier, it was 4.0 percent.',
        3: 'The island imports many of its goods and its energy. So costly oil and freight are felt directly.',
        4: 'In October, fuel cost 17.5 percent more than a year earlier.',
        5: 'On top of that, the rupee lost 3.4 percent against the dollar from January to November.',
        6: 'The central bank has raised its key rate to 5 percent.',
        7: 'For 2027, it expects inflation of around 5.5 percent.',
        8: 'More in our explainer at gazet.morisyen.de.',
    },
    'fr': {
        1: 'À Maurice, les prix augmentent de nouveau plus vite.',
        2: "En novembre, l'inflation était de 6,5 pour cent. Un an plus tôt, elle était de 4,0 pour cent.",
        3: "L'île importe une grande partie de ses marchandises et son énergie. Le pétrole et le fret plus chers se "
           'répercutent donc directement.',
        4: "En octobre, les carburants coûtaient 17,5 pour cent de plus qu'un an plus tôt.",
        5: 'De plus, la roupie a perdu 3,4 pour cent face au dollar de janvier à novembre.',
        6: 'La banque centrale a relevé son taux directeur à 5 pour cent.',
        7: "Pour 2027, elle prévoit une inflation d'environ 5,5 pour cent.",
        8: "Plus d'informations dans notre dossier sur gazet.morisyen.de.",
    },
}
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('steigen', 'prices', 'prix'), ('wieder', 'faster', 'nouveau')],
    2: [('6', '6', '6'), ('4', '4', '4')],
    3: [('viele', 'many', 'grande'), ('kommen', 'felt', 'répercutent')],
    4: [('17', '17', '17'), ('mehr', 'more', 'plus')],
    5: [('3', '3', '3'), ('zum', 'against', 'face')],
    6: [('5', '5', '5')],
    7: [('rund', 'around', 'environ')],
}

UI_EN: dict[str, str] = {
    'Warum steigen': 'Why are prices', 'die Preise': 'rising faster', 'wieder schneller?': 'again?',
    'MAURITIUS · STAND: 25. DEZEMBER 2026': 'MAURITIUS · AS OF 25 DECEMBER 2026',
    'TEUERUNG IM JAHRESVERGLEICH': 'INFLATION, YEAR ON YEAR', 'NOV. 2025': 'NOV 2025', 'NOV. 2026': 'NOV 2026',
    'EINE INSEL, DIE VIEL EINFÜHRT': 'AN ISLAND THAT IMPORTS A LOT',
    'WAREN UND ENERGIE KOMMEN VON AUSSEN': 'GOODS AND ENERGY COME FROM ABROAD',
    'Öl teurer': 'Costlier oil', 'Fracht teurer': 'Costlier freight', 'Preise auf der Insel': 'Prices on the island',
    'steigen direkt mit': 'rise along with them',
    'TREIBSTOFFE': 'FUEL', 'Treibstoffe': 'Fuel', 'Oktober 2026, im Jahresvergleich': 'October 2026, year on year',
    'DIE WÄHRUNG': 'THE CURRENCY', 'Rupie zum US-Dollar': 'Rupee against the US dollar',
    'Januar bis November 2026': 'January to November 2026',
    'DIE NOTENBANK REAGIERT': 'THE CENTRAL BANK RESPONDS', 'Leitzins': 'Key rate',
    'seit November 2026': 'since November 2026',
    'PROGNOSE DER NOTENBANK': "THE CENTRAL BANK'S FORECAST", 'Inflation 2027': 'Inflation in 2027',
    'erwartet: rund 5,5 Prozent': 'expected: around 5.5 percent',
    'Dossier Preise, Inflation und Rupie': 'Explainer: prices, inflation and the rupee',
    'Stand: 25.12.2026': 'As of 25 Dec 2026',
}
UI_FR: dict[str, str] = {
    'Warum steigen': 'Pourquoi les prix', 'die Preise': 'montent-ils', 'wieder schneller?': 'plus vite ?',
    'MAURITIUS · STAND: 25. DEZEMBER 2026': 'MAURICE · SITUATION AU 25 DÉCEMBRE 2026',
    'TEUERUNG IM JAHRESVERGLEICH': 'INFLATION SUR UN AN', 'NOV. 2025': 'NOV. 2025', 'NOV. 2026': 'NOV. 2026',
    'EINE INSEL, DIE VIEL EINFÜHRT': 'UNE ÎLE QUI IMPORTE BEAUCOUP',
    'WAREN UND ENERGIE KOMMEN VON AUSSEN': "MARCHANDISES ET ÉNERGIE VIENNENT DE L'EXTÉRIEUR",
    'Öl teurer': 'Pétrole plus cher', 'Fracht teurer': 'Fret plus cher', 'Preise auf der Insel': "Les prix sur l'île",
    'steigen direkt mit': 'suivent directement',
    'TREIBSTOFFE': 'CARBURANTS', 'Treibstoffe': 'Carburants', 'Oktober 2026, im Jahresvergleich': 'octobre 2026, sur un an',
    'DIE WÄHRUNG': 'LA MONNAIE', 'Rupie zum US-Dollar': 'Roupie face au dollar américain',
    'Januar bis November 2026': 'janvier à novembre 2026',
    'DIE NOTENBANK REAGIERT': 'LA BANQUE CENTRALE RÉAGIT', 'Leitzins': 'Taux directeur',
    'seit November 2026': 'depuis novembre 2026',
    'PROGNOSE DER NOTENBANK': 'PRÉVISION DE LA BANQUE CENTRALE', 'Inflation 2027': 'Inflation en 2027',
    'erwartet: rund 5,5 Prozent': 'prévue : environ 5,5 pour cent',
    'Dossier Preise, Inflation und Rupie': 'Dossier : prix, inflation et roupie',
    'Stand: 25.12.2026': 'Situation au 25.12.2026',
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
    ('ION News – Preise November 2026',
     'https://ionnews.mu/inflation-lipc-grimpe-en-novembre-la-biere-et-les-credits-immobiliers-pesent-davantage/'),
    ('ION News – Geldpolitik-Bericht',
     'https://ionnews.mu/rapport-sur-la-politique-monetaire-la-bom-prevoit-une-inflation-globale-de-55-en-2027/'),
    ('ION News – Bankzinsen',
     'https://ionnews.mu/les-clients-ressentiront-la-hausse-du-taux-dinteret-sur-les-prets-bancaires-a-la-fin-du-mois-de-novembre/'),
    ('Défi Media – Rupie und Börse',
     'https://defimedia.info/face-ses-pairs-africains-maurice-sa-monnaie-plie-sa-bourse-en-recul'),
]


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: vier steigende Säulen, die letzte rot."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    verlauf = cairo.LinearGradient(0, 0, 0, hoehe)
    verlauf.add_color_stop_rgb(0, *lv.hex_rgb(es.NAVY))
    verlauf.add_color_stop_rgb(1, *lv.hex_rgb(es.NAVY_TIEF))
    c.set_source(verlauf)
    c.paint()
    xm, basis = breite / 2, hoehe * 0.86
    for i, (wert, farbe) in enumerate([(4.0, WASSER), (4.9, WASSER), (6.4, WASSER), (6.5, ROT)]):
        balken(c, xm - 255 + i * 170, basis, wert * hoehe * 0.105, 120, 1.0, farbe)
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Warum steigen', 'die Preise', 'wieder schneller?'],
           'zahl': '6,5 %', 'zahl_text': 'Teuerung im November', 'stand': 'STAND: DEZ. 2026', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Why are prices', 'rising faster', 'again?'],
           'zahl': '6.5%', 'zahl_text': 'inflation in November', 'stand': 'AS OF DEC 2026', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Pourquoi les', 'prix montent', 'plus vite ?'],
           'zahl': '6,5 %', 'zahl_text': "d'inflation en novembre", 'stand': 'SITUATION : DÉC. 2026', 'foto': ''},
}

YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Warum steigen die Preise auf Mauritius wieder schneller? #Shorts | Gazet Morisyen erklärt',
        'text': ('Im November 2026 lag die Teuerung auf Mauritius bei 6,5 Prozent, nach 4,0 Prozent ein Jahr zuvor. '
                 'Warum teures Öl, teure Fracht und die schwächere Rupie auf der Insel direkt ankommen, und was die '
                 'Notenbank tut.\n\n'
                 f'Stand: 25. Dezember 2026. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Inflation', 'Teuerung', 'Rupie', 'Leitzins', 'Preise', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Why are prices in Mauritius rising faster again? #Shorts | Gazet Morisyen explains',
        'text': ('In November 2026, inflation in Mauritius stood at 6.5 percent, up from 4.0 percent a year earlier. '
                 'Why costly oil, costly freight and a weaker rupee are felt directly on the island, and what the '
                 'central bank is doing.\n\n'
                 f'As of 25 December 2026. All figures, sources and latest news in our explainer:\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'inflation', 'cost of living', 'rupee', 'key rate', 'prices', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Pourquoi les prix montent-ils plus vite à Maurice ? #Shorts | Gazet Morisyen explique',
        'text': ("En novembre 2026, l'inflation à Maurice était de 6,5 pour cent, contre 4,0 pour cent un an plus tôt. "
                 "Pourquoi le pétrole et le fret plus chers et la roupie plus faible se répercutent directement sur "
                 "l'île, et ce que fait la banque centrale.\n\n"
                 f'Situation au 25 décembre 2026. Chiffres, sources et dernières informations dans notre dossier :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'inflation', 'vie chère', 'roupie', 'taux directeur', 'prix', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
