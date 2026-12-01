"""
Short „Weihnachten auf Mauritius: Fest im Hochsommer“ (Dossier Feiertage, Teil 1 der Feiertags-Shorts).
Hochformat, bis 90 s. Grundlage ist allein der Eintrag „weihnachten“ im Dossier Feiertage.
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image, ImageDraw

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import GRAU, HELL, L, ROT, Szene, WEISS, leinwand, phase, runde_box, sonne, text, zahl_de, zu_pil

STAMM = 'lernvideo-feiertag-weihnachten'
STAND_DATUM = dt.date(2026, 11, 29)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/feiertage#feiertag-weihnachten'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920

# Akzentfarbe der Gruppe „christlich“ wie auf der Dossier-Seite (helle Variante für dunklen Grund)
AKZENT = (127 / 255, 166 / 255, 1.0)
AKZENT_PIL = (127, 166, 255)
GOLD = (1.0, 0.78, 0.25)
GOLD_PIL = (255, 199, 64)
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe

CHRISTEN, KATHOLIKEN, ANTEIL = 398_000, 308_000, 32.3  # Volkszählung 2022 (Dossier Feiertage, Eintrag „wer“)


def stern(c: cairo.Context, x: float, y: float, r: float, a: float, farbe=GOLD) -> None:
    """Fünfzackiger Stern mit weichem Schein."""
    if a <= 0:
        return
    schein = cairo.RadialGradient(x, y, 0, x, y, r * 2.6)
    schein.add_color_stop_rgba(0, *farbe, 0.45 * a)
    schein.add_color_stop_rgba(1, *farbe, 0)
    c.set_source(schein)
    c.arc(x, y, r * 2.6, 0, 2 * math.pi)
    c.fill()
    c.new_path()
    for k in range(10):
        w = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.42
        c.line_to(x + math.cos(w) * rr, y + math.sin(w) * rr)
    c.close_path()
    c.set_source_rgba(*farbe, a)
    c.fill()


def zentriert(bild: Image.Image, y: float, inhalt: str, f, farbe=es.WEISS, a: float = 1.0, breite: int = 900,
              zeilenabstand: float = 1.2) -> float:
    """Text umbrochen und mittig um MITTE; gibt die y-Position unter dem Text zurück."""
    z = ImageDraw.Draw(bild)
    zeilen = es.umbrechen(z, inhalt, f, breite)
    for i, zl in enumerate(zeilen):
        text(bild, (MITTE, y + i * f.size * zeilenabstand), zl, f, farbe, 'ma', a)
    return y + len(zeilen) * f.size * zeilenabstand


def szene_titel(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    sonne(c, MITTE - 150, 680 + 40 * (1 - phase(t, 0, 0.8)), phase(t, 0, 0.6), dreh=t * 0.15)
    stern(c, MITTE + 170, 600, 70, phase(t, 0.7, 0.7))
    c.set_source_rgba(*AKZENT, phase(t, 0.3, 0.6))
    runde_box(c, MITTE - 60, 1355, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    a = phase(t, 0.2, 0.6)
    text(bild, (MITTE, 940 + 30 * (1 - a)), L('Weihnachten'), es.titel_schrift(132), anker='ma', deckkraft=a)
    text(bild, (MITTE, 1110 + 30 * (1 - a)), L('auf Mauritius'), es.titel_schrift(88), es.HELLBLAU, 'ma', a)
    b = phase(t, 1.0, 0.6)
    text(bild, (MITTE, 1270), L('Ein Fest im Hochsommer').upper(), es.mono(36, True), AKZENT_PIL, 'ma', b)
    return bild


def stall(c: cairo.Context, x: float, y: float, a: float) -> None:
    """Schlichte Stall-Silhouette (Dach, Pfosten), Grundlinie bei y."""
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(9)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - 230, y - 170)
    c.line_to(x, y - 330)
    c.line_to(x + 230, y - 170)
    c.stroke()
    for dx in (-190, 190):
        c.move_to(x + dx, y - 195)
        c.line_to(x + dx, y)
        c.stroke()
    c.move_to(x - 290, y)
    c.line_to(x + 290, y)
    c.stroke()
    c.set_source_rgba(*GOLD, 0.25 * a)  # Krippe: warmes Licht im Stall
    c.arc(x, y - 50, 70, math.pi, 2 * math.pi)
    c.fill()


def szene_geburt(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, 0.2, 0.7)
    stall(c, MITTE, 1120, a)
    sa = phase(t, 0.6, 0.8)
    if sa > 0:  # Lichtkegel vom Stern zum Stall
        kegel = cairo.LinearGradient(0, 520, 0, 1000)
        kegel.add_color_stop_rgba(0, *GOLD, 0.28 * sa)
        kegel.add_color_stop_rgba(1, *GOLD, 0)
        c.set_source(kegel)
        c.move_to(MITTE - 14, 530)
        c.line_to(MITTE + 14, 530)
        c.line_to(MITTE + 170, 1000)
        c.line_to(MITTE - 170, 1000)
        c.close_path()
        c.fill()
    stern(c, MITTE, 500, 64, sa)
    bild = zu_pil(fl)
    text(bild, (MITTE, 1190), L('Geburt Jesu'), es.titel_schrift(92), anker='ma', deckkraft=phase(t, 0.5, 0.6))
    zentriert(bild, 1330, L('Eines der wichtigsten Feste der Christen'), es.text_schrift(46), es.HELLBLAU,
              phase(t, s.satz_start(1) - 0.1, 0.6), breite=820)
    return bild


def kerze(c: cairo.Context, x: float, y: float, an: float, a: float) -> None:
    c.set_source_rgba(*AKZENT, a)
    runde_box(c, x - 22, y, 44, 120, 8)
    c.fill()
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(4)
    c.move_to(x, y)
    c.line_to(x, y - 14)
    c.stroke()
    if an > 0:
        flamme = cairo.RadialGradient(x, y - 34, 0, x, y - 34, 34)
        flamme.add_color_stop_rgba(0, *GOLD, 0.9 * an * a)
        flamme.add_color_stop_rgba(1, *GOLD, 0)
        c.set_source(flamme)
        c.arc(x, y - 34, 34, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgba(1, 0.92, 0.6, an * a)
        c.save()
        c.translate(x, y - 32)
        c.scale(1, 1.7)
        c.arc(0, 0, 10, 0, 2 * math.pi)
        c.restore()
        c.fill()


DEZEMBER_ERSTER = 1  # Wochentag des 1. Dezember 2026 (0 = Montag): Dienstag
WOCHENTAGE = ('Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So')


def szene_advent(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    ende = s.saetze[0][1] if s.saetze else 5.0
    kerzen_x = [MITTE - 240 + i * 160 for i in range(4)]
    for i, x in enumerate(kerzen_x):
        kerze(c, x, 400, phase(t, 0.6 + i * 0.45, 0.35), phase(t, 0.1, 0.5))
    zelle, x0, y0 = 118, MITTE - 3.5 * 118, 760
    a = phase(t, 0.3, 0.6)
    tag25 = None
    for tag in range(1, 32):
        k = DEZEMBER_ERSTER + tag - 1
        x, y = x0 + (k % 7) * zelle, y0 + (k // 7) * zelle
        c.set_source_rgba(1, 1, 1, 0.08 * a)
        runde_box(c, x + 6, y + 6, zelle - 12, zelle - 12, 10)
        c.fill()
        if tag == 25:
            tag25 = (x + zelle / 2, y + zelle / 2)
    r = phase(t, ende - 1.6, 0.7)  # beim gesprochenen „25. Dezember“
    if r > 0 and tag25:
        c.set_source_rgba(*ROT, r)
        c.set_line_width(8)
        c.arc(tag25[0], tag25[1], 56, -math.pi / 2, -math.pi / 2 + 2 * math.pi * r)
        c.stroke()
    bild = zu_pil(fl)
    text(bild, (MITTE, 585), L('Advent').upper(), es.mono(34, True), AKZENT_PIL, 'ma', phase(t, 0.3, 0.5))
    text(bild, (MITTE, 655), L('Dezember'), es.titel_schrift(64), anker='ma', deckkraft=a)
    for k, wt in enumerate(WOCHENTAGE):
        text(bild, (x0 + k * zelle + zelle / 2, y0 - 34), L(wt), es.mono(24, True), es.HELLBLAU, 'ma', a)
    for tag in range(1, 32):
        k = DEZEMBER_ERSTER + tag - 1
        x, y = x0 + (k % 7) * zelle + zelle / 2, y0 + (k // 7) * zelle + zelle / 2
        rot = tag == 25 and r > 0
        text(bild, (x, y), str(tag), es.titel_schrift(46 if rot else 40), (255, 120, 128) if rot else es.WEISS, 'mm',
             a)
    return bild


def szene_suedhalbkugel(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    gx, gy, r = MITTE, 860, 330
    a = phase(t, 0.1, 0.6)
    c.set_source_rgba(1, 1, 1, 0.07 * a)
    c.arc(gx, gy, r, 0, 2 * math.pi)
    c.fill()
    w = phase(t, 1.2, 1.2)  # Südhalbkugel wird warm
    if w > 0:
        c.save()
        c.arc(gx, gy, r, 0, 2 * math.pi)
        c.clip()
        c.set_source_rgba(*GOLD, 0.22 * w)
        c.rectangle(gx - r, gy, 2 * r, r)
        c.fill()
        c.restore()
    c.set_source_rgba(*HELL, 0.35 * a)
    c.set_line_width(2)
    for k in (-60, -30, 30, 60):  # Breitenkreise
        y = gy - r * math.sin(math.radians(k))
        halb = r * math.cos(math.radians(k))
        c.move_to(gx - halb, y)
        c.line_to(gx + halb, y)
        c.stroke()
    for k in (0.35, 0.7):  # Längenkreise als Ellipsen
        c.save()
        c.translate(gx, gy)
        c.scale(k, 1)
        c.arc(0, 0, r, 0, 2 * math.pi)
        c.restore()
        c.stroke()
    c.set_source_rgba(*WEISS, 0.9 * a)
    c.set_line_width(4)
    c.arc(gx, gy, r, 0, 2 * math.pi)
    c.stroke()
    c.set_source_rgba(*AKZENT, a)
    c.set_line_width(5)
    c.move_to(gx - r - 30, gy)
    c.line_to(gx + r + 30, gy)
    c.stroke()
    mx, my = gx, gy + r * math.sin(math.radians(20.2))  # Mauritius, 20° Süd
    p = phase(t, 0.5, 0.5)
    c.set_source_rgba(*ROT, p)
    c.arc(mx, my, 16 + 6 * (1 - p), 0, 2 * math.pi)
    c.fill()
    hoch = phase(t, 1.0, 1.8)
    sonne(c, gx + 230, 1290 - 760 * hoch, hoch, dreh=t * 0.2)
    bild = zu_pil(fl)
    text(bild, (gx - r + 60, gy - 46), L('Äquator'), es.mono(28, True), AKZENT_PIL, 'la', a)
    text(bild, (mx + 30, my - 20), L('Mauritius'), es.titel_schrift(42), anker='la', deckkraft=p)
    text(bild, (gx, gy + r - 110), L('Südhalbkugel'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, 1.0, 0.6))
    zentriert(bild, 1300, L('Im Dezember: Hochsommer'), es.titel_schrift(64), a=phase(t, 2.2, 0.6))
    return bild


def figur(c: cairo.Context, x: float, y: float, gr: float, farbe, a: float) -> None:
    """Personen-Piktogramm, Mittelpunkt (x, y), Höhe etwa 2 × gr."""
    c.set_source_rgba(*farbe, a)
    c.arc(x, y - gr * 0.55, gr * 0.32, 0, 2 * math.pi)
    c.fill()
    runde_box(c, x - gr * 0.42, y - gr * 0.12, gr * 0.84, gr * 0.9, gr * 0.3)
    c.fill()


RASTER_X0, RASTER_Y0, RASTER_ZELLE = MITTE - 5 * 84, 560, 84


def raster(c: cairo.Context, t: float, s: Szene, alle_an: float = 0.0) -> tuple[float, float]:
    """100 Figuren; 32 werden christlich (Akzent), davon 25 katholisch (dunkler). Gibt (Christen, Katholiken)
    als Fortschritt 0–1 zurück. alle_an: die übrigen Figuren leuchten nacheinander mit auf (Szene 6)."""
    christen = phase(t, s.satz_start(0) + 0.4, 2.0)
    kath = phase(t, s.satz_start(1) + 0.3, 1.2) if len(s.saetze) > 1 else 0.0
    n_christ = round(ANTEIL)  # 32 von 100
    n_kath = round(ANTEIL * KATHOLIKEN / CHRISTEN)  # 25 von 100
    for i in range(100):
        x = RASTER_X0 + (i % 10) * RASTER_ZELLE + RASTER_ZELLE / 2
        y = RASTER_Y0 + (i // 10) * RASTER_ZELLE + RASTER_ZELLE / 2
        farbe, a = GRAU, 0.45
        if i < n_christ and christen * n_christ > i:
            farbe, a = AKZENT, 1.0
            if kath > 0 and i >= n_kath:  # Christen anderer Kirchen treten zurück
                a = 1.0 - 0.55 * kath
        elif i >= n_christ and alle_an > 0:
            g = glatt_teil(alle_an, (i - n_christ) / (100 - n_christ))
            farbe, a = (1, 0.92, 0.7), 0.45 + 0.5 * g
        figur(c, x, y, 34, farbe, a)
    return christen, kath


def glatt_teil(p: float, anteil: float) -> float:
    """Leuchtwelle: Figur bei anteil (0–1) leuchtet auf, sobald die Welle p dort ankommt."""
    return lv.glatt((p * 1.3 - anteil) / 0.3)


def szene_christen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    christen, kath = raster(c, t, s)
    unten = RASTER_Y0 + 10 * RASTER_ZELLE
    if kath > 0:  # Legende Katholiken
        figur(c, MITTE - 250, 492, 24, AKZENT, kath)
    bild = zu_pil(fl)
    text(bild, (MITTE, 250), lv.prozent(ANTEIL * christen, 1), es.titel_schrift(120), AKZENT_PIL, 'ma',
         min(1.0, christen * 3))
    text(bild, (MITTE, 390), f'{L("rund")} {zahl_de(CHRISTEN, 0)} {L("Christen")}', es.text_schrift(44),
         es.WEISS, 'ma', phase(t, s.satz_start(0) + 1.4, 0.6))
    if kath > 0:
        text(bild, (MITTE - 215, 468), f'{L("davon")} {zahl_de(KATHOLIKEN, 0)} {L("katholisch")}',
             es.text_schrift(42), es.WEISS, 'la', kath)
    text(bild, (MITTE, unten + 24), L('1 Figur = 1 % der Bevölkerung'), es.mono(24), es.HELLBLAU, 'ma',
         phase(t, s.satz_start(0) + 0.4, 0.6))
    return bild


def platzhalter(t: float, s: Szene) -> Image.Image:
    """Vorläufig, bis der Pilot (Szenen 1–5) freigegeben ist."""
    fl, _ = leinwand()
    return zu_pil(fl)


SZENEN = [
    Szene(1, 'Weihnachten auf Mauritius, ein Fest im Hochsommer.', '', szene_titel),
    Szene(2, 'Weihnachten feiert die Geburt Jesu Christi. Es ist eines der wichtigsten Feste der Christen.',
          'Wikipedia', szene_geburt),
    Szene(3, 'Die Vorbereitung beginnt mit dem Advent, gefeiert wird am 25. Dezember.', 'Wikipedia', szene_advent),
    Szene(4, 'Mauritius liegt auf der Südhalbkugel, dort ist im Dezember Hochsommer.', 'Dossier Feiertage',
          szene_suedhalbkugel, pause_nach=1.2),
    Szene(5, 'Rund 398.000 Menschen im Land sind Christen, das sind 32,3 Prozent. Die meisten, rund 308.000, '
             'sind katholisch.', 'Statistics Mauritius, Volkszählung 2022', szene_christen),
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
