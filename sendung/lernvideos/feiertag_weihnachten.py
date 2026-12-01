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


def raster(c: cairo.Context, t: float, s: Szene, alle_an: float = 0.0, fertig: bool = False) -> tuple[float, float]:
    """100 Figuren; 32 werden christlich (Akzent), davon 25 katholisch (dunkler). Gibt (Christen, Katholiken)
    als Fortschritt 0–1 zurück. alle_an: die übrigen Figuren leuchten nacheinander mit auf (Szene 6)."""
    christen = 1.0 if fertig else phase(t, s.satz_start(0) + 0.4, 2.0)
    kath = phase(t, s.satz_start(1) + 0.3, 1.2) if len(s.saetze) > 1 and not fertig else 0.0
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


def szene_alle(t: float, s: Szene) -> Image.Image:
    """Das Raster aus Szene 5 bleibt; die übrigen Figuren leuchten nacheinander mit auf."""
    fl, c = leinwand()
    raster(c, t, s, alle_an=phase(t, 0.6, 2.6), fertig=True)
    bild = zu_pil(fl)
    weg = 1 - phase(t, 0.0, 0.5)
    text(bild, (MITTE, 250), lv.prozent(ANTEIL, 1), es.titel_schrift(120), AKZENT_PIL, 'ma', weg)
    a = phase(t, 0.4, 0.6)
    text(bild, (MITTE, 290), L('Ein Fest für viele'), es.titel_schrift(84), anker='ma', deckkraft=a)
    zentriert(bild, 420, L('Gefeiert wird weit über die christliche Gemeinschaft hinaus'), es.text_schrift(40),
              es.HELLBLAU, phase(t, 0.9, 0.6), breite=820)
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
    px, py = ort(c, punkt, PORT_LOUIS, t, 0.5)
    k = phase(t, 0.9, 0.8)
    kathedrale(c, MITTE, 1260, k)
    m = phase(t, s.satz_start(1) - 0.1, 0.6)
    for i, (dx, dy) in enumerate(((-300, -330), (300, -380), (-260, -40), (280, -60))):  # Lichter der Messe
        stern(c, MITTE + dx, 1260 + dy, 22, m * phase(t, s.satz_start(1) + i * 0.25, 0.4))
    bild = zu_pil(fl)
    text(bild, (px + 30, py - 22), 'Port-Louis', es.titel_schrift(40), anker='la', deckkraft=phase(t, 0.5, 0.5))
    text(bild, (MITTE, 1290), L('Kathedrale Saint-Louis'), es.titel_schrift(56), anker='ma', deckkraft=k)
    text(bild, (MITTE, 1370), L('Bischofssitz seit 1847').upper(), es.mono(30, True), AKZENT_PIL, 'ma',
         phase(t, 2.6, 0.6))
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
        marktstand(c, MITTE + dx, y - 20 * (1 - phase(t, 0.4 + i * 0.3, 0.5)), phase(t, 0.4 + i * 0.3, 0.5),
                   farben[i])
    lk = phase(t, 1.4, 1.0)  # Lichterkette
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
    text(bild, (px + 30, py - 22), 'Port-Louis', es.titel_schrift(40), anker='la')
    text(bild, (MITTE, 1340), L('Weihnachtsmärkte im Dezember'), es.titel_schrift(52), anker='ma',
         deckkraft=phase(t, 0.3, 0.5))
    text(bild, (MITTE, 1420), L('z. B. Caudan Waterfront, Port-Louis').upper(), es.mono(28, True), AKZENT_PIL, 'ma',
         phase(t, 1.6, 0.6))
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


def szene_geschlossen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    arten = (('amt', 'Behörden'), ('schule', 'Schulen'), ('bank', 'Bankfilialen'))
    xs = (MITTE - 290, MITTE, MITTE + 290)
    for i, (art, _) in enumerate(arten):
        a = phase(t, 0.3 + i * 0.35, 0.5)
        gebaeude(c, art, xs[i], 680, a)
        schloss(c, xs[i] + 80, 500, phase(t, 1.6 + i * 0.35, 0.4))
    zwei = phase(t, s.satz_start(1), 0.6)
    for k in range(6):  # zwei Münzstapel
        for j, x in enumerate((MITTE - 90, MITTE + 90)):
            h = phase(t, s.satz_start(1) + 0.2 + j * 0.5 + k * 0.06, 0.25)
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
    text(bild, (MITTE, 330), L('Am Feiertag geschlossen'), es.titel_schrift(64), anker='ma', deckkraft=phase(t, 0, 0.5))
    for i, (_, name) in enumerate(arten):
        text(bild, (xs[i], 720), L(name), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, 0.3 + i * 0.35, 0.5))
    text(bild, (MITTE, 860), L('Arbeit am Feiertag'), es.titel_schrift(56), anker='ma', deckkraft=zwei)
    text(bild, (MITTE + 210, 1040), '2×', es.titel_schrift(110), GOLD_PIL, 'la',
         phase(t, s.satz_start(1) + 1.3, 0.5))
    text(bild, (MITTE, 1290), L('mindestens doppelter Lohn'), es.text_schrift(48), es.WEISS, 'ma',
         phase(t, s.satz_start(1) + 1.3, 0.5))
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
    ende = s.satz_start(1) - 0.3  # Kalender weichen der Schlusskarte
    weg = 1 - phase(t, ende, 0.6)
    xs = (MITTE - 195, MITTE + 195)
    for i, x in enumerate(xs):
        kalenderblatt(c, x, 520 + 30 * (1 - phase(t, 0.3 + i * 0.4, 0.5)), phase(t, 0.3 + i * 0.4, 0.5) * weg)
    schluss = phase(t, s.satz_start(1), 0.7)
    if schluss > 0:
        c.set_source_rgba(*AKZENT, schluss)
        runde_box(c, MITTE - 60, 1180, 120, 10, 5)
        c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 330), L('Jedes Jahr am 25. Dezember'), es.titel_schrift(60), anker='ma',
         deckkraft=phase(t, 0, 0.5) * weg)
    for i, (x, tag) in enumerate(zip(xs, TERMINE)):
        a = phase(t, 0.3 + i * 0.4, 0.5) * weg
        dy = 30 * (1 - phase(t, 0.3 + i * 0.4, 0.5))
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
