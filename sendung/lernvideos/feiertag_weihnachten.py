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
from lernvideo import GRAU, HELL, L, ROT, Szene, T, WEISS, leinwand, phase, runde_box, sonne, text, zahl_de, zu_pil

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
    stern(c, MITTE + 170, 600, 70, phase(t, T(s, 2.55), 0.7))
    c.set_source_rgba(*AKZENT, phase(t, T(s, 2.55), 0.6))
    runde_box(c, MITTE - 60, 1355, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    a = phase(t, 0, 0.4)
    text(bild, (MITTE, 940 + 30 * (1 - a)), L('Weihnachten'), es.titel_schrift(132), anker='ma', deckkraft=a)
    text(bild, (MITTE, 1110 + 30 * (1 - a)), L('auf Mauritius'), es.titel_schrift(88), es.HELLBLAU, 'ma', a)
    b = phase(t, T(s, 2.55), 0.6)  # „Fest im Hochsommer“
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
    a = phase(t, 0, 0.7)
    stall(c, MITTE, 1120, a)
    sa = phase(t, T(s, 0.8), 0.8)  # „Weihnachten“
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
    text(bild, (MITTE, 1190), L('Geburt Jesu'), es.titel_schrift(92), anker='ma', deckkraft=phase(t, T(s, 2.0), 0.6))  # „Geburt“
    zentriert(bild, 1330, L('Eines der wichtigsten Feste der Christen'), es.text_schrift(46), es.HELLBLAU,
              phase(t, T(s, 3.9), 0.6), breite=820)  # „Es ist …“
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
    kerzen_x = [MITTE - 240 + i * 160 for i in range(4)]
    for i, x in enumerate(kerzen_x):
        kerze(c, x, 400, phase(t, T(s, 2.4 + i * 0.25), 0.35), phase(t, T(s, 0.95), 0.5))  # „Vorbereitung“, „Advent“
    zelle, x0, y0 = 118, MITTE - 3.5 * 118, 760
    a = phase(t, T(s, 3.15), 0.6)  # „gefeiert“
    tag25 = None
    for tag in range(1, 32):
        k = DEZEMBER_ERSTER + tag - 1
        x, y = x0 + (k % 7) * zelle, y0 + (k // 7) * zelle
        c.set_source_rgba(1, 1, 1, 0.08 * a)
        runde_box(c, x + 6, y + 6, zelle - 12, zelle - 12, 10)
        c.fill()
        if tag == 25:
            tag25 = (x + zelle / 2, y + zelle / 2)
    r = phase(t, T(s, 3.8), 0.7)  # „25.“
    if r > 0 and tag25:
        c.set_source_rgba(*ROT, r)
        c.set_line_width(8)
        c.arc(tag25[0], tag25[1], 56, -math.pi / 2, -math.pi / 2 + 2 * math.pi * r)
        c.stroke()
    bild = zu_pil(fl)
    text(bild, (MITTE, 585), L('Advent').upper(), es.mono(34, True), AKZENT_PIL, 'ma', phase(t, T(s, 2.4), 0.5))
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
    a = phase(t, 0, 0.6)
    c.set_source_rgba(1, 1, 1, 0.07 * a)
    c.arc(gx, gy, r, 0, 2 * math.pi)
    c.fill()
    w = phase(t, T(s, 1.85), 1.2)  # „Südhalbkugel“: wird warm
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
    p = phase(t, T(s, 0.45), 0.5)  # „Mauritius“
    c.set_source_rgba(*ROT, p)
    c.arc(mx, my, 16 + 6 * (1 - p), 0, 2 * math.pi)
    c.fill()
    hoch = phase(t, T(s, 3.1), 1.4)  # „dort ist im Dezember Hochsommer“
    sonne(c, gx + 230, 1290 - 760 * hoch, hoch, dreh=t * 0.2)
    bild = zu_pil(fl)
    text(bild, (gx - r + 60, gy - 46), L('Äquator'), es.mono(28, True), AKZENT_PIL, 'la', a)
    text(bild, (mx + 30, my - 20), L('Mauritius'), es.titel_schrift(42), anker='la', deckkraft=p)
    text(bild, (gx, gy + r - 110), L('Südhalbkugel'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, T(s, 1.85), 0.6))
    zentriert(bild, 1300, L('Im Dezember: Hochsommer'), es.titel_schrift(64), a=phase(t, T(s, 3.55), 0.6))  # „Dezember“
    return bild


def figur(c: cairo.Context, x: float, y: float, gr: float, farbe, a: float) -> None:
    """Personen-Piktogramm, Mittelpunkt (x, y), Höhe etwa 2 × gr."""
    c.set_source_rgba(*farbe, a)
    c.arc(x, y - gr * 0.55, gr * 0.32, 0, 2 * math.pi)
    c.fill()
    runde_box(c, x - gr * 0.42, y - gr * 0.12, gr * 0.84, gr * 0.9, gr * 0.3)
    c.fill()


RASTER_X0, RASTER_Y0, RASTER_ZELLE = MITTE - 5 * 84, 560, 84


def raster(c: cairo.Context, t: float, s: Szene, alle_an: float = 0.0, fertig: bool = False) -> tuple[float, float]:
    """100 Figuren; 32 werden christlich (Akzent), davon 25 katholisch (dunkler). Gibt (Christen, Katholiken)
    als Fortschritt 0–1 zurück. alle_an: die übrigen Figuren leuchten nacheinander mit auf (Szene 6)."""
    christen = 1.0 if fertig else phase(t, T(s, 4.9), 1.4)  # „32,3 Prozent“
    kath = 0.0 if fertig else phase(t, T(s, 8.75), 1.2)  # „308.000“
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
         es.WEISS, 'ma', phase(t, T(s, 0.45), 0.6))  # „Rund 398.000 …“
    if kath > 0:
        text(bild, (MITTE - 215, 468), f'{L("davon")} {zahl_de(KATHOLIKEN, 0)} {L("katholisch")}',
             es.text_schrift(42), es.WEISS, 'la', kath)
    text(bild, (MITTE, unten + 24), L('1 Figur = 1 % der Bevölkerung'), es.mono(24), es.HELLBLAU, 'ma',
         phase(t, T(s, 0.45), 0.6))
    return bild


def szene_alle(t: float, s: Szene) -> Image.Image:
    """Das Raster aus Szene 5 bleibt; die übrigen Figuren leuchten nacheinander mit auf."""
    fl, c = leinwand()
    raster(c, t, s, alle_an=phase(t, T(s, 1.6), 2.6), fertig=True)  # „weit über …“
    bild = zu_pil(fl)
    weg = 1 - phase(t, 0.0, 0.5)
    text(bild, (MITTE, 250), lv.prozent(ANTEIL, 1), es.titel_schrift(120), AKZENT_PIL, 'ma', weg)
    a = phase(t, T(s, 0.45), 0.6)  # „Gefeiert“
    text(bild, (MITTE, 290), L('Ein Fest für viele'), es.titel_schrift(84), anker='ma', deckkraft=a)
    zentriert(bild, 420, L('Gefeiert wird weit über die christliche Gemeinschaft hinaus'), es.text_schrift(40),
              es.HELLBLAU, phase(t, T(s, 1.6), 0.6), breite=820)
    return bild


PORT_LOUIS = (57.5012, -20.1609)  # lon, lat (lib/zeitung/orte.json)
KARTE_X0, KARTE_Y0, KARTE_H = MITTE - 215, 330, 540


def insel(c: cairo.Context, a: float):
    """Umriss von Mauritius (inseln.json); gibt die Umrechnung lon/lat → Bildpunkt zurück."""
    punkt = lv.insel_pfad(c, KARTE_X0, KARTE_Y0, KARTE_H)
    c.set_source_rgba(1, 1, 1, 0.12 * a)
    c.fill_preserve()
    c.set_source_rgba(*HELL, 0.7 * a)
    c.set_line_width(3)
    c.stroke()
    return punkt


def ort(c: cairo.Context, punkt, lonlat: tuple[float, float], t: float, start: float) -> tuple[float, float]:
    x, y = punkt(*lonlat)
    p = phase(t, start, 0.5)
    if p > 0:
        c.set_source_rgba(*ROT, 0.35 * p * (1 - (t * 0.8) % 1))  # Puls
        c.arc(x, y, 18 + 26 * ((t * 0.8) % 1), 0, 2 * math.pi)
        c.fill()
        c.set_source_rgba(*ROT, p)
        c.arc(x, y, 14, 0, 2 * math.pi)
        c.fill()
    return x, y


def kathedrale(c: cairo.Context, x: float, y: float, a: float) -> None:
    """Schlichte Fassade mit zwei Türmen, Giebel mit Kreuz und Portal; Grundlinie bei y."""
    if a <= 0:
        return
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(7)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-150, 150):  # Türme
        c.rectangle(x + dx - 45, y - 260, 90, 260)
        c.stroke()
        c.move_to(x + dx - 55, y - 260)
        c.line_to(x + dx, y - 340)
        c.line_to(x + dx + 55, y - 260)
        c.stroke()
    c.move_to(x - 105, y - 200)  # Mittelschiff mit Giebel
    c.line_to(x, y - 280)
    c.line_to(x + 105, y - 200)
    c.stroke()
    c.move_to(x - 105, y - 200)
    c.line_to(x - 105, y)
    c.move_to(x + 105, y - 200)
    c.line_to(x + 105, y)
    c.stroke()
    c.move_to(x, y - 280)  # Kreuz
    c.line_to(x, y - 340)
    c.move_to(x - 20, y - 322)
    c.line_to(x + 20, y - 322)
    c.stroke()
    c.move_to(x - 40, y)  # Portal
    c.line_to(x - 40, y - 80)
    c.arc(x, y - 80, 40, math.pi, 2 * math.pi)
    c.line_to(x + 40, y)
    c.stroke()
    c.move_to(x - 240, y)
    c.line_to(x + 240, y)
    c.stroke()


def szene_kathedrale(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    punkt = insel(c, phase(t, 0.0, 0.5))
    px, py = ort(c, punkt, PORT_LOUIS, t, T(s, 3.85))  # „Port-Louis“
    k = phase(t, T(s, 0.7), 0.8)  # „Hauptkirche“
    kathedrale(c, MITTE, 1260, k)
    m = phase(t, T(s, 7.85), 0.6)  # „Dort und in den anderen Kirchen …“
    for i, (dx, dy) in enumerate(((-300, -330), (300, -380), (-260, -40), (280, -60))):  # Lichter der Messe
        stern(c, MITTE + dx, 1260 + dy, 22, m * phase(t, T(s, 7.85 + i * 0.25), 0.4))
    bild = zu_pil(fl)
    text(bild, (px + 30, py - 22), L('Port-Louis'), es.titel_schrift(40), anker='la', deckkraft=phase(t, T(s, 3.85), 0.5))
    text(bild, (MITTE, 1290), L('Kathedrale Saint-Louis'), es.titel_schrift(56), anker='ma',
         deckkraft=phase(t, T(s, 2.5), 0.6))  # „Kathedrale“
    text(bild, (MITTE, 1370), L('Bischofssitz seit 1847').upper(), es.mono(30, True), AKZENT_PIL, 'ma',
         phase(t, T(s, 4.7), 0.6))  # „Bischofssitz“
    zentriert(bild, 1430, L('Weihnachtsmessen in allen Kirchen'), es.text_schrift(40), es.HELLBLAU, m, breite=820)
    return bild


def marktstand(c: cairo.Context, x: float, y: float, a: float, farbe) -> None:
    """Stand mit gestreiftem Dach, Grundlinie bei y."""
    if a <= 0:
        return
    c.set_line_width(6)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*WEISS, a)
    for dx in (-80, 80):
        c.move_to(x + dx, y - 150)
        c.line_to(x + dx, y)
        c.stroke()
    c.rectangle(x - 90, y - 70, 180, 14)
    c.fill()
    for k in range(4):  # Dach in Streifen
        c.set_source_rgba(*(farbe if k % 2 == 0 else WEISS), a)
        c.move_to(x - 100 + k * 50, y - 150)
        c.line_to(x - 100 + (k + 1) * 50, y - 150)
        c.line_to(x - 100 + (k + 1) * 50, y - 190)
        c.line_to(x - 100 + k * 50, y - 190)
        c.close_path()
        c.fill()


def szene_maerkte(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    punkt = insel(c, 1.0)
    px, py = ort(c, punkt, PORT_LOUIS, t, 0.0)
    farben = (AKZENT, ROT, GOLD)
    y = 1300
    for i, dx in enumerate((-250, 0, 250)):
        marktstand(c, MITTE + dx, y - 20 * (1 - phase(t, T(s, 2.0 + i * 0.3), 0.5)), phase(t, T(s, 2.0 + i * 0.3), 0.5),
                   farben[i])
    lk = phase(t, T(s, 2.9), 1.0)  # Lichterkette, „etwa“
    if lk > 0:
        c.set_source_rgba(*HELL, 0.6 * lk)
        c.set_line_width(2)
        x0, x1 = MITTE - 360, MITTE + 360
        c.move_to(x0, y - 300)
        c.curve_to(MITTE - 120, y - 230, MITTE + 120, y - 230, x1, y - 300)
        c.stroke()
        for k in range(13):
            u = k / 12
            if u > lk:
                break
            bx = (1 - u) ** 3 * x0 + 3 * (1 - u) ** 2 * u * (MITTE - 120) + 3 * (1 - u) * u ** 2 * (MITTE + 120) + u ** 3 * x1
            by = (1 - u) ** 3 * (y - 300) + 3 * (1 - u) ** 2 * u * (y - 230) + 3 * (1 - u) * u ** 2 * (y - 230) + u ** 3 * (y - 300)
            c.set_source_rgba(*(GOLD if k % 2 else (1, 0.95, 0.75)), lk)
            c.arc(bx, by + 10, 9, 0, 2 * math.pi)
            c.fill()
    bild = zu_pil(fl)
    text(bild, (px + 30, py - 22), L('Port-Louis'), es.titel_schrift(40), anker='la')
    text(bild, (MITTE, 1340), L('Weihnachtsmärkte im Dezember'), es.titel_schrift(52), anker='ma',
         deckkraft=phase(t, T(s, 0.8), 0.5))  # „Dezember“
    text(bild, (MITTE, 1420), L('z. B. Caudan Waterfront, Port-Louis').upper(), es.mono(28, True), AKZENT_PIL, 'ma',
         phase(t, T(s, 3.25), 0.6))  # „Caudan“
    return bild


def gebaeude(c: cairo.Context, art: str, x: float, y: float, a: float) -> None:
    """Amt (Säulen), Schule (Glocke), Bank (Münze); Grundlinie bei y, etwa 200 breit."""
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(7)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if art == 'amt':
        c.move_to(x - 95, y - 140)
        c.line_to(x, y - 195)
        c.line_to(x + 95, y - 140)
        c.close_path()
        c.stroke()
        for dx in (-60, -20, 20, 60):
            c.move_to(x + dx, y - 125)
            c.line_to(x + dx, y - 15)
            c.stroke()
        c.move_to(x - 100, y)
        c.line_to(x + 100, y)
        c.stroke()
    elif art == 'schule':
        c.rectangle(x - 85, y - 120, 170, 120)
        c.stroke()
        c.move_to(x - 100, y - 115)
        c.line_to(x, y - 180)
        c.line_to(x + 100, y - 115)
        c.stroke()
        c.arc(x, y - 135, 14, 0, 2 * math.pi)  # Glocke/Uhr im Giebel
        c.stroke()
        c.rectangle(x - 22, y - 60, 44, 60)
        c.stroke()
    else:  # bank
        c.rectangle(x - 85, y - 140, 170, 140)
        c.stroke()
        c.arc(x, y - 70, 38, 0, 2 * math.pi)
        c.stroke()
        c.move_to(x, y - 92)
        c.line_to(x, y - 48)
        c.stroke()


def schloss(c: cairo.Context, x: float, y: float, a: float) -> None:
    if a <= 0:
        return
    c.set_source_rgba(*ROT, a)
    runde_box(c, x - 32, y - 10, 64, 52, 8)
    c.fill()
    c.set_line_width(9)
    c.arc(x, y - 12, 20, math.pi, 2 * math.pi)
    c.stroke()


WORT_GEBAEUDE = (1.65, 2.5, 3.05)  # „Behörden“, „Schulen“, „Bankfilialen“


def szene_geschlossen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    arten = (('amt', 'Behörden'), ('schule', 'Schulen'), ('bank', 'Bankfilialen'))
    xs = (MITTE - 290, MITTE, MITTE + 290)
    for i, (art, _) in enumerate(arten):
        a = phase(t, T(s, WORT_GEBAEUDE[i]), 0.5)
        gebaeude(c, art, xs[i], 680, a)
        schloss(c, xs[i] + 80, 500, phase(t, T(s, 3.8 + i * 0.2), 0.4))  # „geschlossen“
    zwei = phase(t, T(s, 5.35), 0.6)  # „Wer arbeiten muss …“
    for k in range(6):  # zwei Münzstapel
        for j, x in enumerate((MITTE - 90, MITTE + 90)):
            h = phase(t, T(s, 5.5 + j * 0.5 + k * 0.06), 0.25)
            if h > 0:
                c.set_source_rgba(*GOLD, h * zwei)
                c.save()
                c.translate(x, 1220 - k * 34)
                c.scale(1, 0.32)
                c.arc(0, 0, 72, 0, 2 * math.pi)
                c.restore()
                c.fill()
                c.set_source_rgba(0.55, 0.4, 0.1, h * zwei)
                c.set_line_width(2)
                c.save()
                c.translate(x, 1220 - k * 34)
                c.scale(1, 0.32)
                c.arc(0, 0, 72, 0, 2 * math.pi)
                c.restore()
                c.stroke()
    bild = zu_pil(fl)
    text(bild, (MITTE, 330), L('Am Feiertag geschlossen'), es.titel_schrift(64), anker='ma', deckkraft=phase(t, T(s, 0.75), 0.5))
    for i, (_, name) in enumerate(arten):
        text(bild, (xs[i], 720), L(name), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, T(s, WORT_GEBAEUDE[i]), 0.5))
    text(bild, (MITTE, 860), L('Arbeit am Feiertag'), es.titel_schrift(56), anker='ma', deckkraft=zwei)
    text(bild, (MITTE + 210, 1040), '2×', es.titel_schrift(110), GOLD_PIL, 'la',
         phase(t, T(s, 7.4), 0.5))  # „doppelten“
    text(bild, (MITTE, 1290), L('mindestens doppelter Lohn'), es.text_schrift(48), es.WEISS, 'ma',
         phase(t, T(s, 7.4), 0.5))
    return bild


def datum_kurz(tag: dt.date) -> str:
    if lv.SPRACHE == 'en':
        return tag.strftime('%d %b %Y').lstrip('0')
    return tag.strftime('%d.%m.%Y') if lv.SPRACHE == 'de' else tag.strftime('%d/%m/%Y')


TERMINE = (dt.date(2026, 12, 25), dt.date(2027, 12, 25))  # Dossier Feiertage, Termine
WOCHENTAG_LANG = ('Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag')


def kalenderblatt(c: cairo.Context, x: float, y: float, a: float) -> None:
    c.set_source_rgba(1, 1, 1, 0.95 * a)
    runde_box(c, x - 170, y, 340, 300, 22)
    c.fill()
    c.set_source_rgba(*ROT, a)
    runde_box(c, x - 170, y, 340, 70, 22)
    c.fill()
    c.rectangle(x - 170, y + 40, 340, 30)
    c.fill()


def szene_termin(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    weg = 1 - phase(t, T(s, 4.6), 0.6)  # Kalender weichen der Schlusskarte, „Alle Feiertage …“
    xs = (MITTE - 195, MITTE + 195)
    for i, x in enumerate(xs):
        kalenderblatt(c, x, 520 + 30 * (1 - phase(t, T(s, 1.45 + i * 0.4), 0.5)), phase(t, T(s, 1.45 + i * 0.4), 0.5) * weg)
    schluss = phase(t, T(s, 4.65), 0.7)
    if schluss > 0:
        c.set_source_rgba(*AKZENT, schluss)
        runde_box(c, MITTE - 60, 1180, 120, 10, 5)
        c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 330), L('Jedes Jahr am 25. Dezember'), es.titel_schrift(60), anker='ma',
         deckkraft=phase(t, T(s, 0.45), 0.5) * weg)  # „Weihnachten ist jedes Jahr …“
    for i, (x, tag) in enumerate(zip(xs, TERMINE)):
        a = phase(t, T(s, 1.45 + i * 0.4), 0.5) * weg  # „jedes Jahr“
        dy = 30 * (1 - phase(t, T(s, 1.45 + i * 0.4), 0.5))
        text(bild, (x, 538 + dy), str(tag.year), es.mono(34, True), es.WEISS, 'ma', a)
        text(bild, (x, 630 + dy), L(WOCHENTAG_LANG[tag.weekday()]), es.text_schrift(42), es.NAVY, 'ma', a)
        text(bild, (x, 690 + dy), datum_kurz(tag), es.titel_schrift(52), es.NAVY, 'ma', a)
    if schluss > 0:  # Schlusskarte: Logo, Adresse, Dossier mit Stand
        logo = es.logo_weiss(220, round(schluss, 2))
        bild.paste(logo, (MITTE - 110, 560), logo)
        text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=schluss)
        text(bild, (MITTE, 980), L('Dossier Feiertage auf Mauritius'), es.text_schrift(44), es.HELLBLAU, 'ma',
             schluss)
        text(bild, (MITTE, 1060), L('Stand: 29.11.2026').upper(), es.mono(28, True), AKZENT_PIL, 'ma', schluss)
    return bild


SZENEN = [
    Szene(1, 'Weihnachten auf Mauritius, ein Fest im Hochsommer.', '', szene_titel),
    Szene(2, 'Weihnachten feiert die Geburt Jesu Christi. Es ist eines der wichtigsten Feste der Christen.',
          'Wikipedia', szene_geburt),
    Szene(3, 'Die Vorbereitung beginnt mit dem Advent, gefeiert wird am 25. Dezember.', 'Wikipedia', szene_advent),
    Szene(4, 'Mauritius liegt auf der Südhalbkugel, dort ist im Dezember Hochsommer.', 'Dossier Feiertage',
          szene_suedhalbkugel, pause_nach=1.2),
    Szene(5, 'Rund 398.000 Menschen im Land sind Christen, das sind 32,3 Prozent. Die meisten, rund 308.000, '
             'sind katholisch.', 'Statistics Mauritius, Volkszählung 2022', szene_christen),
    Szene(6, 'Gefeiert wird aber weit über die christliche Gemeinschaft hinaus.', 'Dossier Feiertage', szene_alle,
          pause_nach=1.2),
    Szene(7, 'Die Hauptkirche der Katholiken ist die Kathedrale Saint-Louis in Port-Louis, Bischofssitz seit 1847. '
             'Dort und in den anderen Kirchen gibt es Weihnachtsmessen.', 'allAfrica', szene_kathedrale),
    Szene(8, 'Im Dezember gibt es große Märkte, etwa am Caudan Waterfront.', 'Expat.com', szene_maerkte,
          pause_nach=1.2),
    Szene(9, 'Am Feiertag haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, bekommt '
             'mindestens den doppelten Lohn.', "Workers' Rights Act 2019", szene_geschlossen, pause_nach=1.2),
    Szene(10, 'Weihnachten ist jedes Jahr am 25. Dezember. Alle Feiertage finden Sie im Dossier auf '
              'gazet.morisyen.de.', 'Büro des Premierministers', szene_termin, pause_nach=1.4),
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

# Wort-Anker je Szene (deutsch, englisch, französisch), in der Reihenfolge der Wörter: bilden die Einsatzzeiten der
# deutschen Fassung auf die Wörter der anderen Sprachen ab (lernvideo.T).
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('Fest', 'midsummer', 'fête')],
    2: [('Geburt', 'birth', 'naissance')],
    3: [('Vorbereitung', '', 'préparation'), ('Advent', 'Advent', 'Avent'),
        ('gefeiert', 'celebrated', 'fête'), ('25.', '25', '25')],
    4: [('Süd', 'southern', 'sud'), ('dort', 'where', ''),
        ('Dezember', 'December', 'décembre')],
    5: [('Christen', 'Christians', 'chrétiennes'), ('32', '32', '32'), ('308', '308', '308')],
    6: [('weit', 'well', 'bien')],
    7: [('Hauptkirche', 'main', 'principale'), ('Kathedrale', 'Cathedral', 'cathédrale'),
        ('Bischofssitz', 'bishop', 'siège'), ('1847', '1847', '1847')],
    8: [('Märkte', 'markets', 'marchés'), ('etwa', 'example', 'exemple')],
    9: [('Behörden', 'offices', 'administrations'), ('Schulen', 'schools', 'écoles'), ('Bankfilialen', 'bank', 'agences'),
        ('geschlossen', 'closed', 'fermées'), ('doppelten', 'double', 'double')],
    10: [('25.', '25', '25')],
}

UI: dict[str, dict[str, str]] = {
    'en': {
        'Weihnachten': 'Christmas', 'auf Mauritius': 'in Mauritius', 'Ein Fest im Hochsommer': 'A midsummer feast',
        'Geburt Jesu': 'Birth of Jesus', 'Eines der wichtigsten Feste der Christen':
        'One of the most important Christian festivals', 'Advent': 'Advent', 'Dezember': 'December',
        'Mo': 'Mon', 'Di': 'Tue', 'Mi': 'Wed', 'Do': 'Thu', 'Fr': 'Fri', 'Sa': 'Sat', 'So': 'Sun',
        'Äquator': 'Equator', 'Mauritius': 'Mauritius', 'Südhalbkugel': 'Southern hemisphere',
        'Im Dezember: Hochsommer': 'December: high summer', 'rund': 'around', 'Christen': 'Christians',
        'davon': 'of whom', 'katholisch': 'Catholic', '1 Figur = 1 % der Bevölkerung': '1 figure = 1% of the population',
        'Ein Fest für viele': 'A feast for many', 'Gefeiert wird weit über die christliche Gemeinschaft hinaus':
        'Celebrated well beyond the Christian community', 'Kathedrale Saint-Louis': 'Saint-Louis Cathedral',
        "Bischofssitz seit 1847": "Bishop's seat since 1847", 'Weihnachtsmessen in allen Kirchen':
        'Christmas masses in all churches', 'Weihnachtsmärkte im Dezember': 'Christmas markets in December',
        'z. B. Caudan Waterfront, Port-Louis': 'e.g. Caudan Waterfront, Port Louis',
        'Am Feiertag geschlossen': 'Closed on the holiday', 'Behörden': 'Government offices', 'Schulen': 'Schools',
        'Bankfilialen': 'Bank branches', 'Arbeit am Feiertag': 'Working on the holiday',
        'mindestens doppelter Lohn': 'at least double pay', 'Jedes Jahr am 25. Dezember': 'Every year on 25 December',
        'Montag': 'Monday', 'Dienstag': 'Tuesday', 'Mittwoch': 'Wednesday', 'Donnerstag': 'Thursday',
        'Freitag': 'Friday', 'Samstag': 'Saturday', 'Sonntag': 'Sunday',
        'Dossier Feiertage auf Mauritius': 'Explainer: public holidays in Mauritius',
        'Stand: 29.11.2026': 'As of 29 Nov 2026', 'Port-Louis': 'Port Louis',
        'Dossier Feiertage': 'Explainer: public holidays', 'Statistics Mauritius, Volkszählung 2022':
        'Statistics Mauritius, 2022 census', 'Büro des Premierministers': "Prime Minister's Office",
    },
    'fr': {
        'Weihnachten': 'Noël', 'auf Mauritius': 'à Maurice', 'Ein Fest im Hochsommer': 'Une fête en plein été',
        'Geburt Jesu': 'Naissance de Jésus', 'Eines der wichtigsten Feste der Christen':
        'L’une des plus grandes fêtes chrétiennes', 'Advent': 'Avent', 'Dezember': 'Décembre',
        'Mo': 'lu', 'Di': 'ma', 'Mi': 'me', 'Do': 'je', 'Fr': 've', 'Sa': 'sa', 'So': 'di',
        'Äquator': 'Équateur', 'Mauritius': 'Maurice', 'Südhalbkugel': 'Hémisphère sud',
        'Im Dezember: Hochsommer': 'En décembre, plein été', 'rund': 'environ', 'Christen': 'chrétiens',
        'davon': 'dont', 'katholisch': 'catholiques', '1 Figur = 1 % der Bevölkerung': '1 personnage = 1 % de la population',
        'Ein Fest für viele': 'Une fête partagée', 'Gefeiert wird weit über die christliche Gemeinschaft hinaus':
        'Célébrée bien au-delà de la communauté chrétienne', 'Kathedrale Saint-Louis': 'Cathédrale Saint-Louis',
        'Bischofssitz seit 1847': 'Siège épiscopal depuis 1847', 'Weihnachtsmessen in allen Kirchen':
        'Messes de Noël dans toutes les églises', 'Weihnachtsmärkte im Dezember': 'Marchés de Noël en décembre',
        'z. B. Caudan Waterfront, Port-Louis': 'p. ex. Caudan Waterfront, Port-Louis',
        'Am Feiertag geschlossen': 'Fermé les jours fériés', 'Behörden': 'Administrations', 'Schulen': 'Écoles',
        'Bankfilialen': 'Agences bancaires', 'Arbeit am Feiertag': 'Travail un jour férié',
        'mindestens doppelter Lohn': 'au moins le double du salaire', 'Jedes Jahr am 25. Dezember':
        'Chaque année le 25 décembre',
        'Montag': 'lundi', 'Dienstag': 'mardi', 'Mittwoch': 'mercredi', 'Donnerstag': 'jeudi', 'Freitag': 'vendredi',
        'Samstag': 'samedi', 'Sonntag': 'dimanche',
        'Dossier Feiertage auf Mauritius': 'Dossier : les jours fériés à Maurice',
        'Stand: 29.11.2026': 'Situation au 29/11/2026',
        'Dossier Feiertage': 'Dossier jours fériés', 'Statistics Mauritius, Volkszählung 2022':
        'Statistics Mauritius, recensement 2022', 'Büro des Premierministers': 'Bureau du Premier ministre',
    },
}

QUELLEN = [
    ('Wikipedia – Christmas', 'https://en.wikipedia.org/wiki/Christmas'),
    ('Statistics Mauritius – 2022 Housing and Population Census, Vol. II',
     'https://statsmauritius.govmu.org/Documents/Census_and_Surveys/Census2022/HPC_TR_Vol2_Demography_Yr22.pdf'),
    ('allAfrica – Cathédrale Saint-Louis', 'https://fr.allafrica.com/stories/202508270483.html'),
    ('Expat.com – Réveillon à Maurice',
     'https://www.expat.com/fr/expat-mag/12252-votre-premier-reveillon-a-maurice-idees-et-bons-plans-pour-les-fetes.html'),
    ("Workers' Rights Act 2019 (consolidated, 9 August 2025)",
     "https://labour.govmu.org/Documents/Legislations/THE%20WORKERS%20RIGHTS%20Act%202019/"
     "A%20Consolidated%20Version%20of%20the%20Workers'%20Rights%20Act%202019%20as%20at%209%20August%202025.pdf"),
    ("Prime Minister's Office – Public Holidays 2027", 'https://pmo.govmu.org/Communique/Public_Holidays_2027.pdf'),
]

VORSCHAU_FOTO = None  # gezeichnet, siehe vorschau_grafik()
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Weihnachten', 'auf Mauritius'], 'zahl': '25.12.',
           'zahl_text': 'Fest im Hochsommer', 'stand': 'FEIERTAGE AUF MAURITIUS', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Christmas', 'in Mauritius'], 'zahl': '25 Dec',
           'zahl_text': 'a midsummer feast', 'stand': 'PUBLIC HOLIDAYS IN MAURITIUS', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Noël', 'à Maurice'], 'zahl': '25/12',
           'zahl_text': 'une fête en plein été', 'stand': 'JOURS FÉRIÉS À MAURICE', 'foto': ''},
}


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: Sonne und Weihnachtsstern über dem Stall, Akzentfarbe „christlich“."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    verlauf = cairo.LinearGradient(0, 0, 0, hoehe)
    verlauf.add_color_stop_rgb(0, *lv.hex_rgb(es.NAVY))
    verlauf.add_color_stop_rgb(1, *lv.hex_rgb(es.NAVY_TIEF))
    c.set_source(verlauf)
    c.paint()
    m = min(breite, hoehe) / 720
    c.scale(m, m)
    mx = breite / m / 2
    sonne(c, mx - 170, 210, 1.0, dreh=0.2)
    kegel = cairo.LinearGradient(0, 260, 0, 560)
    kegel.add_color_stop_rgba(0, *GOLD, 0.3)
    kegel.add_color_stop_rgba(1, *GOLD, 0)
    c.set_source(kegel)
    c.move_to(mx + 60, 250)
    c.line_to(mx + 90, 250)
    c.line_to(mx + 220, 560)
    c.line_to(mx - 70, 560)
    c.close_path()
    c.fill()
    stern(c, mx + 75, 210, 70, 1.0)
    stall(c, mx + 75, 640, 1.0)
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


_SERIE = {'de': 'Feiertage auf Mauritius', 'en': 'Public holidays in Mauritius', 'fr': 'Les jours fériés à Maurice'}
YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Weihnachten auf Mauritius: Fest im Hochsommer #Shorts | Gazet Morisyen erklärt',
        'text': ('Weihnachten auf Mauritius: ein christliches Fest mitten im Südsommer, gefeiert weit über die '
                 'christliche Gemeinschaft hinaus. Wer feiert, wo gefeiert wird und was am Feiertag gilt.\n\n'
                 f'Reihe „{_SERIE["de"]}“. Alle Feiertage, Termine und Quellen im Dossier (Stand: 29.11.2026):\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Weihnachten', 'Feiertage', 'Feiertag', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Christmas in Mauritius: a midsummer feast #Shorts | Gazet Morisyen explains',
        'text': ('Christmas in Mauritius: a Christian feast at the height of the southern summer, celebrated well '
                 'beyond the Christian community. Who celebrates, where, and what applies on the public holiday.\n\n'
                 f'Series "{_SERIE["en"]}". All public holidays, dates and sources in our explainer '
                 f'(as of 29 November 2026):\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'Christmas', 'public holidays', 'holiday', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Noël à Maurice : une fête en plein été #Shorts | Gazet Morisyen explique',
        'text': ("Noël à Maurice : une fête chrétienne en plein été austral, célébrée bien au-delà de la communauté "
                 "chrétienne. Qui la fête, où, et ce qui s'applique le jour férié.\n\n"
                 f'Série « {_SERIE["fr"]} ». Tous les jours fériés, dates et sources dans notre dossier '
                 f'(situation au 29 novembre 2026) :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'Noël', 'jours fériés', 'jour férié', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
