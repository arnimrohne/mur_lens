"""
Short „Verschwindet Mauritius' Traumküste?“ (Dossier Küstenerosion), Hochformat 1080 × 1920, rund eine Minute.
Grundlage ist allein das Dossier Küstenerosion (Stand 1.12.2026); es gibt keine neueren Angaben.
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image, ImageDraw

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import HELL, L, ROT, Szene, T, WASSER, WEISS, leinwand, phase, runde_box, text, zahl_de, zu_pil

STAMM = 'lernvideo-kuestenerosion-short'
STAND_DATUM = dt.date(2026, 12, 1)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/kuestenerosion'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920

MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    return zu_pil(fl)

# ----------------------------------------------------------------- Zeichenhilfen (Hochformat)
# Einsatzzeiten (Sekunden ab Szenenbeginn) hängen am gesprochenen Wort der deutschen Tonspur; lernvideo.T bildet sie auf
# EN/FR ab (ANKER). Größen immer als lv.B / lv.H lesen.

SAND = (0.91, 0.80, 0.58)
GRUEN = (0.27, 0.72, 0.42)
KORALLE = (0.96, 0.52, 0.42)
BLEICH = (0.90, 0.90, 0.86)
ROT_PIL = (255, 120, 128)
GRUEN_PIL = (140, 235, 190)
DUNKEL = (13, 32, 62)
WY = 1230  # Wasserlinie im Querschnitt
XS0 = 400  # Strandlinie im Ausgangszustand
PX_M = 7.6  # Pixel je Meter (vereinfacht): 30 m = 228 px


def kopf(bild: Image.Image, inhalt: str, t: float, start: float, y: float = 300, groesse: int = 76) -> None:
    """Überschrift, bei Bedarf umbrochen, mittig um MITTE."""
    z = ImageDraw.Draw(bild)
    f = es.titel_schrift(groesse)
    for i, zl in enumerate(es.umbrechen(z, inhalt, f, 940)):
        text(bild, (MITTE, y + i * round(groesse * 1.12)), zl, f, es.WEISS, 'ma', phase(t, start, 0.6))


def profil(xs: float, wy: float = WY) -> list[tuple[float, float]]:
    return [(-20, 1395), (xs - 430, 1385), (xs - 200, 1345), (xs, wy + 4), (xs + 230, wy - 60), (xs + 380, wy - 110),
            (xs + 470, wy - 190), (lv.B + 40, wy - 200)]


def strand(c: cairo.Context, t: float, xs: float, wy: float = WY, a: float = 1.0, amp=None, riff_y: float | None = None) -> None:
    """Querschnitt: Meer links, Sand rechts."""
    B = lv.B
    c.save()
    c.set_source_rgba(*WASSER, 0.30 * a)
    c.rectangle(0, wy, B, 1500 - wy)
    c.fill()
    c.set_line_width(5)
    c.set_source_rgba(*WASSER, 0.95 * a)
    for i in range(0, int(xs) + 40, 14):
        h = amp(i) if amp else 5
        y = wy + h * math.sin(i / 50 + t * 1.8)
        (c.move_to if i == 0 else c.line_to)(i, y)
    c.stroke()
    p = profil(xs, wy)
    c.move_to(*p[0])
    for q in p[1:]:
        c.line_to(*q)
    c.line_to(B + 40, 1500)
    c.line_to(-20, 1500)
    c.close_path()
    c.set_source_rgba(*SAND, a)
    c.fill()
    c.restore()


def doppelpfeil(c: cairo.Context, x0: float, x1: float, y: float, a: float, farbe=ROT) -> None:
    if a <= 0 or abs(x1 - x0) < 4:
        return
    c.set_source_rgba(*farbe, a)
    c.set_line_width(8)
    c.move_to(x0, y)
    c.line_to(x1, y)
    c.stroke()
    for xe, r in ((x0, 1), (x1, -1)):
        c.move_to(xe, y)
        c.line_to(xe + r * 26, y - 18)
        c.line_to(xe + r * 26, y + 18)
        c.close_path()
        c.fill()


def gestrichelt(c: cairo.Context, x0: float, y0: float, x1: float, y1: float, a: float) -> None:
    c.set_source_rgba(*HELL, a)
    c.set_line_width(4)
    c.set_dash([12, 10])
    c.move_to(x0, y0)
    c.line_to(x1, y1)
    c.stroke()
    c.set_dash([])


def karte(c: cairo.Context, x: float, y: float, b: float, h: float, a: float, akzent=WASSER) -> None:
    if a <= 0:
        return
    c.set_source_rgba(1, 1, 1, 0.1 * a)
    runde_box(c, x, y, b, h, 22)
    c.fill()
    c.set_source_rgba(*akzent, a)
    runde_box(c, x, y, b, 12, 6)
    c.fill()


def riff(c: cairo.Context, x0: float, x1: float, y: float, farbe) -> None:
    c.save()
    c.set_source_rgba(*farbe, 1)
    c.move_to(x0, y + 70)
    for i in range(10):
        c.line_to(x0 + (x1 - x0) * i / 9, y - 30 * abs(math.sin(i * 1.9)) - 10)
    c.line_to(x1, y + 70)
    c.close_path()
    c.fill()
    c.restore()


# ----------------------------------------------------------------- Szenen

def szene_hook(t: float, s: Szene) -> Image.Image:
    rueck = phase(t, T(s, 2.9), 2.2) * 30 * PX_M
    xs = XS0 + rueck
    fl, c = leinwand()
    strand(c, t, xs, a=phase(t, 0, 0.6))
    p = phase(t, T(s, 4.98), 0.6)
    if p > 0:
        gestrichelt(c, XS0, WY - 8, XS0, WY - 150, p * 0.9)
        gestrichelt(c, xs, WY - 8, xs, WY - 150, p * 0.9)
        doppelpfeil(c, XS0 + 3, xs - 3, WY - 120, p)
    bild = zu_pil(fl)
    text(bild, (MITTE, 330), L('TAMARIN · BIS ENDE APRIL 2026'), es.mono(32, True), es.HELLBLAU, 'ma', phase(t, T(s, 0.8), 0.5))
    text(bild, (MITTE, 430), '30 m', es.titel_schrift(250), (255, 120, 128), 'ma', p)
    text(bild, (MITTE, 720), L('Strandbreite verloren'), es.titel_schrift(64), es.WEISS, 'ma', phase(t, T(s, 5.8), 0.5))
    text(bild, (MITTE, 820), L('auf 150 m Länge'), es.mono(36, True), es.HELLBLAU, 'ma', phase(t, T(s, 6.4), 0.5))
    return bild


def szene_frage(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, y0, h = 150, 470, 640
    auf = phase(t, T(s, 0.5), 0.8)
    lv.insel_pfad(c, x0, y0, h)
    c.set_source_rgba(1, 1, 1, 0.13 * auf)
    c.fill_preserve()
    laenge = 0.0
    gesamt, letzter = 0.0, None
    for art, pts in c.copy_path_flat():
        if art == cairo.PATH_MOVE_TO:
            letzter = pts
        elif art == cairo.PATH_LINE_TO and letzter is not None:
            gesamt += math.hypot(pts[0] - letzter[0], pts[1] - letzter[1])
            letzter = pts
    c.set_source_rgba(*HELL, 0.5 * auf)
    c.set_line_width(4)
    c.stroke_preserve()
    rot = phase(t, T(s, 5.6), 3.0)
    if rot > 0:
        c.set_source_rgba(*ROT, 0.95)
        c.set_line_width(12)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_dash([gesamt * rot, gesamt * 2])
        c.stroke()
        c.set_dash([])
    c.new_path()
    bild = zu_pil(fl)
    kopf(bild, L("Verschwindet Mauritius' Traumküste?"), t, T(s, 0.5), 290, 70)
    for i, (name, z) in enumerate((('über 32 km', 5.6), ('über 37 km', 7.1))):
        text(bild, (MITTE, 1260 + i * 130), L(name), es.titel_schrift(104), (255, 120, 128) if i else es.WEISS, 'ma',
             phase(t, T(s, z), 0.5))
    text(bild, (MITTE, 1560), L('Küste von Erosion betroffen'), es.mono(32, True), es.HELLBLAU, 'ma', phase(t, T(s, 8.66), 0.5))
    return bild


def szene_meer(t: float, s: Szene) -> Image.Image:
    steig = phase(t, T(s, 1.16), 3.3) * 60  # stark übertrieben
    fl, c = leinwand()
    strand(c, t, XS0 + 120 + steig * 3, WY - steig)
    p = phase(t, T(s, 1.16), 0.7)
    if p > 0:
        gestrichelt(c, 40, WY, 330, WY, p * 0.9)
        c.set_source_rgba(*ROT, p)
        c.set_line_width(9)
        c.move_to(185, WY - 6)
        c.line_to(185, WY - steig - 6)
        c.stroke()
        c.move_to(160, WY - steig + 28)
        c.line_to(185, WY - steig - 8)
        c.line_to(210, WY - steig + 28)
        c.stroke()
    bild = zu_pil(fl)
    kopf(bild, L('Das Meer steigt'), t, T(s, 0.94), 330, 96)
    text(bild, (MITTE, 560), L('seit etwa 30 Jahren'), es.mono(36, True), es.HELLBLAU, 'ma', phase(t, T(s, 1.78), 0.5))
    text(bild, (MITTE, 640), L('4 bis 6 mm'), es.titel_schrift(170), (255, 120, 128), 'ma', phase(t, T(s, 3.14), 0.5))
    text(bild, (MITTE, 850), L('pro Jahr'), es.titel_schrift(72), es.WEISS, 'ma', phase(t, T(s, 4.08), 0.5))
    text(bild, (MITTE, 1560), L('Darstellung stark übertrieben'), es.mono(26, True), es.HELLBLAU, 'ma', 0.8 * phase(t, T(s, 1.5), 0.5))
    return bild


def szene_ursachen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    bleich = phase(t, T(s, 3.46), 1.0)
    bremsen = phase(t, T(s, 1.42), 1.0)
    rx0, rx1 = 210, 420
    amp = (lambda x: 5 + (46 if x < rx0 else 46 * (1 - 0.8 * bremsen * (1 - 0.7 * bleich))))
    strand(c, t, XS0 + 150, a=1, amp=amp)
    farbe = tuple(KORALLE[i] + (BLEICH[i] - KORALLE[i]) * bleich for i in range(3))
    a = phase(t, T(s, 0.5), 0.6)
    if a > 0:
        riff(c, rx0, rx1, 1310, farbe)
    punkte = ((3.46, 'geschädigte Riffe'), (4.68, 'Gebäude am Ufer'), (5.86, 'Mauern'))
    for i, (z, _) in enumerate(punkte):
        karte(c, 60, 590 + i * 120, 930, 100, phase(t, T(s, z), 0.5), ROT)
    bild = zu_pil(fl)
    kopf(bild, L('Korallenriffe bremsen die Wellen'), t, T(s, 0.5), 300, 70)
    text(bild, ((rx0 + rx1) / 2, 1425), L('Korallenriff'), es.titel_schrift(40), DUNKEL, 'ma', a)
    for i, (z, name) in enumerate(punkte):
        text(bild, (110, 615 + i * 120), L(name), es.titel_schrift(54), es.WEISS, 'la', phase(t, T(s, z), 0.5))
    text(bild, (MITTE, 975), L('tragen zur Erosion bei'), es.mono(32, True), (255, 120, 128), 'ma', phase(t, T(s, 6.24), 0.5))
    return bild


def szene_studie(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    basis, maxh, br = 1380, 640, 300
    xs = (MITTE - 330, MITTE + 30)
    h1 = maxh * 4000 / 19000 * phase(t, T(s, 4.98), 1.0)
    h2 = maxh * phase(t, T(s, 7.62), 1.4)
    c.set_source_rgba(1, 1, 1, 0.5)
    c.set_line_width(4)
    c.move_to(80, basis)
    c.line_to(MITTE + 420, basis)
    c.stroke()
    c.set_source_rgba(*ROT, 0.95)
    runde_box(c, xs[0], basis - h1, br, h1 + 0.01, 10)
    c.fill()
    runde_box(c, xs[1], basis - h2, br, h2 + 0.01, 10)
    c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), 'MauRisCot', es.titel_schrift(110), es.WEISS, 'ma', phase(t, T(s, 1.42), 0.5))
    text(bild, (MITTE, 440), L('bebaute Einheiten betroffen'), es.mono(34, True), es.HELLBLAU, 'ma', phase(t, T(s, 5.7), 0.5))
    for x, jahr, z in ((xs[0], '2050', 3.04), (xs[1], '2100', 7.62)):
        text(bild, (x + br / 2, basis + 24), jahr, es.mono(40, True), es.HELLBLAU, 'ma', phase(t, T(s, z), 0.5))
    text(bild, (xs[0] + br / 2, basis - h1 - 90), L('über 4.000'), es.titel_schrift(62), es.WEISS, 'ma', phase(t, T(s, 5.1), 0.5))
    text(bild, (xs[1] + br / 2, basis - h2 - 90), L('rund 19.000'), es.titel_schrift(62), es.WEISS, 'ma', phase(t, T(s, 9.02), 0.5))
    return bild


def szene_interessen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    namen = (('Ministerium', 0.5), ('Hotels', 1.6), ('Bürgerinitiativen', 2.5), ('Anwohner', 3.64))
    for i, (_, z) in enumerate(namen):
        karte(c, 70, 440 + i * 190, 900, 160, phase(t, T(s, z), 0.5))
    bild = zu_pil(fl)
    kopf(bild, L('Wer ist beteiligt?'), t, T(s, 0.3), 300, 84)
    for i, (n, z) in enumerate(namen):
        text(bild, (MITTE, 480 + i * 190), L(n), es.titel_schrift(72), es.WEISS, 'ma', phase(t, T(s, z), 0.5))
    text(bild, (MITTE, 1260), L('Jede Seite hat eigene Interessen'), es.titel_schrift(52), (140, 235, 190), 'ma', phase(t, T(s, 4.9), 0.5))
    return bild


def szene_programm(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    for i, z in enumerate((2.68, 4.36, 6.86)):
        karte(c, 70, 520 + i * 270, 900, 230, phase(t, T(s, z), 0.5), ROT if i == 2 else WASSER)
    bild = zu_pil(fl)
    kopf(bild, L('Schutzprogramm der Regierung'), t, T(s, 0.5), 300, 70)
    zeilen = (('33', L('Standorte'), 2.68), ('31 km', L('Küste'), 4.36), (L('ca. 5 Mrd.'), L('Rupien (geschätzt)'), 6.86))
    for i, (gross, klein, z) in enumerate(zeilen):
        a = phase(t, T(s, z), 0.5)
        text(bild, (110, 580 + i * 270), gross, es.titel_schrift(110), es.WEISS, 'la', a)
        text(bild, (110, 705 + i * 270), klein, es.mono(36, True), es.HELLBLAU, 'la', a)
    return bild


def szene_ende(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    bild = zu_pil(fl)
    a = phase(t, T(s, 0.5), 0.6)
    logo = es.logo_weiss(220, round(a, 2))
    bild.paste(logo, (MITTE - 110, 560), logo)
    text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=phase(t, T(s, 2.7), 0.6))
    text(bild, (MITTE, 980), L('Dossier Küstenerosion auf Mauritius'), es.text_schrift(44), es.HELLBLAU, 'ma',
         phase(t, T(s, 3.4), 0.6))
    text(bild, (MITTE, 1060), L('Stand: 1.12.2026').upper(), es.mono(28, True), (140, 235, 190), 'ma', phase(t, T(s, 3.9), 0.6))
    return bild



SZENEN = [
    Szene(1, 'Bis Ende April 2026 verliert der Strand von Tamarin rund 30 Meter Breite, auf 150 Metern Länge.',
          'Defimedia', szene_hook),
    Szene(2, 'Verschwindet die Traumküste von Mauritius? Je nach Bericht sind mehr als 32 bis mehr als 37 '
             'Kilometer betroffen.', "L'Express, Defimedia", szene_frage, pause_nach=1.0),
    Szene(3, 'Das Meer steigt seit etwa dreißig Jahren um vier bis sechs Millimeter im Jahr.', 'Defimedia (MauRisCot)',
          szene_meer),
    Szene(4, 'Korallenriffe bremsen die Wellen. Auch geschädigte Riffe, Gebäude am Ufer und Mauern tragen zur '
             'Erosion bei.', "Defimedia, L'Express", szene_ursachen, pause_nach=1.0),
    Szene(5, 'Die Studie MauRisCot rechnet: Schon 2050 könnten über 4.000 bebaute Einheiten betroffen sein, 2100 '
             'rund 19.000.', 'Defimedia (MauRisCot)', szene_studie, pause_nach=1.0),
    Szene(6, 'Ministerium, Hotels, Bürgerinitiativen und Anwohner haben jeweils eigene Interessen.', 'Dossier',
          szene_interessen),
    Szene(7, 'Das Schutzprogramm der Regierung umfasst 33 Standorte auf 31 Kilometern und soll etwa fünf Milliarden '
             "Rupien kosten.", "L'Express", szene_programm, pause_nach=1.0),
    Szene(8, 'Alle Zahlen und Quellen finden Sie im Dossier auf gazet.morisyen.de.', '', szene_ende,
          pause_nach=1.4),
]

TEXTE = {
    'en': {
        1: 'By the end of April 2026, the beach at Tamarin has lost about 30 metres of width, along 150 metres of shoreline.',
        2: 'Is the dream coast of Mauritius disappearing? Depending on the report, more than 32 to more than 37 kilometres are affected.',
        3: 'The sea has been rising for about thirty years, by four to six millimetres a year.',
        4: 'Coral reefs slow the waves. Damaged reefs, buildings on the shore and walls also contribute to erosion.',
        5: 'The MauRisCot study calculates that by 2050, more than 4,000 built units could be affected, by 2100 around 19,000.',
        6: "The ministry, hotels, citizens' groups and residents each have their own interests.",
        7: "The government's protection programme covers 33 sites over 31 kilometres and is expected to cost about five billion rupees.",
        8: 'You will find all figures and sources in the explainer at gazet.morisyen.de.',
    },
    'fr': {
        1: 'Fin avril 2026, la plage de Tamarin a perdu environ 30 mètres de largeur, sur 150 mètres de long.',
        2: 'La côte de rêve de Maurice est-elle en train de disparaître ? Selon les rapports, plus de 32 à plus de 37 kilomètres sont touchés.',
        3: 'La mer monte depuis environ trente ans, de quatre à six millimètres par an.',
        4: "Les récifs coralliens freinent les vagues. Des récifs abîmés, des bâtiments en bord de mer et des murs contribuent aussi à l'érosion.",
        5: "L'étude MauRisCot calcule que dès 2050, plus de 4 000 unités bâties pourraient être touchées, environ 19 000 en 2100.",
        6: 'Le ministère, les hôtels, les collectifs citoyens et les riverains ont chacun leurs propres intérêts.',
        7: 'Le programme de protection du gouvernement couvre 33 sites sur 31 kilomètres et doit coûter environ cinq milliards de roupies.',
        8: 'Retrouvez tous les chiffres et toutes les sources dans le dossier sur gazet.morisyen.de.',
    },
}
UI: dict[str, dict[str, str]] = {
    'en': {
        '4 bis 6 mm': '4 to 6 mm', 'Anwohner': 'Residents', 'Bürgerinitiativen': "Citizens' groups",
        'Darstellung stark übertrieben': 'Greatly exaggerated for clarity', 'Das Meer steigt': 'The sea is rising',
        'Dossier': 'Explainer', 'Dossier Küstenerosion auf Mauritius': 'Explainer: coastal erosion in Mauritius',
        'Gebäude am Ufer': 'Buildings on the shore', 'Jede Seite hat eigene Interessen': 'Each side has its own interests',
        'Korallenriff': 'Coral reef', 'Korallenriffe bremsen die Wellen': 'Coral reefs slow the waves', 'Küste': 'Coast',
        'Küste von Erosion betroffen': 'Coast affected by erosion', 'Mauern': 'Walls', 'Ministerium': 'Ministry',
        'Rupien (geschätzt)': 'rupees (estimated)', 'Schutzprogramm der Regierung': 'Government protection programme',
        'Stand: 1.12.2026': 'As of 1 Dec 2026', 'Standorte': 'Sites', 'Strandbreite verloren': 'of beach width lost',
        'TAMARIN · BIS ENDE APRIL 2026': 'TAMARIN · BY THE END OF APRIL 2026',
        "Verschwindet Mauritius' Traumküste?": "Is Mauritius's dream coastline disappearing?",
        'Wer ist beteiligt?': 'Who is involved?', 'auf 150 m Länge': 'along 150 m of shoreline',
        'bebaute Einheiten betroffen': 'built units affected', 'ca. 5 Mrd.': 'about Rs 5 bn',
        'geschädigte Riffe': 'Damaged reefs', 'pro Jahr': 'a year', 'rund 19.000': 'about 19,000',
        'seit etwa 30 Jahren': 'for about 30 years', 'tragen zur Erosion bei': 'contribute to erosion',
        'über 32 km': 'over 32 km', 'über 37 km': 'over 37 km', 'über 4.000': 'over 4,000',
    },
    'fr': {
        '4 bis 6 mm': '4 à 6 mm', 'Anwohner': 'Riverains', 'Bürgerinitiativen': 'Collectifs citoyens',
        'Darstellung stark übertrieben': 'Représentation très exagérée', 'Das Meer steigt': 'La mer monte',
        'Dossier Küstenerosion auf Mauritius': 'Dossier érosion côtière à Maurice',
        'Gebäude am Ufer': 'Bâtiments en bord de mer', 'Hotels': 'Hôtels',
        'Jede Seite hat eigene Interessen': 'Chaque partie a ses intérêts', 'Korallenriff': 'Récif corallien',
        'Korallenriffe bremsen die Wellen': 'Les récifs freinent les vagues', 'Küste': 'Côte',
        'Küste von Erosion betroffen': "Côte touchée par l'érosion", 'Mauern': 'Murs', 'Ministerium': 'Ministère',
        'Rupien (geschätzt)': 'de roupies (estimé)', 'Schutzprogramm der Regierung': 'Programme de protection du gouvernement',
        'Stand: 1.12.2026': 'Situation au 01/12/2026', 'Standorte': 'Sites', 'Strandbreite verloren': 'de plage perdus',
        'TAMARIN · BIS ENDE APRIL 2026': 'TAMARIN · FIN AVRIL 2026',
        "Verschwindet Mauritius' Traumküste?": 'La côte de rêve de Maurice disparaît-elle ?',
        'Wer ist beteiligt?': 'Qui est concerné ?', 'auf 150 m Länge': 'sur 150 m de long',
        'bebaute Einheiten betroffen': 'unités bâties touchées', 'ca. 5 Mrd.': 'env. 5 Mds',
        'geschädigte Riffe': 'Récifs abîmés', 'pro Jahr': 'par an', 'rund 19.000': 'environ 19 000',
        'seit etwa 30 Jahren': 'depuis environ 30 ans', 'tragen zur Erosion bei': "contribuent à l'érosion",
        'über 32 km': 'plus de 32 km', 'über 37 km': 'plus de 37 km', 'über 4.000': 'plus de 4 000',
    },
}

# Wort-Anker je Szene (deutsch, englisch, französisch), siehe lernvideos/kuestenerosion.py
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('Ende', 'end', 'fin'), ('verliert', 'lost', 'perdu'), ('30', '30', '30'), ('Breite', 'width', 'largeur'),
        ('150', '150', '150')],
    2: [('Je', 'Depending', 'Selon'), ('32', '32', '32'), ('37', '37', '37'), ('betroffen', 'affected', 'touchés')],
    3: [('steigt', 'rising', 'monte'), ('etwa', 'about', 'environ'), ('4', '4', 'quatre'), ('Jahr', 'year', 'an')],
    4: [('bremsen', 'slow', 'freinent'), ('geschädigte', 'Damaged', 'abîmés'), ('Gebäude', 'buildings', 'bâtiments'),
        ('Mauern', 'walls', 'murs'), ('tragen', 'contribute', 'contribuent')],
    5: [('Studie', 'study', 'étude'), ('2050', '2050', '2050'), ('4', '4000', '4000'), ('bebaute', 'built', 'bâties'),
        ('betroffen', 'affected', 'touchées')],
    6: [('Ministerium', 'ministry', 'ministère'), ('Hotels', 'hotels', 'hôtels'), ('Initiativen', 'groups', 'collectifs'),
        ('Anwohner', 'residents', 'riverains'), ('Interessen', 'interests', 'intérêts')],
    7: [('33', '33', '33'), ('31', '31', '31'), ('5', 'five', 'cinq'), ('Milliarden', 'billion', 'milliards')],
    8: [('Zahlen', 'figures', 'chiffres'), ('Quellen', 'sources', 'sources')],
}

QUELLEN = [
    ("Defimedia – Érosion : jusqu'où retenir la mer ? (23.8.2026)", 'https://defimedia.info/erosion-jusquou-retenir-la-mer'),
    ("L'Express/allAfrica – Un littoral qui recule, un pays face à ses choix (25.4.2026)",
     'https://fr.allafrica.com/stories/202604250220.html'),
    ("L'Express/allAfrica – Tamarin : comment la nature change la plage (6.5.2026)",
     'https://fr.allafrica.com/stories/202605060648.html'),
    ("AFD – Financer l'étude du littoral de Maurice et de Rodrigues",
     'https://www.afd.fr/fr/carte-des-projets/financer-letude-du-littoral-de-maurice-et-de-rodrigues'),
]

VORSCHAU_FOTO = None  # gezeichnet, siehe vorschau_grafik()
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Verschwindet', "Mauritius'", 'Traumküste?'], 'zahl': '30 m',
           'zahl_text': 'Strand verloren', 'stand': 'KÜSTENEROSION · STAND: DEZ. 2026', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ["Is Mauritius's", 'dream coast', 'disappearing?'], 'zahl': '30 m',
           'zahl_text': 'of beach lost', 'stand': 'COASTAL EROSION · AS OF DEC 2026', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['La côte de', 'Maurice', 'disparaît-elle ?'], 'zahl': '30 m',
           'zahl_text': 'de plage perdus', 'stand': 'ÉROSION CÔTIÈRE · SITUATION : DÉC. 2026', 'foto': ''},
}


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: Strandquerschnitt, die Strandlinie weicht um 30 m zurück."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    verlauf = cairo.LinearGradient(0, 0, 0, hoehe)
    verlauf.add_color_stop_rgb(0, *lv.hex_rgb(es.NAVY))
    verlauf.add_color_stop_rgb(1, *lv.hex_rgb(es.NAVY_TIEF))
    c.set_source(verlauf)
    c.paint()
    c.translate(0, -230)  # Grafik nach oben, damit sie unter dem Logo beginnt
    wy, xs0, xs1 = 560, 330, 620
    c.set_source_rgba(*WASSER, 0.30)
    c.rectangle(0, wy, breite, hoehe + 230 - wy)
    c.fill()
    c.set_source_rgba(*WASSER, 0.95)
    c.set_line_width(7)
    for i in range(0, xs1 + 40, 14):
        (c.move_to if i == 0 else c.line_to)(i, wy + 8 * math.sin(i / 45))
    c.stroke()
    pts = [(-20, 860), (xs1 - 520, 850), (xs1 - 240, 790), (xs1, wy + 4), (xs1 + 280, wy - 70), (xs1 + 450, wy - 130),
           (xs1 + 560, wy - 220), (breite + 40, wy - 230)]
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.line_to(breite + 40, hoehe + 230)
    c.line_to(-20, hoehe + 230)
    c.close_path()
    c.set_source_rgba(*SAND, 1)
    c.fill()
    for x in (xs0, xs1):  # alte und neue Strandlinie
        c.set_source_rgba(*HELL, 0.9)
        c.set_line_width(5)
        c.set_dash([14, 12])
        c.move_to(x, wy - 10)
        c.line_to(x, wy - 190)
        c.stroke()
        c.set_dash([])
    c.set_source_rgba(*ROT, 1)
    c.set_line_width(10)
    c.move_to(xs0 + 4, wy - 150)
    c.line_to(xs1 - 4, wy - 150)
    c.stroke()
    for xe, r in ((xs0, 1), (xs1, -1)):
        c.move_to(xe + r * 4, wy - 150)
        c.line_to(xe + r * 34, wy - 170)
        c.line_to(xe + r * 34, wy - 130)
        c.close_path()
        c.fill()
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


_VIDEO = {'de': 'GrQ4aJksLj8', 'en': 'tWYhBEtUhV0', 'fr': '8dcvbpI_Ft0'}  # das ausführliche Lernvideo
YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': "Verschwindet Mauritius' Traumküste? Strand-Erosion #Shorts | Gazet Morisyen erklärt",
        'text': ('Je nach Bericht sind mehr als 32 bis mehr als 37 Kilometer der Küste von Mauritius von Erosion '
                 'betroffen. In einer Minute: Warum Strände verschwinden, was die Studie MauRisCot für 2050 und 2100 '
                 'rechnet und wer welche Interessen hat.\n\n'
                 f'Das ganze Video (6 Minuten): https://youtu.be/{_VIDEO["de"]}\n'
                 f'Stand: 1. Dezember 2026. Alle Zahlen, Quellen und offene Fragen im Dossier:\n{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Küstenerosion', 'Strände', 'Korallenriffe', 'Meeresspiegel', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': "Is Mauritius's dream coast disappearing? Beach erosion #Shorts | Gazet Morisyen explains",
        'text': ('Depending on the report, more than 32 to more than 37 kilometres of the Mauritian coast are '
                 'affected by erosion. In one minute: why beaches disappear, what the MauRisCot study calculates for '
                 '2050 and 2100, and who has which interests.\n\n'
                 f'The full video (6 minutes): https://youtu.be/{_VIDEO["en"]}\n'
                 f'As of 1 December 2026. All figures, sources and open questions in our explainer:\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'coastal erosion', 'beaches', 'coral reefs', 'sea level rise', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': "La côte de Maurice disparaît-elle ? Érosion des plages #Shorts | Gazet Morisyen explique",
        'text': ("Selon les rapports, plus de 32 à plus de 37 kilomètres du littoral mauricien sont touchés par "
                 "l'érosion. En une minute : pourquoi les plages disparaissent, ce que l'étude MauRisCot calcule pour "
                 "2050 et 2100, et qui a quels intérêts.\n\n"
                 f'La vidéo complète (6 minutes) : https://youtu.be/{_VIDEO["fr"]}\n'
                 f'Situation au 1er décembre 2026. Chiffres, sources et questions ouvertes dans notre dossier :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'érosion côtière', 'plages', 'récifs coralliens', 'montée des eaux', 'Shorts',
                 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}

FOTO_SEITE = ''
