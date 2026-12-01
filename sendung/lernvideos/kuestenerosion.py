"""
Lernvideo „Verschwindet Mauritius' Traumküste?“ (Dossier Küstenerosion): Szenen, Texte je Sprache und
YouTube-Metadaten. Gebaut mit dem Baukasten lernvideo.py.

Stand der Arbeit: Sprechertexte (Deutsch). Die Grafik-Animationen folgen nach der Freigabe des Tons;
bis dahin zeigt jede Szene eine Platzhalter-Grafik.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

from PIL import Image, ImageDraw

import math

import cairo

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import (B, H, HELL, L, ROT, Szene, T, WASSER, WEISS, leinwand, phase, runde_box, text, ueberschrift,
                       zahl_de, zu_pil)

STAMM = 'lernvideo-kuestenerosion'  # Dateinamen: lernvideo-kuestenerosion.mp4, …-en.mp4, …-fr.mp4
STAND_DATUM = dt.date(2026, 12, 1)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/kuestenerosion'

STAND = {'de': 'Stand: 1. Dezember 2026', 'en': 'As of 1 December 2026', 'fr': 'Situation au 1er décembre 2026'}


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    """Platzhalter, bis die Animationen nach der Freigabe des Tons gebaut werden."""
    fl, _c = leinwand()
    return zu_pil(fl)


# ----------------------------------------------------------------- Zeichenhilfen (Strandquerschnitt u. a.)

SAND = (0.91, 0.80, 0.58)
SAND_PIL = (232, 204, 148)
DUNKEL = (13, 32, 62)  # Text auf hellem Sand
WASSER_Y = 650  # Wasserlinie im Querschnitt
SHORE_X0 = 900  # Strandlinie im Ausgangszustand
M_PX = 9.0  # Pixel je Meter im Querschnitt (30 m = 270 px, stark vereinfacht)


def pfad_laenge(c: cairo.Context) -> float:
    gesamt, letzter = 0.0, None
    for art, pts in c.copy_path_flat():
        if art == cairo.PATH_MOVE_TO:
            letzter = pts
        elif art == cairo.PATH_LINE_TO and letzter is not None:
            gesamt += math.hypot(pts[0] - letzter[0], pts[1] - letzter[1])
            letzter = pts
    return gesamt


def strand_profil(xs: float, wasser_y: float = WASSER_Y, kante: float = 0.0) -> list[tuple[float, float]]:
    """Oberkante des Sandes im Querschnitt (Meer links, Land rechts); xs = Strandlinie.
    kante 0..1 blendet eine Abbruchkante (steile Stufe) ein."""
    def mix(a, b):
        return (a[0] + (b[0] - a[0]) * kante, a[1] + (b[1] - a[1]) * kante)

    return [(-20, 805), (xs - 560, 800), (xs - 260, 770), (xs, wasser_y + 4),
            mix((xs + 125, wasser_y - 33), (xs + 105, wasser_y - 4)),
            mix((xs + 250, wasser_y - 70), (xs + 112, wasser_y - 105)),
            (xs + 430, wasser_y - 125), (xs + 540, 490), (xs + 700, 478), (B + 40, 478)]


def strand(c: cairo.Context, t: float, xs: float, wasser_y: float = WASSER_Y, a: float = 1.0,
           bewuchs: float = 0.0, kante: float = 0.0, amp=None) -> None:
    """Meer, Wellenlinie und Sand im Querschnitt. amp(x) = Wellenhöhe an der Stelle x (Standard 5)."""
    c.save()
    c.set_source_rgba(*WASSER, 0.30 * a)
    c.rectangle(0, wasser_y, B, 985 - wasser_y)
    c.fill()
    c.set_line_width(4)
    c.set_source_rgba(*WASSER, 0.95 * a)
    for i in range(0, int(xs) + 40, 16):
        h = amp(i) if amp else 5
        y = wasser_y + h * math.sin(i / 55 + t * 1.8)
        (c.move_to if i == 0 else c.line_to)(i, y)
    c.stroke()
    p = strand_profil(xs, wasser_y, kante)
    c.move_to(*p[0])
    for q in p[1:]:
        c.line_to(*q)
    c.line_to(B + 40, 985)
    c.line_to(-20, 985)
    c.close_path()
    c.set_source_rgba(*SAND, a)
    c.fill()
    if bewuchs > 0:  # Dünengras
        c.set_source_rgba(*WASSER, 0.9 * a * bewuchs)
        c.set_line_width(5)
        for gx in range(int(xs + 600), B, 46):
            c.move_to(gx, 480)
            c.curve_to(gx + 4, 450, gx + 10, 440, gx + 18, 430)
            c.stroke()
    c.restore()


def doppelpfeil(c: cairo.Context, x0: float, x1: float, y: float, a: float, farbe=ROT) -> None:
    if a <= 0 or abs(x1 - x0) < 4:
        return
    c.set_source_rgba(*farbe, a)
    c.set_line_width(6)
    c.move_to(x0, y)
    c.line_to(x1, y)
    c.stroke()
    for xe, r in ((x0, 1), (x1, -1)):
        c.move_to(xe, y)
        c.line_to(xe + r * 22, y - 15)
        c.line_to(xe + r * 22, y + 15)
        c.close_path()
        c.fill()


def gestrichelt(c: cairo.Context, x0: float, y0: float, x1: float, y1: float, a: float, farbe=HELL) -> None:
    c.set_source_rgba(*farbe, a)
    c.set_line_width(3)
    c.set_dash([10, 9])
    c.move_to(x0, y0)
    c.line_to(x1, y1)
    c.stroke()
    c.set_dash([])


def schild(bild: Image.Image, xy, inhalt: str, groesse: int = 34, farbe=es.HELLBLAU, a: float = 1.0,
           anker: str = 'ma') -> None:
    text(bild, xy, inhalt, es.mono(groesse, True), farbe, anker, a)


# ----------------------------------------------------------------- Szenen 1–5 (Pilot)
# Einsatzzeiten (Sekunden ab Szenenbeginn) hängen am gesprochenen Wort. Sie stammen aus der freigegebenen deutschen
# Tonspur (Wortzeiten per Spracherkennung, plus 0,12 s Ausgleich, weil die Erkennung etwas früh liegt). Ändert sich der
# Ton, müssen sie neu bestimmt werden (siehe lernvideo_pruefen.py transkript).

def szene_tamarin(t: float, s: Szene) -> Image.Image:
    """Szene 1: Strand von Tamarin verliert 30 m Breite."""
    rueck = phase(t, T(s, 3.1), 2.3) * 30 * M_PX  # 30 m, ab „verliert“
    xs = SHORE_X0 + rueck
    fl, c = leinwand()
    strand(c, t, xs, a=phase(t, T(s, 0), 0.6))
    p = phase(t, T(s, 4.9), 0.7)  # „30 Meter“
    if p > 0:  # alte Strandlinie und Maßpfeil
        gestrichelt(c, SHORE_X0, WASSER_Y - 10, SHORE_X0, WASSER_Y - 190, p * 0.9)
        gestrichelt(c, xs, WASSER_Y - 10, xs, WASSER_Y - 190, p * 0.9)
        doppelpfeil(c, SHORE_X0 + 3, xs - 3, WASSER_Y - 160, p)
    bild = zu_pil(fl)
    schild(bild, (B / 2, 190), L('TAMARIN · BIS ENDE APRIL 2026'), 34, es.HELLBLAU, phase(t, T(s, 0.9), 0.6))
    a = phase(t, T(s, 5.2), 0.7)
    text(bild, ((SHORE_X0 + xs) / 2, WASSER_Y - 290), L('30 m Breite'), es.titel_schrift(70), (255, 120, 128), 'ma', a)
    text(bild, ((SHORE_X0 + xs) / 2, WASSER_Y - 205), L('auf 150 m Länge'), es.mono(28, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 6.55), 0.7))
    a2 = phase(t, T(s, 10.3), 0.7)  # „kein Einzelfall“
    text(bild, (B / 2, 860), L('Kein Einzelfall'), es.titel_schrift(96), DUNKEL, 'ma', a2)
    return bild


def szene_frage(t: float, s: Szene) -> Image.Image:
    """Szene 2: Inselumriss, Küste färbt sich rot, 32 und 37 km."""
    fl, c = leinwand()
    x0, y0, h = 170, 300, 470
    auf = phase(t, T(s, 0.3), 0.8)
    punkt = lv.insel_pfad(c, x0, y0, h)
    c.set_source_rgba(1, 1, 1, 0.13 * auf)
    c.fill_preserve()
    laenge = pfad_laenge(c)
    c.set_source_rgba(*HELL, 0.5 * auf)
    c.set_line_width(3)
    c.stroke_preserve()
    rot = phase(t, T(s, 9.4), 2.2)  # „Erosion betroffen“
    if rot > 0:
        c.set_source_rgba(*ROT, 0.95)
        c.set_line_width(9)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_dash([laenge * rot, laenge * 2])
        c.stroke()
        c.set_dash([])
    c.new_path()
    # Balken 32 und 37 km (waagerecht)
    bx, bmax = 1020, 640
    for i, (km, name, quelle) in enumerate(((32, 'über 32 km', "L'Express"), (37, 'über 37 km', 'Defimedia · NDC 3.0'))):
        p = phase(t, T(s, (5.6, 7.2)[i]), 0.9)  # „32“, „37“
        y = 420 + i * 190
        c.set_source_rgba(*ROT, 0.95 if p > 0 else 0)
        runde_box(c, bx, y, bmax * km / 37 * p + 0.01, 74, 10)
        c.fill()
    bild = zu_pil(fl)
    ueberschrift(bild, L("Verschwindet Mauritius' Traumküste?"), t - 0.3, 140)
    for i, (name, quelle) in enumerate((('über 32 km', "L'Express"), ('über 37 km', 'Defimedia · NDC 3.0'))):
        p = phase(t, T(s, (5.7, 7.3)[i]), 0.6)
        y = 420 + i * 190
        text(bild, (bx, y - 52), L(name), es.titel_schrift(46), es.WEISS, 'la', p)
        text(bild, (bx, y + 90), L(quelle), es.mono(24, True), es.HELLBLAU, 'la', p)
    text(bild, (x0 + 330, y0 + h + 50), L('von Erosion betroffene Küste'), es.mono(26, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 9.0), 0.6))
    text(bild, (B / 2, 905), L('STAND: ANFANG DEZEMBER 2026'), es.mono(30, True), es.HELLBLAU, 'ma',
         phase(t, s.satz_start(2) if len(s.saetze) > 2 else 99, 0.6))
    return bild


def sandkoerner(c: cairo.Context, t: float, xs: float, n: int, richtung: float, a: float) -> None:
    """Kleine Sandkörner, die entlang des Strands wandern (richtung > 0 = vom Land zum Meer)."""
    c.set_source_rgba(*SAND, 0.95 * a)
    for k in range(n):
        u = (k * 0.6180339) % 1.0
        v = (k * 0.3819660 + 0.17) % 1.0
        ph = (t * 0.35 * richtung + u) % 1.0
        x = xs - 200 + ph * 520
        y = WASSER_Y - 110 + v * 140 - 60 * math.sin(math.pi * ph)
        c.arc(x, y, 8, 0, 2 * math.pi)
        c.fill()


def szene_vorrat(t: float, s: Szene) -> Image.Image:
    """Szene 3: Ein Strand ist ein Vorrat aus Sand, der in Bewegung ist."""
    fl, c = leinwand()
    xs = SHORE_X0 - 100
    strand(c, t, xs, a=phase(t, T(s, 0), 0.6))
    a = phase(t, T(s, 2.9), 0.8)  # „Vorrat“
    sandkoerner(c, t, xs, 70, -1, a)
    # Klammer über dem Sandvorrat
    if a > 0:
        c.set_source_rgba(*HELL, 0.8 * a)
        c.set_line_width(5)
        c.move_to(xs - 40, 395)
        c.line_to(xs - 40, 380)
        c.line_to(xs + 700, 380)
        c.line_to(xs + 700, 395)
        c.stroke()
    bild = zu_pil(fl)
    text(bild, (B / 2, 190), L('Ein Strand ist ein Vorrat aus Sand'), es.titel_schrift(70), es.WEISS, 'ma',
         phase(t, T(s, 0.2), 0.7))
    text(bild, (xs + 330, 320), L('Sandvorrat'), es.titel_schrift(50), es.WEISS, 'ma', a)
    text(bild, (B / 2, 880), L('immer in Bewegung'), es.titel_schrift(64), DUNKEL, 'ma', phase(t, T(s, 4.3), 0.7))
    return bild


def symbol_kraft(c: cairo.Context, art: str, x: float, y: float, a: float, t: float) -> None:
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(7)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if art == 'duenung':  # drei Wellen
        for k in range(3):
            for i in range(-80, 81, 8):
                yy = y - 30 + k * 34 + 9 * math.sin(i / 17 + t * 2 + k)
                (c.move_to if i == -80 else c.line_to)(x + i, yy)
            c.stroke()
    elif art == 'gezeiten':  # Pegel mit Pfeilen
        c.move_to(x - 70, y + 30)
        c.line_to(x + 70, y + 30)
        c.stroke()
        c.set_source_rgba(*WASSER, a)
        c.rectangle(x - 70, y - 20 + 30 * math.sin(t * 1.4), 140, 50 - 30 * math.sin(t * 1.4))
        c.fill()
        c.set_source_rgba(*WEISS, a)
        for dx, d in ((-110, -1), (110, 1)):
            c.move_to(x + dx, y + 25 * d)
            c.line_to(x + dx, y - 25 * d)
            c.stroke()
            c.move_to(x + dx - 14, y - 25 * d + 14 * d)
            c.line_to(x + dx, y - 25 * d)
            c.line_to(x + dx + 14, y - 25 * d + 14 * d)
            c.stroke()
    elif art == 'zyklon':  # Spirale
        for i in range(0, 300):
            w = i / 300
            ang = w * 4.6 * math.pi + t * 1.5
            r = 12 + w * 78
            (c.move_to if i == 0 else c.line_to)(x + r * math.cos(ang), y + r * math.sin(ang) * 0.85)
        c.stroke()
    elif art == 'stroemung':  # drei Pfeile
        for k in range(3):
            yy = y - 36 + k * 36
            c.move_to(x - 80, yy)
            c.line_to(x + 70, yy)
            c.stroke()
            c.move_to(x + 52, yy - 14)
            c.line_to(x + 74, yy)
            c.line_to(x + 52, yy + 14)
            c.stroke()


WORT_KRAEFTE = (0.55, 1.3, 2.1, 2.85)  # Dünung, Gezeiten, Zyklone, Strömungen


def szene_kraefte(t: float, s: Szene) -> Image.Image:
    """Szene 4: Dünung, Gezeiten, Zyklone, Strömungen, dann Waage im Gleichgewicht."""
    fl, c = leinwand()
    namen = ('Dünung', 'Gezeiten', 'Zyklone', 'Strömungen')
    arten = ('duenung', 'gezeiten', 'zyklon', 'stroemung')
    for i, art in enumerate(arten):
        p = phase(t, T(s, WORT_KRAEFTE[i]), 0.45)
        symbol_kraft(c, art, 330 + i * 420, 400, p, t)
    # Waage
    p2 = phase(t, s.satz_start(1), 0.8)
    if p2 > 0:
        kipp = math.sin(t * 2.2) * 0.22 * max(0.0, 1 - phase(t, T(s, 7.0), 1.2))  # ruhig bei „Gleichgewicht“
        cx, cy = B / 2, 740
        c.set_source_rgba(*HELL, p2)
        c.set_line_width(8)
        c.move_to(cx, cy)
        c.line_to(cx, cy + 150)
        c.stroke()
        c.move_to(cx - 90, cy + 150)
        c.line_to(cx + 90, cy + 150)
        c.stroke()
        dx, dy = math.cos(kipp) * 330, math.sin(kipp) * 330
        c.move_to(cx - dx, cy - dy)
        c.line_to(cx + dx, cy + dy)
        c.stroke()
        for sg, name in ((-1, 'Sand weg'), (1, 'Sand zurück')):
            px, py = cx + sg * dx, cy + sg * dy
            c.set_source_rgba(*HELL, p2)
            c.set_line_width(5)
            c.move_to(px, py)
            c.line_to(px - 70, py + 80)
            c.move_to(px, py)
            c.line_to(px + 70, py + 80)
            c.stroke()
            c.set_source_rgba(*SAND, p2)
            c.move_to(px - 90, py + 80)
            c.line_to(px + 90, py + 80)
            c.line_to(px + 60, py + 115)
            c.line_to(px - 60, py + 115)
            c.close_path()
            c.fill()
    bild = zu_pil(fl)
    for i, n in enumerate(namen):
        text(bild, (330 + i * 420, 500), L(n), es.mono(32, True), es.HELLBLAU, 'ma',
             phase(t, T(s, WORT_KRAEFTE[i]), 0.45))
    if p2 > 0:
        text(bild, (B / 2 - 330, 930), L('Sand weg'), es.mono(30, True), es.HELLBLAU, 'ma', p2)
        text(bild, (B / 2 + 330, 930), L('Sand zurück'), es.mono(30, True), es.HELLBLAU, 'ma', p2)
        text(bild, (B / 2, 190), L('Im Gleichgewicht bleibt der Strand'), es.titel_schrift(62), es.WEISS, 'ma', p2)
    return bild


def szene_meer(t: float, s: Szene) -> Image.Image:
    """Szene 5: Der Meeresspiegel steigt, 4 bis 6 mm im Jahr; Port-Louis 4,7 mm."""
    steig = phase(t, T(s, 0.9), 4.2) * 62  # ab „steigt“  # stark übertrieben dargestellt
    fl, c = leinwand()
    strand(c, t, SHORE_X0 - 100 + steig * 5, WASSER_Y - steig)
    p = phase(t, T(s, 0.9), 0.8)
    if p > 0:  # alte Wasserlinie und Pfeil nach oben
        gestrichelt(c, 120, WASSER_Y, 780, WASSER_Y, p * 0.9)
        c.set_source_rgba(*ROT, p)
        c.set_line_width(7)
        c.move_to(450, WASSER_Y - 4)
        c.line_to(450, WASSER_Y - steig - 4)
        c.stroke()
        c.move_to(432, WASSER_Y - steig + 20)
        c.line_to(450, WASSER_Y - steig - 6)
        c.line_to(468, WASSER_Y - steig + 20)
        c.stroke()
    bild = zu_pil(fl)
    text(bild, (B / 2, 190), L('Das Meer steigt'), es.titel_schrift(72), es.WEISS, 'ma', phase(t, T(s, 0.2), 0.7))
    text(bild, (560, 300), L('4 bis 6 mm pro Jahr'), es.titel_schrift(62), (255, 120, 128), 'ma', phase(t, T(s, 3.7), 0.7))
    text(bild, (560, 385), L('seit etwa 30 Jahren'), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, T(s, 2.1), 0.7))
    text(bild, (1400, 290), L('Port-Louis 1987–2020'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, T(s, 6.45), 0.7))
    text(bild, (1400, 335), f'{zahl_de(4.7, 1)} mm/{L("Jahr")}', es.titel_schrift(80), es.WEISS, 'ma',
         phase(t, T(s, 11.65), 0.7))
    text(bild, (B / 2, 905), L('Darstellung stark übertrieben'), es.mono(26, True), DUNKEL,
         'ma', phase(t, T(s, 1.5), 0.7))
    return bild



# ----------------------------------------------------------------- Szenen 6–30

GRUEN = (0.27, 0.72, 0.42)
KORALLE = (0.96, 0.52, 0.42)
KORALLE_BLEICH = (0.90, 0.90, 0.86)
ROT_PIL = (255, 120, 128)


def profil_y(xs: float, x: float, wasser_y: float = WASSER_Y) -> float:
    p = strand_profil(xs, wasser_y)
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        if x0 <= x <= x1 and x1 > x0:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return p[-1][1] if x > p[-1][0] else p[0][1]


def mangrove(c: cairo.Context, x: float, y: float, g: float, a: float, t: float = 0.0) -> None:
    """Mangrove auf Grund bei (x, y): Stelzwurzeln, Stamm, Krone; g = Größe 0..1."""
    if a <= 0 or g <= 0:
        return
    c.save()
    c.set_source_rgba(*GRUEN, a)
    c.set_line_width(7)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-46, -22, 24, 48):
        c.move_to(x + dx * g, y)
        c.curve_to(x + dx * 0.6 * g, y - 40 * g, x + dx * 0.2 * g, y - 55 * g, x, y - 75 * g)
        c.stroke()
    c.move_to(x, y - 75 * g)
    c.line_to(x, y - 125 * g)
    c.stroke()
    for dx, dy, r in ((0, -160, 40), (-34, -140, 30), (34, -140, 30), (0, -128, 28)):
        c.arc(x + dx * g + 3 * math.sin(t * 1.2 + dx), y + dy * g, r * g, 0, 2 * math.pi)
        c.fill()
    c.restore()


def seegras(c: cairo.Context, x0: float, x1: float, y: float, a: float, t: float, hoehe: float = 70) -> None:
    c.save()
    c.set_source_rgba(*GRUEN, a)
    c.set_line_width(5)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, x in enumerate(range(int(x0), int(x1), 16)):
        h = hoehe * (0.7 + 0.3 * math.sin(i * 1.7))
        sw = 12 * math.sin(t * 1.6 + i)
        c.move_to(x, y)
        c.curve_to(x + sw * 0.4, y - h * 0.5, x + sw, y - h * 0.8, x + sw * 1.4, y - h)
        c.stroke()
    c.restore()


def riff(c: cairo.Context, x0: float, x1: float, y: float, a: float, farbe=KORALLE) -> None:
    """Korallenriff auf dem Meeresboden (Oberkante y), unregelmäßige Kuppen."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*farbe, a)
    c.move_to(x0, y + 60)
    n = 9
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        c.line_to(x, y - 26 * abs(math.sin(i * 1.9)) - 10)
    c.line_to(x1, y + 60)
    c.close_path()
    c.fill()
    c.restore()


def haus(c: cairo.Context, x: float, y: float, a: float, g: float = 1.0) -> None:
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*WEISS, a)
    c.rectangle(x - 70 * g, y - 90 * g, 140 * g, 90 * g)
    c.fill()
    c.set_source_rgba(*ROT, a)
    c.move_to(x - 90 * g, y - 90 * g)
    c.line_to(x, y - 150 * g)
    c.line_to(x + 90 * g, y - 90 * g)
    c.close_path()
    c.fill()
    c.set_source_rgba(*NAVY_C, a)
    c.rectangle(x - 18 * g, y - 55 * g, 36 * g, 55 * g)
    c.fill()
    c.restore()


NAVY_C = (13 / 255, 32 / 255, 62 / 255)


def auto(c: cairo.Context, x: float, y: float, a: float) -> None:
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*ROT, a)
    runde_box(c, x - 60, y - 40, 120, 38, 12)
    c.fill()
    runde_box(c, x - 36, y - 70, 70, 36, 12)
    c.fill()
    c.set_source_rgba(*NAVY_C, a)
    for dx in (-30, 30):
        c.arc(x + dx, y, 15, 0, 2 * math.pi)
        c.fill()
    c.restore()


def pfeil(c: cairo.Context, x0: float, y0: float, x1: float, y1: float, a: float, farbe=WEISS, w: float = 6) -> None:
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*farbe, a)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x0, y0)
    c.line_to(x1, y1)
    c.stroke()
    ang = math.atan2(y1 - y0, x1 - x0)
    for d in (2.6, -2.6):
        c.move_to(x1, y1)
        c.line_to(x1 + 26 * math.cos(ang + d), y1 + 26 * math.sin(ang + d))
        c.stroke()
    c.restore()


def passend(bild: Image.Image, xy, inhalt: str, max_breite: float, groesse: int, farbe=es.WEISS, anker: str = 'ma',
            deckkraft: float = 1.0) -> None:
    """Titelschrift; wird verkleinert, bis der Text in max_breite passt (verhindert Überlaufen, vor allem EN/FR)."""
    d = ImageDraw.Draw(bild)
    while groesse > 24 and d.textlength(inhalt, font=es.titel_schrift(groesse)) > max_breite:
        groesse -= 2
    text(bild, xy, inhalt, es.titel_schrift(groesse), farbe, anker, deckkraft)


def titel_oben(bild: Image.Image, inhalt: str, t: float, start: float = 0.2, y: float = 150, groesse: int = 66) -> None:
    text(bild, (B / 2, y), inhalt, es.titel_schrift(groesse), es.WEISS, 'ma', phase(t, start, 0.7))


# --- Szene 6: Zyklone, Belal, Abbruchkante

def szene_zyklon(t: float, s: Szene) -> Image.Image:
    sturm = phase(t, T(s, 1.2), 1.5)
    kante = phase(t, T(s, 5.6), 1.6)
    amp = (lambda x: 5 + 52 * sturm * (0.5 + 0.5 * math.sin(x / 260 + t * 1.3)))
    fl, c = leinwand()
    strand(c, t, 900 + 40 * kante, a=1, kante=kante, amp=amp)
    p = phase(t, T(s, 0.12), 0.6)
    if p > 0:
        symbol_kraft(c, 'zyklon', 1560, 330, p, t)
    if kante > 0:
        xs = 900 + 40 * kante
        pfeil(c, xs + 330, WASSER_Y - 250, xs + 125, WASSER_Y - 118, phase(t, T(s, 7.2), 0.5), ROT)
    bild = zu_pil(fl)
    text(bild, (1560, 440), L('Zyklone'), es.mono(30, True), es.HELLBLAU, 'ma', p)
    text(bild, (B / 2, 190), L('BELAL · JANUAR 2024'), es.titel_schrift(64), es.WEISS, 'ma', phase(t, T(s, 3.5), 0.6))
    text(bild, (1100, WASSER_Y - 300), L('Abbruchkante'), es.titel_schrift(52), ROT_PIL, 'ma', phase(t, T(s, 7.2), 0.6))
    return bild


# --- Szene 7: Riff als Wellenbrecher

def szene_riff(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    rx0, rx1 = 330, 640
    vor_welle = phase(t, T(s, 2.4), 1.0)
    brems = phase(t, T(s, 4.6), 1.2)
    amp = (lambda x: 5 + (46 * vor_welle if x < rx0 else 46 * vor_welle * (1 - 0.82 * brems)) * 1.0)
    strand(c, t, SHORE_X0, a=1, amp=amp)
    riff(c, rx0, rx1, 770, phase(t, T(s, 0.98), 0.8))
    pfeil(c, 110, WASSER_Y - 120, 300, WASSER_Y - 120, vor_welle, HELL)
    pfeil(c, 700, WASSER_Y - 80, 800, WASSER_Y - 80, brems, HELL, 4)
    bild = zu_pil(fl)
    titel_oben(bild, L('Korallenriffe: natürliche Wellenbrecher'), t, T(s, 0.5))
    text(bild, ((rx0 + rx1) / 2, 880), L('Korallenriff'), es.titel_schrift(48), DUNKEL, 'ma', phase(t, T(s, 1.2), 0.7))
    text(bild, (200, WASSER_Y - 190), L('hohe Wellen'), es.mono(28, True), es.HELLBLAU, 'ma', vor_welle)
    text(bild, (760, WASSER_Y - 150), L('schwächere Wellen'), es.mono(28, True), es.HELLBLAU, 'ma', brems)
    return bild


# --- Szene 8: Korallenbleiche

def szene_bleiche(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    rx0, rx1 = 330, 640
    bleich = phase(t, T(s, 1.7), 1.4)
    mehr = phase(t, T(s, 3.5), 1.0)
    amp = (lambda x: 5 + (46 if x < rx0 else 46 * (0.18 + 0.82 * mehr)))
    strand(c, t, SHORE_X0, a=1, amp=amp)
    farbe = tuple(KORALLE[i] + (KORALLE_BLEICH[i] - KORALLE[i]) * bleich for i in range(3))
    riff(c, rx0, rx1, 770, 1, farbe)
    pfeil(c, 700, WASSER_Y - 80, 830, WASSER_Y - 80, 1, HELL, 4 + 4 * mehr)
    bild = zu_pil(fl)
    titel_oben(bild, L('Korallenbleiche'), t, T(s, 1.2))
    text(bild, ((rx0 + rx1) / 2, 880), L('gebleichtes Riff'), es.titel_schrift(48), DUNKEL, 'ma', bleich)
    text(bild, (780, WASSER_Y - 160), L('mehr Energie an der Küste'), es.mono(28, True), ROT_PIL, 'ma', mehr)
    text(bild, (B / 2, 250), L('FLIC-EN-FLAC: RIFFE DEGRADIERT'), es.mono(34, True), es.HELLBLAU, 'ma', phase(t, T(s, 6.1), 0.7))
    return bild


# --- Szene 9: Dünen und Küstenpflanzen

def szene_duenen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    xs = SHORE_X0 - 250
    gras = phase(t, T(s, 1.24), 1.0)
    strand(c, t, xs, a=1, bewuchs=gras)
    wur = phase(t, T(s, 2.2), 1.2)
    if wur > 0:  # Wurzeln im Sand
        c.set_source_rgba(*GRUEN, 0.85 * wur)
        c.set_line_width(4)
        for gx in range(int(xs + 600), B, 46):
            for dx in (-18, 0, 18):
                c.move_to(gx, 480)
                c.curve_to(gx + dx * 0.5, 520, gx + dx, 560, gx + dx * 1.3, 480 + 110 * wur)
                c.stroke()
    bild = zu_pil(fl)
    titel_oben(bild, L('Dünen und Küstenpflanzen halten den Sand fest'), t, T(s, 0.3), 190, 60)
    text(bild, (xs + 960, 340), L('Dünen'), es.titel_schrift(52), es.WEISS, 'ma', phase(t, T(s, 0.12), 0.6))
    text(bild, (xs + 960, 700), L('Wurzeln halten den Sand'), es.mono(28, True), DUNKEL, 'ma', wur)
    return bild


# --- Szene 10: Mangroven

def szene_mangroven(t: float, s: Szene) -> Image.Image:
    weg = phase(t, T(s, 6.58), 2.4)  # „Zerstörung von Mangroven“
    ruck = phase(t, T(s, 9.1), 2.0) * 120  # Ursache der Erosion: Strand weicht
    xs = SHORE_X0 - 150 + ruck
    fl, c = leinwand()
    gras = (1 - phase(t, T(s, 7.5), 1.5)) if t > T(s, 7.4) else 1.0
    strand(c, t, xs, a=1, bewuchs=gras)
    for i, dx in enumerate((-170, -60, 50, 160)):
        x = SHORE_X0 - 150 + dx
        yb = profil_y(xs, x)
        g = max(0.0, 1 - max(0.0, weg * 4 - i * 0.7)) if weg > 0 else 1.0
        mangrove(c, x, yb, g * phase(t, T(s, 0.86 + i * 0.12), 0.6), 1, t)
    bild = zu_pil(fl)
    text(bild, (B / 2, 190), L('Mangroven'), es.titel_schrift(70), es.WEISS, 'ma', phase(t, T(s, 0.86), 0.6))
    text(bild, (B / 2, 290), L('natürlicher Küstenschutz'), es.mono(32, True), es.HELLBLAU, 'ma', phase(t, T(s, 2.5), 0.7))
    text(bild, (B / 2, 800), L('Zerstörung von Mangroven und Dünen = Ursache der Erosion'), es.mono(30, True),
         DUNKEL, 'ma', phase(t, T(s, 9.1), 0.7))
    return bild


# --- Szene 11: Seegras

def szene_seegras(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    xs = SHORE_X0 - 100
    sg = phase(t, T(s, 1.06), 1.0)
    schwach = phase(t, T(s, 6.5), 1.2)
    amp = (lambda x: 5 + 26 * (1 - 0.8 * schwach) * (1 if x < 520 else (1 - 0.0)))
    strand(c, t, xs, a=1, amp=amp)
    seegras(c, 330, xs - 100, 800, sg, t, 120)
    pfeil(c, 130, WASSER_Y - 70, 300, WASSER_Y - 70, 1, HELL, 3 + 4 * (1 - schwach))
    bild = zu_pil(fl)
    titel_oben(bild, L('Seegraswiesen'), t, T(s, 1.0), 190, 72)
    text(bild, (640, 880), L('Seegras'), es.titel_schrift(48), DUNKEL, 'ma', sg)
    text(bild, (520, 330), L('schützen sandige Strände'), es.mono(32, True), es.HELLBLAU, 'ma', phase(t, T(s, 4.8), 0.7))
    text(bild, (520, 385), L('begrenzen die Erosion'), es.mono(32, True), es.WEISS, 'ma', phase(t, T(s, 6.9), 0.7))
    return bild


# --- Szene 12: Seegras-Versuch Roches-Noires

def szene_versuch(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    # Zeitleiste
    x0, x1, y = 260, 1660, 330
    p = phase(t, T(s, 2.1), 0.7)
    c.set_source_rgba(*HELL, 0.6 * p)
    c.set_line_width(6)
    c.move_to(x0, y)
    c.line_to(x0 + (x1 - x0) * phase(t, T(s, 14.3), 1.5) + 0.01, y)
    c.stroke()
    c.set_source_rgba(*WASSER, p)
    c.arc(x0, y, 15, 0, 2 * math.pi)
    c.fill()
    q = phase(t, T(s, 14.4), 1.2)
    c.set_source_rgba(*WASSER, q)
    c.arc(x1, y, 15, 0, 2 * math.pi)
    c.fill()
    # drei Parzellen
    for i in range(3):
        a = phase(t, T(s, (6.3, 6.55, 6.8)[i]), 0.5)
        if a <= 0:
            continue
        c.set_source_rgba(*SAND, 0.9 * a)
        runde_box(c, 440 + i * 400, 450, 340, 130, 16)
        c.fill()
        seegras(c, 470 + i * 400, 750 + i * 400 - 120, 574, a, t, 38)
    # Beteiligte
    for i, (zeit, kopf) in enumerate(((8.3, 'Leitung'), (11.0, 'Finanzierung'), (11.7, 'Partner'))):
        a = phase(t, T(s, zeit), 0.5)
        if a <= 0:
            continue
        c.set_source_rgba(1, 1, 1, 0.1 * a)
        runde_box(c, 300 + i * 470, 650, 430, 150, 18)
        c.fill()
        c.set_source_rgba(*WASSER, a)
        runde_box(c, 300 + i * 470, 650, 430, 10, 5)
        c.fill()
    bild = zu_pil(fl)
    text(bild, (B / 2, 175), L('ROCHES-NOIRES · SEEGRAS-VERSUCH'), es.titel_schrift(60), es.WEISS, 'ma', phase(t, T(s, 0.5), 0.7))
    text(bild, (x0, y + 30), L('Juli 2025'), es.mono(30, True), es.HELLBLAU, 'ma', p)
    text(bild, (x1, y + 30), L('nach etwa 10 Monaten'), es.mono(30, True), es.HELLBLAU, 'ma', q)
    for i in range(3):
        text(bild, (610 + i * 400, 470), L(f'Technik {i + 1}'), es.titel_schrift(40), DUNKEL, 'ma',
             phase(t, T(s, (6.3, 6.55, 6.8)[i]), 0.5))
    for i, (zeit, kopf, wert) in enumerate(((8.3, 'LEITUNG', 'Reef Conservation'), (11.0, 'FINANZIERUNG', 'Europäische Union'),
                                            (11.7, 'PARTNER', 'Hotelgruppen'))):
        a = phase(t, T(s, zeit), 0.5)
        text(bild, (515 + i * 470, 690), L(kopf), es.mono(24, True), es.HELLBLAU, 'ma', a)
        text(bild, (515 + i * 470, 735), L(wert), es.titel_schrift(40), es.WEISS, 'ma', a)
    r = phase(t, T(s, 16.4), 0.7)
    text(bild, (B / 2, 890), L('Erste Ergebnisse: ermutigend'), es.titel_schrift(64), (140, 235, 190), 'ma', r)
    return bild


# --- Szene 13: Mensch greift ein

def szene_eingriff(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    xs = SHORE_X0 - 280
    gras = 1.0 - phase(t, T(s, 4.5), 1.0)
    strand(c, t, xs, a=1, bewuchs=gras)
    haus(c, xs + 780, 478, phase(t, T(s, 2.3), 0.7), 1.0)
    auto(c, xs + 170, profil_y(xs, xs + 170) - 12, phase(t, T(s, 5.9), 0.6))
    bild = zu_pil(fl)
    titel_oben(bild, L('Der Mensch greift ein'), t, T(s, 0.5), 190, 72)
    text(bild, (xs + 780, 262), L('Gebäude am Ufer'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, T(s, 2.5), 0.6))
    text(bild, (xs + 1020, 410), L('Pflanzen entfernt'), es.mono(30, True), ROT_PIL, 'ma', phase(t, T(s, 5.0), 0.6))
    text(bild, (xs + 170, profil_y(xs, xs + 170) - 120), L('Fahrzeuge'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, T(s, 5.9), 0.6))
    return bild


# --- Szene 14: Mauer verlagert das Problem (Draufsicht)

def szene_mauer(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    wand = phase(t, T(s, 0.12), 0.8)
    wirk = phase(t, T(s, 5.4), 2.8)  # Strand links wird breiter, rechts schmaler
    ky = 560  # Wasserlinie in der Draufsicht
    # Meer oben
    c.set_source_rgba(*WASSER, 0.28)
    c.rectangle(0, 250, B, ky - 250)
    c.fill()
    breite = lambda x: 120 + (60 * wirk if x < 960 else -70 * wirk) * (1 if abs(x - 960) < 700 else 0)
    # Strand
    c.move_to(0, ky)
    for x in range(0, B + 20, 20):
        c.line_to(x, ky + 8 * math.sin(x / 90 + t))
    for x in range(B, -20, -20):
        c.line_to(x, ky + breite(x) + (10 if x < 960 else 0))
    c.close_path()
    c.set_source_rgba(*SAND, 1)
    c.fill()
    # Land
    c.set_source_rgba(1, 1, 1, 0.08)
    c.rectangle(0, ky + 190, B, 985 - ky - 190)
    c.fill()
    # Mauer
    if wand > 0:
        c.set_source_rgba(0.75, 0.78, 0.84, wand)
        c.rectangle(940, ky - 90 * wand, 40, 90 * wand + 170)
        c.fill()
    # Sandtransport
    f = phase(t, T(s, 1.7), 0.7)
    if f > 0:
        for k in range(6):
            x = 150 + ((t * 120 + k * 260) % 700)
            blockiert = x > 900
            pfeil(c, x, ky + 55, min(x + 110, 925 if blockiert else x + 110), ky + 55, f * (0.9 if x < 900 else 0), NAVY_C, 5)
        for k in range(3):
            x = 1000 + ((t * 120 + k * 260) % 700)
            pfeil(c, x, ky + 35, x + 110, ky + 35, f * 0.35, NAVY_C, 4)
    bild = zu_pil(fl)
    titel_oben(bild, L('Mauern und Steinschüttungen'), t, T(s, 0.2), 170, 64)
    text(bild, (960, 840), L('Sandtransport entlang der Küste'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, T(s, 3.2), 0.7))
    text(bild, (460, 395), L('geschützt'), es.titel_schrift(52), (140, 235, 190), 'ma', phase(t, T(s, 5.2), 0.6))
    text(bild, (1460, 395), L('nächster Abschnitt: Erosion'), es.titel_schrift(46), ROT_PIL, 'ma', phase(t, T(s, 7.1), 0.6))
    return bild


# --- Szene 15: Tamarin, Kanal (Draufsicht)

def szene_kanal(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    ky = 560
    c.set_source_rgba(*WASSER, 0.28)
    c.rectangle(0, 250, B, ky - 250)
    c.fill()
    schrumpf = phase(t, T(s, 11.3), 0.9)
    c.set_source_rgba(*SAND, 1)
    c.move_to(0, ky)
    for x in range(0, B + 20, 20):
        c.line_to(x, ky + 6 * math.sin(x / 80 + t))
    c.line_to(B, ky + 150 - 100 * schrumpf)
    c.line_to(0, ky + 150)
    c.close_path()
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.08)
    c.rectangle(0, ky + 150, B, 985 - ky - 150)
    c.fill()
    # Fluss mündet
    c.set_source_rgba(*WASSER, 0.9)
    c.set_line_width(34)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(1180, 985)
    c.curve_to(1180, 800, 1050, 700, 1100, ky + 60)
    c.stroke()
    # neuer Kanal
    k = phase(t, T(s, 4.8), 0.9)
    if k > 0:
        c.set_source_rgba(*ROT, k)
        c.set_line_width(26)
        c.set_dash([30, 20])
        c.move_to(1100, ky + 60)
        c.line_to(760, ky + 18 + 100 * (1 - k) * 0)
        c.stroke()
        c.set_dash([])
    st = phase(t, T(s, 9.6), 1.5)
    pfeil(c, 1200, 800, 1120 - 260 * st, 680 - 80 * st, 0.9 * min(1.0, st * 3), HELL, 6)
    bild = zu_pil(fl)
    titel_oben(bild, L('TAMARIN · DEZEMBER 2025'), t, T(s, 1.0), 170, 64)
    text(bild, (700, 330), L('ohne Genehmigung gegraben'), es.titel_schrift(46), ROT_PIL, 'ma', phase(t, T(s, 3.4), 0.7))
    text(bild, (1500, 800), L('Fluss'), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, T(s, 5.4), 0.7))
    text(bild, (760, 470), L('neuer Kanal'), es.mono(28, True), ROT_PIL, 'ma', phase(t, T(s, 5.0), 0.7))
    text(bild, (1530, 410), L('Aussage des Umweltministers'), es.mono(26, True), es.HELLBLAU, 'ma', phase(t, T(s, 7.2), 0.7))
    text(bild, (B / 2, 905), L('Strömung verlagert sich, der Strand bricht ein'), es.mono(30, True), es.WEISS, 'ma',
         phase(t, T(s, 9.6), 0.7))
    return bild


# --- Karten mit Beteiligten und Texten

def karte_box(c: cairo.Context, x: float, y: float, b: float, h: float, a: float, akzent=WASSER) -> None:
    if a <= 0:
        return
    c.set_source_rgba(1, 1, 1, 0.1 * a)
    runde_box(c, x, y, b, h, 20)
    c.fill()
    c.set_source_rgba(*akzent, a)
    runde_box(c, x, y, b, 12, 6)
    c.fill()


def szene_studie(t: float, s: Szene) -> Image.Image:
    """Szene 16: MauRisCot, BRGM, Mauritius, AFD."""
    fl, c = leinwand()
    karte_box(c, 720, 430, 480, 280, phase(t, T(s, 3.7), 0.6))
    for (zeit, x, y, w) in ((8.1, 100, 400, 540), (9.4, 100, 600, 540), (12.3, 720, 790, 480)):
        karte_box(c, x, y, w, 130, phase(t, T(s, zeit), 0.5), WASSER)
    pfeil(c, 650, 470, 710, 520, phase(t, T(s, 8.4), 0.5), HELL)
    pfeil(c, 650, 665, 710, 625, phase(t, T(s, 9.7), 0.5), HELL)
    pfeil(c, 960, 780, 960, 725, phase(t, T(s, 12.6), 0.5), HELL)
    bild = zu_pil(fl)
    text(bild, (B / 2, 170), L('Wie groß ist das Risiko?'), es.titel_schrift(70), es.WEISS, 'ma', phase(t, T(s, 0.12), 0.7))
    p = phase(t, T(s, 3.7), 0.6)
    text(bild, (960, 510), 'MauRisCot', es.titel_schrift(76), es.WEISS, 'ma', p)
    text(bild, (960, 600), L('Studie zu Küstenrisiken'), es.mono(28, True), es.HELLBLAU, 'ma', p)
    text(bild, (370, 425), 'BRGM', es.titel_schrift(48), es.WEISS, 'ma', phase(t, T(s, 8.1), 0.5))
    text(bild, (370, 490), L('französisches Geologisches Institut'), es.mono(21, True), es.HELLBLAU, 'ma', phase(t, T(s, 8.2), 0.5))
    text(bild, (370, 640), L('Mauritius'), es.titel_schrift(48), es.WEISS, 'ma', phase(t, T(s, 9.4), 0.5))
    a = phase(t, T(s, 12.3), 0.5)
    text(bild, (960, 815), 'AFD', es.titel_schrift(48), es.WEISS, 'ma', a)
    text(bild, (960, 880), L('zahlte 1 Million Euro'), es.mono(26, True), es.HELLBLAU, 'ma', phase(t, T(s, 13.3), 0.5))
    return bild


def szene_zeitachse(t: float, s: Szene) -> Image.Image:
    """Szene 17: heute, 2050, 2100; Bericht November 2025."""
    fl, c = leinwand()
    y = 520
    c.set_source_rgba(*HELL, 0.6)
    c.set_line_width(6)
    c.move_to(260, y)
    c.line_to(260 + 1400 * phase(t, T(s, 1.9), 2.8) + 0.01, y)
    c.stroke()
    for zeit, x, name in ((2.0, 260, 'Heute'), (2.6, 960, '2050'), (4.4, 1660, '2100')):
        a = phase(t, T(s, zeit), 0.5)
        c.set_source_rgba(*(ROT if name == '2100' else WASSER), a)
        c.arc(x, y, 22, 0, 2 * math.pi)
        c.fill()
    karte_box(c, 660, 700, 600, 170, phase(t, T(s, 6.6), 0.6))
    bild = zu_pil(fl)
    text(bild, (B / 2, 170), L('Risiken für heute, 2050 und 2100'), es.titel_schrift(66), es.WEISS, 'ma', phase(t, T(s, 0.2), 0.7))
    for zeit, x, name in ((2.0, 260, 'Heute'), (2.6, 960, '2050'), (4.4, 1660, '2100')):
        text(bild, (x, y - 100), L(name), es.titel_schrift(62), es.WEISS, 'ma', phase(t, T(s, zeit), 0.5))
    a = phase(t, T(s, 6.6), 0.6)
    text(bild, (960, 735), L('Bericht'), es.mono(26, True), es.HELLBLAU, 'ma', a)
    text(bild, (960, 785), L('November 2025'), es.titel_schrift(56), es.WEISS, 'ma', phase(t, T(s, 7.7), 0.6))
    return bild


def szene_einheiten(t: float, s: Szene) -> Image.Image:
    """Szene 18: bebaute Einheiten 2050 und 2100."""
    fl, c = leinwand()
    basis, maxh = 840, 430
    x0 = (620, 1180)
    br = 300
    h1 = maxh * 4000 / 19000 * phase(t, T(s, 2.4), 1.2)
    h2 = maxh * phase(t, T(s, 5.5), 1.6)
    c.set_source_rgba(1, 1, 1, 0.5)
    c.set_line_width(3)
    c.move_to(420, basis)
    c.line_to(1500, basis)
    c.stroke()
    teil = phase(t, T(s, 8.9), 0.8)
    c.set_source_rgba(*(WASSER if teil else ROT), 0.95)
    runde_box(c, x0[0], basis - h1, br, h1 + 0.01, 8)
    c.fill()
    if teil > 0:  # obere Hälfte: überwiegend Hotels
        c.set_source_rgba(*ROT, 0.95 * teil)
        c.rectangle(x0[0], basis - h1, br, h1 / 2)
        c.fill()
    c.set_source_rgba(*ROT, 0.95)
    runde_box(c, x0[1], basis - h2, br, h2 + 0.01, 8)
    c.fill()
    bild = zu_pil(fl)
    titel_oben(bild, L('Betroffene bebaute Einheiten'), t, T(s, 0.2), 160, 64)
    text(bild, (x0[0] + br / 2, basis + 22), '2050', es.mono(32, True), es.HELLBLAU, 'ma', phase(t, T(s, 0.8), 0.5))
    text(bild, (x0[1] + br / 2, basis + 22), '2100', es.mono(32, True), es.HELLBLAU, 'ma', phase(t, T(s, 4.4), 0.5))
    text(bild, (x0[0] + br / 2, basis - h1 - 70), L('über 4.000'), es.titel_schrift(54), es.WEISS, 'ma', phase(t, T(s, 2.6), 0.5))
    text(bild, (x0[1] + br / 2, basis - h2 - 70), L('rund 19.000'), es.titel_schrift(54), es.WEISS, 'ma', phase(t, T(s, 6.3), 0.5))
    if teil > 0:
        text(bild, (x0[0] + br + 20, basis - 34), L('Wohnungen'), es.mono(20, True), (140, 235, 190), 'la', teil)
        text(bild, (x0[0] + br + 20, basis - h1 + 4), L('meist Hotels'), es.mono(20, True), ROT_PIL, 'la',
             phase(t, T(s, 10.5), 0.6))
    text(bild, (B / 2, 930), L('Eine Einheit ist nicht dasselbe wie ein Gebäude'), es.mono(30, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 12.8), 0.7))
    return bild


def szene_rueckzug(t: float, s: Szene) -> Image.Image:
    """Szene 19: Flic-en-Flac, Rückzug bis 2100 um 75 bis 120 m."""
    m = 5.0  # Pixel je Meter (vereinfacht)
    xs0 = 500
    r = phase(t, T(s, 4.7), 1.0) * 75 * m + phase(t, T(s, 5.7), 1.0) * 45 * m
    fl, c = leinwand()
    strand(c, t, xs0 + r, a=1)
    for zeit, meter, farbe in ((4.7, 75, ROT), (5.7, 120, ROT)):
        a = phase(t, T(s, zeit), 0.5)
        gestrichelt(c, xs0 + meter * m, WASSER_Y - 10, xs0 + meter * m, WASSER_Y - 240, a * 0.9)
    if phase(t, T(s, 5.7), 0.5) > 0:
        c.set_source_rgba(*ROT, 0.22 * phase(t, T(s, 5.7), 0.8))
        c.rectangle(xs0 + 75 * m, WASSER_Y - 240, 45 * m, 230)
        c.fill()
    gestrichelt(c, xs0, WASSER_Y - 10, xs0, WASSER_Y - 240, phase(t, T(s, 1.0), 0.5) * 0.9)
    doppelpfeil(c, xs0 + 3, xs0 + 75 * m - 3, WASSER_Y - 200, phase(t, T(s, 4.7), 0.6))
    bild = zu_pil(fl)
    titel_oben(bild, L('FLIC-EN-FLAC · BIS 2100'), t, T(s, 1.0), 175, 66)
    text(bild, (xs0, WASSER_Y - 275), L('heute'), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, T(s, 1.0), 0.5))
    text(bild, (xs0 + 75 * m, WASSER_Y - 275), '75 m', es.titel_schrift(54), ROT_PIL, 'ma', phase(t, T(s, 4.8), 0.5))
    text(bild, (xs0 + 120 * m, WASSER_Y - 275), '120 m', es.titel_schrift(54), ROT_PIL, 'ma', phase(t, T(s, 5.8), 0.5))
    return bild


KNOTEN = ('Ministerium', 'Hotels und Eigentümer', 'Bürgerinitiativen', 'Anwohner', 'Wissenschaft')
KNOTEN_ZEIT = (2.7, 3.8, 5.5, 6.7, 7.6)


def szene_beteiligte(t: float, s: Szene) -> Image.Image:
    """Szene 20: Knotenbild mit den fünf Gruppen."""
    fl, c = leinwand()
    cx, cy = B / 2, 560
    pos = []
    for i in range(5):
        ang = -math.pi / 2 + i * 2 * math.pi / 5
        pos.append((cx + 640 * math.cos(ang), cy + 270 * math.sin(ang)))
    for (x, y), z in zip(pos, KNOTEN_ZEIT):
        a = phase(t, T(s, z), 0.5)
        if a > 0:
            c.set_source_rgba(*HELL, 0.5 * a)
            c.set_line_width(4)
            c.move_to(cx, cy)
            c.line_to(cx + (x - cx) * a, cy + (y - cy) * a)
            c.stroke()
    c.set_source_rgba(*WASSER, 0.95 * phase(t, T(s, 0.6), 0.6))
    c.arc(cx, cy, 82, 0, 2 * math.pi)
    c.fill()
    for (x, y), z in zip(pos, KNOTEN_ZEIT):
        a = phase(t, T(s, z), 0.5)
        if a > 0:
            c.set_source_rgba(1, 1, 1, 0.12 * a)
            runde_box(c, x - 205, y - 45, 410, 90, 22)
            c.fill()
    bild = zu_pil(fl)
    text(bild, (B / 2, 150), L('Wer ist beteiligt?'), es.titel_schrift(68), es.WEISS, 'ma', phase(t, T(s, 0.2), 0.7))
    text(bild, (cx, cy), L('Küste'), es.titel_schrift(46), DUNKEL, 'mm', phase(t, T(s, 0.8), 0.5))
    for (x, y), z, n in zip(pos, KNOTEN_ZEIT, KNOTEN):
        text(bild, (x, y), L(n), es.titel_schrift(36), es.WEISS, 'mm', phase(t, T(s, z), 0.5))
    text(bild, (B / 2, 960), L('Jede Seite hat eigene Interessen'), es.mono(32, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 8.8), 0.7))
    return bild


def akteur_karte(t: float, s: Szene, kopf: str, idx: int, eintraege: list[tuple[float, str, str]],
                 breite: int = 1280) -> Image.Image:
    """Karte für eine Gruppe. eintraege: (Zeit, Art, Text); Art: 'zitat' | 'punkt' | 'label' | 'zahl'."""
    fl, c = leinwand()
    karte_box(c, 230, 240, 1460, 640, phase(t, T(s, 0.1), 0.5))
    bild = zu_pil(fl)
    z = ImageDraw.Draw(bild)
    text(bild, (300, 300), L(kopf), es.titel_schrift(64), es.WEISS, 'la', phase(t, T(s, 0.2), 0.6))
    y = 420
    for zeit, art, inhalt in eintraege:
        groesse = {'zitat': 50, 'punkt': 42, 'label': 30, 'zahl': 90}[art]
        f = es.text_schrift(groesse) if art in ('zitat', 'punkt') else (es.mono(groesse, True) if art == 'label' else es.titel_schrift(groesse))
        zeilen = es.umbrechen(z, L(inhalt), f, breite)
        a = phase(t, T(s, zeit), 0.5)
        farbe = {'zitat': es.WEISS, 'punkt': es.WEISS, 'label': es.HELLBLAU, 'zahl': (140, 235, 190)}[art]
        for k, zl in enumerate(zeilen):
            auf, zu = {'de': ('„', '“'), 'en': ('“', '”'), 'fr': ('« ', ' »')}[lv.SPRACHE]
            pre = auf if art == 'zitat' and k == 0 else ''
            post = zu if art == 'zitat' and k == len(zeilen) - 1 else ''
            text(bild, (300 + (34 if art == 'punkt' else 0), y + k * (groesse + 12)), pre + zl + post, f, farbe, 'la', a)
        if art == 'punkt' and a > 0:
            ImageDraw.Draw(bild).ellipse([300, y + 14, 316, y + 30], fill=es.WEISS if a >= 1 else (180, 190, 200))
        y += len(zeilen) * (groesse + 12) + (30 if art != 'label' else 18)
    for i in range(5):  # Fortschrittspunkte
        ImageDraw.Draw(bild).ellipse([860 + i * 50, 930, 880 + i * 50, 950],
                                     fill=es.WEISS if i == idx else (60, 80, 110))
    return bild


def szene_ministerium(t: float, s: Szene) -> Image.Image:
    return akteur_karte(t, s, 'Umweltministerium', 0, [
        (3.5, 'zitat', 'Das Laisser-faire ist keine Option mehr.'),
        (3.9, 'label', 'Umweltminister Rajesh Bhagwan'),
        (7.0, 'punkt', 'zentrale Koordinierungsstelle'),
        (9.2, 'punkt', 'nationaler Verhaltenskodex für Strände'),
    ])


def szene_hotels(t: float, s: Szene) -> Image.Image:
    return akteur_karte(t, s, 'Hotels und Eigentümer', 1, [
        (2.2, 'punkt', 'Strand und Gebäude erhalten'),
        (4.3, 'punkt', 'oft: Schutzbauten'),
        (6.6, 'label', 'MAURISCOT EMPFIEHLT'),
        (9.0, 'punkt', 'Schutzbauten bei Neubauten prüfen'),
        (10.4, 'punkt', 'Anlagen, wo möglich, zurückverlegen'),
    ])


def szene_initiativen(t: float, s: Szene) -> Image.Image:
    bild = akteur_karte(t, s, 'Bürgerinitiativen', 2, [
        (1.6, 'punkt', 'AKNL: strategischer Rückzug'),
        (9.9, 'punkt', 'Bel Ombre: 67.000 m² Staatsland als öffentlicher Strand'),
    ], breite=860)
    a = phase(t, T(s, 5.2), 0.6)
    if a > 0:  # Ring 15 %
        ring = Image.new('RGBA', bild.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ring)
        box = [1500 - 105, 520 - 105, 1500 + 105, 520 + 105]
        d.arc(box, 0, 360, fill=(255, 255, 255, round(30 * a)), width=26)
        d.arc(box, -90, -90 + 360 * 0.15 * phase(t, T(s, 5.6), 1.2), fill=(53, 201, 165, round(255 * a)), width=26)
        bild.paste(ring, (0, 0), ring)
        text(bild, (1500, 520), '15 %', es.titel_schrift(52), es.WEISS, 'mm', a)
        zl = es.umbrechen(ImageDraw.Draw(bild), L('der Küste: offiziell öffentliche Strände'), es.mono(24, True), 380)
        for k, z_ in enumerate(zl):
            text(bild, (1500, 660 + k * 34), z_, es.mono(24, True), es.HELLBLAU, 'ma', a)
    return bild


def szene_anwohner(t: float, s: Szene) -> Image.Image:
    bild = akteur_karte(t, s, 'Anwohner', 3, [
        (1.3, 'punkt', 'wollen schnell handeln'),
        (3.2, 'label', 'TAMARIN · APRIL'),
        (4.0, 'punkt', 'Polizei stoppt Schutzarbeiten eines Aktivisten'),
        (7.6, 'punkt', 'Grund: nicht genehmigt'),
    ])
    return bild


# --- Szene 25: Maßnahmen

def szene_massnahmen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    namen = ('Steinschüttungen', 'Sandsäcke', 'Gabionen', 'Mauern', 'Sandaufspülung', 'bepflanzte Dünen')
    zeiten = (2.9, 3.8, 4.7, 5.5, 6.2, 7.4)
    for i, (n, z) in enumerate(zip(namen, zeiten)):
        a = phase(t, T(s, z), 0.5)
        if a <= 0:
            continue
        x = 400 + (i % 3) * 560
        y = 440 + (i // 3) * 330
        c.set_source_rgba(1, 1, 1, 0.1 * a)
        runde_box(c, x - 240, y - 110, 480, 260, 20)
        c.fill()
        c.save()
        c.set_source_rgba(*SAND, a)
        if i == 0:  # Steine
            for dx, dy, r in ((-60, 10, 38), (0, 14, 44), (62, 8, 36), (-28, -36, 36), (34, -34, 40)):
                c.arc(x + dx, y + dy, r, 0, 2 * math.pi)
                c.fill()
        elif i == 1:  # Säcke
            for dx, dy in ((-60, 30), (30, 30), (-15, -20)):
                runde_box(c, x + dx - 50, y + dy - 25, 100, 52, 22)
                c.fill()
        elif i == 2:  # Gabione
            c.set_source_rgba(*HELL, a)
            c.set_line_width(5)
            c.rectangle(x - 90, y - 55, 180, 110)
            c.stroke()
            c.set_source_rgba(*SAND, a)
            for dx in (-60, -20, 20, 60):
                for dy in (-25, 25):
                    c.arc(x + dx, y + dy, 17, 0, 2 * math.pi)
                    c.fill()
        elif i == 3:  # Mauer
            c.set_source_rgba(0.75, 0.78, 0.84, a)
            for r_ in range(3):
                for k in range(4):
                    c.rectangle(x - 100 + k * 50 + (25 if r_ % 2 else 0) - 25, y - 55 + r_ * 38, 46, 34)
                    c.fill()
        elif i == 4:  # Aufspülung
            c.set_source_rgba(*SAND, a)
            c.move_to(x - 110, y + 55)
            c.line_to(x + 110, y + 55)
            c.line_to(x + 40, y - 10)
            c.line_to(x - 40, y - 10)
            c.close_path()
            c.fill()
            pfeil(c, x - 20, y - 100, x - 20, y - 30, a, WASSER, 7)
        else:  # Pflanzen
            c.set_source_rgba(*GRUEN, a)
            c.set_line_width(6)
            for dx in (-70, -35, 0, 35, 70):
                c.move_to(x + dx, y + 50)
                c.curve_to(x + dx, y, x + dx + 12, y - 25, x + dx + 20, y - 45)
                c.stroke()
        c.restore()
    bild = zu_pil(fl)
    titel_oben(bild, L('Was lässt sich tun?'), t, T(s, 0.2), 150, 68)
    for i, (n, z) in enumerate(zip(namen, zeiten)):
        x = 400 + (i % 3) * 560
        y = 440 + (i // 3) * 330
        text(bild, (x, y + 95), L(n), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, T(s, z), 0.5))
    return bild


def szene_bilanz(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    karte_box(c, 180, 300, 760, 560, phase(t, T(s, 2.4), 0.6), WASSER)
    karte_box(c, 980, 300, 760, 560, phase(t, T(s, 11.7), 0.6), ROT)
    bild = zu_pil(fl)
    text(bild, (B / 2, 170), L('Die Bilanz ist gemischt'), es.titel_schrift(70), es.WEISS, 'ma', phase(t, T(s, 0.3), 0.7))
    a = phase(t, T(s, 2.4), 0.6)
    text(bild, (560, 350), 'FLIC-EN-FLAC', es.titel_schrift(52), es.WEISS, 'ma', a)
    text(bild, (560, 430), L('2009 bis 2018, durch Aufspülung'), es.mono(26, True), es.HELLBLAU, 'ma', phase(t, T(s, 4.3), 0.6))
    text(bild, (560, 550), f'+{zahl_de(6571, 0)} m²', es.titel_schrift(104), (140, 235, 190), 'ma', phase(t, T(s, 8.0), 0.7))
    text(bild, (560, 700), L('Strand gewonnen'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, T(s, 9.5), 0.6))
    b = phase(t, T(s, 11.7), 0.6)
    text(bild, (1360, 350), 'MONT-CHOISY', es.titel_schrift(52), es.WEISS, 'ma', b)
    text(bild, (1360, 550), L('geht weiter zurück'), es.titel_schrift(62), ROT_PIL, 'ma', phase(t, T(s, 12.6), 0.7))
    text(bild, (1360, 700), L('trotz Eingriffen'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, T(s, 13.1), 0.6))
    return bild


def szene_programm(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, mx = 420, 1000
    for i, (km, zeit, rot) in enumerate(((31, 4.4, False), (11.5, 15.3, True))):
        y = 430 + i * 270
        c.set_source_rgba(1, 1, 1, 0.1)
        runde_box(c, x0, y, mx, 78, 10)
        c.fill()
        p = phase(t, T(s, zeit), 1.0)
        c.set_source_rgba(*(ROT if rot else WASSER), 0.95 if p > 0 else 0)
        runde_box(c, x0, y, mx * km / 37 * p + 0.01, 78, 10)
        c.fill()
    bild = zu_pil(fl)
    titel_oben(bild, L('Schutzprogramm der Regierung'), t, T(s, 0.2), 160, 64)
    text(bild, (x0, 345), L('Programm: 33 Standorte'), es.titel_schrift(44), es.WEISS, 'la', phase(t, T(s, 2.7), 0.6))
    text(bild, (x0 + mx + 30, 445), L('31 km'), es.titel_schrift(60), es.WEISS, 'la', phase(t, T(s, 4.5), 0.6))
    text(bild, (x0 + mx + 30, 520), L('ca. 5 Mrd. Rupien'), es.mono(30, True), es.HELLBLAU, 'la', phase(t, T(s, 6.7), 0.6))
    text(bild, (x0, 615), L('Haushalt 2026/27: 17 Standorte'), es.titel_schrift(44), es.WEISS, 'la', phase(t, T(s, 9.8), 0.6))
    text(bild, (x0 + mx + 30, 715), L('11,5 km'), es.titel_schrift(60), es.WEISS, 'la', phase(t, T(s, 15.4), 0.6))
    text(bild, (x0 + mx + 30, 790), L('4 Mrd. Rupien'), es.mono(30, True), es.HELLBLAU, 'la', phase(t, T(s, 13.6), 0.6))
    return bild


def szene_puffer(t: float, s: Szene) -> Image.Image:
    m = 6.0  # Pixel je Meter (vereinfacht)
    xs = 520
    hw = xs + 20  # Hochwasserlinie
    fl, c = leinwand()
    strand(c, t, xs, a=1)
    gestrichelt(c, hw, WASSER_Y - 10, hw, WASSER_Y - 350, 0.9 * phase(t, T(s, 2.2), 0.6))
    for zeit, meter, farbe, y in ((3.5, 30, WASSER, WASSER_Y - 230), (4.8, 100, ROT, WASSER_Y - 310)):
        a = phase(t, T(s, zeit), 0.6)
        if a > 0:
            doppelpfeil(c, hw + 3, hw + meter * m * a, y, a, farbe)
    bild = zu_pil(fl)
    titel_oben(bild, L('Pufferzone ab Hochwasserlinie'), t, T(s, 0.3), 160, 64)
    text(bild, (hw, WASSER_Y - 375), L('Hochwasserlinie'), es.mono(26, True), es.HELLBLAU, 'ma', phase(t, T(s, 2.2), 0.6))
    text(bild, (hw + 30 * m + 120, WASSER_Y - 245), L('heute: 30 m'), es.titel_schrift(46), (140, 235, 190), 'la', phase(t, T(s, 3.6), 0.6))
    text(bild, (hw + 100 * m + 40, WASSER_Y - 325), L('empfohlen: bis zu 100 m'), es.titel_schrift(46), ROT_PIL, 'la', phase(t, T(s, 4.9), 0.6))
    text(bild, (B / 2, 880), L('Heute reicht sie nicht aus'), es.titel_schrift(60), DUNKEL, 'ma', phase(t, T(s, 8.3), 0.7))
    return bild


def szene_offen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    fragen = (('32 oder 37 km?', T(s, 2.2)), ('Wie weit zieht sich die Küste zurück?', s.satz_start(1)),
              ('Ist das Schutzprogramm finanziert?', s.satz_start(2)))
    b, ab = 500, 50
    x0 = (B - (3 * b + 2 * ab)) / 2
    for i, (_, z) in enumerate(fragen):
        karte_box(c, x0 + i * (b + ab), 300, b, 460, phase(t, z - 0.2, 0.5), ROT)
    bild = zu_pil(fl)
    titel_oben(bild, L('Offen bleibt vieles'), t, T(s, 0.2), 150, 68)
    d = ImageDraw.Draw(bild)
    for i, (fr, z) in enumerate(fragen):
        a = phase(t, z - 0.2, 0.5)
        x = x0 + i * (b + ab) + b / 2
        text(bild, (x, 350), '?', es.titel_schrift(130), ROT_PIL, 'ma', a)
        f = es.titel_schrift(42)
        for k, zl in enumerate(es.umbrechen(d, L(fr), f, b - 70)):
            text(bild, (x, 540 + k * 56), zl, f, es.WEISS, 'ma', a)
    return bild


def szene_ende30(t: float, s: Szene) -> Image.Image:
    """Szene 30: schützen oder zurückweichen, danach Dossier-Hinweis mit QR-Code."""
    vorn = 1 - phase(t, T(s, 7.6), 0.6)
    fl, c = leinwand()
    bild = zu_pil(fl)
    if vorn > 0:
        text(bild, (B / 2, 220), L('Wer unternimmt was?'), es.titel_schrift(80), es.WEISS, 'ma', phase(t, T(s, 3.9), 0.7) * vorn)
        ueber = Image.new('RGBA', bild.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ueber)
        for x, zeit in ((560, 5.7), (1360, 6.1)):
            d.rounded_rectangle([x - 380, 400, x + 380, 700], radius=24,
                                fill=(255, 255, 255, round(26 * phase(t, T(s, zeit), 0.6) * vorn)))
        bild.paste(ueber, (0, 0), ueber)
        passend(bild, (560, 530), L('schützen'), 680, 88, (140, 235, 190), 'ma', phase(t, T(s, 5.7), 0.6) * vorn)
        passend(bild, (1360, 530), L('zurückweichen'), 680, 88, ROT_PIL, 'ma', phase(t, T(s, 6.1), 0.6) * vorn)
    a = phase(t, T(s, 7.9), 0.6)
    if a > 0:
        logo = es.logo_weiss(150)
        alpha = logo.getchannel('A').point(lambda v: round(v * a))
        logo.putalpha(alpha)
        bild.paste(logo, (260, 300), logo)
    text(bild, (440, 330), 'gazet.morisyen.de', es.titel_schrift(96), deckkraft=a)
    text(bild, (444, 460), L('DOSSIER: KÜSTENEROSION · STAND 1.12.2026'), es.mono(30, True), es.HELLBLAU, 'la',
         phase(t, T(s, 8.4), 0.5))
    text(bild, (444, 520), L('Alle Quellen, Hintergründe und neue Meldungen'), es.text_schrift(38), es.WEISS, 'la',
         phase(t, T(s, 9.0), 0.5))
    q = phase(t, T(s, 9.6), 0.5)
    if q > 0:
        qr = lv.qr_bild(300, DOSSIER_URL)
        bild.paste(Image.blend(Image.new('RGB', qr.size, es.NAVY), qr, q), (1380, 280))
        text(bild, (1530, 600), L('ZUM DOSSIER'), es.mono(26, True), es.HELLBLAU, 'ma', q)
    return bild



SZENEN = [
    # --- Einstieg
    Szene(1, 'Bis Ende April 2026 verliert der Strand von Tamarin rund 30 Meter Breite, auf 150 Metern Länge. '
             'Und Tamarin ist kein Einzelfall.', 'Defimedia', szene_tamarin),
    Szene(2, 'Verschwindet die Traumküste von Mauritius? Je nach Bericht sind mehr als 32 bis mehr als 37 Kilometer '
             'der Küste von Erosion betroffen. Stand: Anfang Dezember 2026.', 'L\'Express, Defimedia',
          szene_frage, pause_nach=1.4),
    # --- Warum verschwinden Strände?
    Szene(3, 'Ein Strand ist kein festes Land, sondern ein Vorrat aus Sand, der ständig in Bewegung ist.',
          'Defimedia', szene_vorrat),
    Szene(4, 'Dünung, Gezeiten, Zyklone und Strömungen tragen Sand ab und lagern ihn wieder an. Solange das im '
             'Gleichgewicht bleibt, bleibt der Strand.', 'Defimedia', szene_kraefte),
    Szene(5, 'Dazu steigt das Meer: seit etwa dreißig Jahren um vier bis sechs Millimeter im Jahr. In Port-Louis '
             'waren es zwischen 1987 und 2020 im Schnitt 4,7 Millimeter.', 'Defimedia (MauRisCot)',
          szene_meer),
    Szene(6, 'Zyklone verstärken das. Nach Belal im Januar 2024 zeigten mehrere Strände Abbruchkanten.',
          'Defimedia', szene_zyklon, pause_nach=1.4),
    # --- Riffe und natürlicher Schutz
    Szene(7, 'Korallenriffe sind die natürlichen Wellenbrecher der Insel. Sie bremsen die Wellen, bevor sie den '
             'Strand erreichen.', 'Defimedia', szene_riff),
    Szene(8, 'Werden Riffe durch Korallenbleiche geschädigt, kommt mehr Energie an die Küste. In Flic-en-Flac '
             'gelten die Riffe als degradiert.', "L'Express", szene_bleiche),
    Szene(9, 'Dünen und Küstenpflanzen halten den Sand fest.', 'Defimedia', szene_duenen),
    Szene(10, 'Auch Mangroven gehören zum natürlichen Küstenschutz. Der Bericht von L\'Express nennt die '
              'Zerstörung von Mangroven und Dünen ausdrücklich als eine Ursache der Erosion.', "L'Express",
          szene_mangroven),
    Szene(11, 'Auch Seegraswiesen im flachen Wasser helfen: Sie tragen dazu bei, sandige Strände zu schützen, '
              'indem sie die Küstenerosion begrenzen.', "L'Express (5.7.2026)", szene_seegras),
    Szene(12, 'In Roches-Noires läuft seit Juli 2025 ein Versuch mit Seegras, getestet werden drei Techniken. Die '
              'Leitung hat die Organisation Reef Conservation, die EU zahlt, Hotelgruppen sind Partner. Nach etwa '
              'zehn Monaten heißt es, die ersten Ergebnisse seien ermutigend.', "L'Express (5.7.2026)",
          szene_versuch, pause_nach=1.4),
    # --- Menschliche Eingriffe
    Szene(13, 'Der Mensch greift ein: Gebäude direkt am Ufer oder auf Dünen, entfernte Pflanzen, Fahrzeuge auf dem '
              'Sand.', "L'Express, Defimedia", szene_eingriff),
    Szene(14, 'Mauern und Steinschüttungen stören den Sandtransport entlang der Küste. Der Schutz an einer Stelle '
              'kann das Problem zum nächsten Abschnitt verlagern.', 'Defimedia', szene_mauer),
    Szene(15, 'In Tamarin wurde im Dezember 2025 ohne Genehmigung ein Kanal an der Flussmündung gegraben, sagt der '
              'Umweltminister. Die Strömung verlagerte sich, der Strand brach ein.', "L'Express",
          szene_kanal, pause_nach=1.4),
    # --- Die Studie MauRisCot
    Szene(16, 'Wie groß ist das Risiko? Das zeigt die Studie MauRisCot. Das französische Geologische Institut BRGM '
              'hat sie mit Mauritius erstellt, die Entwicklungsagentur AFD zahlte eine Million Euro.',
          'AFD, Defimedia', szene_studie),
    Szene(17, 'Sie rechnet die Risiken für heute, für 2050 und für 2100 durch. Der Bericht erschien im November '
              '2025.', 'AFD', szene_zeitachse),
    Szene(18, 'Schon 2050 könnten über 4.000 bebaute Einheiten betroffen sein, 2100 rund 19.000. Etwa die Hälfte '
              'sind Wohnungen, der Rest meist Hotels. Eine Einheit ist nicht dasselbe wie ein Gebäude.',
          'Defimedia (MauRisCot)', szene_einheiten),
    Szene(19, 'Bis 2100 könnte sich die Küste in Flic-en-Flac um 75 bis 120 Meter zurückziehen.',
          'Defimedia (MauRisCot)', szene_rueckzug, pause_nach=1.4),
    # --- Beteiligte und Interessen
    Szene(20, 'Wer ist beteiligt? Das Ministerium, Hotels und Eigentümer, Bürgerinitiativen, Anwohner und die '
              'Wissenschaft. Jede Seite hat eigene Interessen.', 'Dossier', szene_beteiligte),
    Szene(21, 'Umweltminister Rajesh Bhagwan sagt: Das Laisser-faire ist keine Option mehr. Er schlägt eine '
              'zentrale Koordinierungsstelle und einen nationalen Verhaltenskodex für Strände vor.', "L'Express",
          szene_ministerium),
    Szene(22, 'Hotels und Eigentümer wollen Strand und Gebäude erhalten und setzen oft auf Schutzbauten. '
              'MauRisCot empfiehlt, solche Bauten bei Neubauten zu prüfen und Anlagen, wo möglich, '
              'zurückzuverlegen.', 'Defimedia (MauRisCot)', szene_hotels),
    Szene(23, 'Initiativen wie AKNL fordern einen strategischen Rückzug. Nur etwa 15 Prozent der Küste sind '
              'offiziell öffentliche Strände. In Bel Ombre verlangt ein Kollektiv 67.000 Quadratmeter Staatsland '
              'als öffentlichen Strand.', "Defimedia, L'Express", szene_initiativen),
    Szene(24, 'Auch Anwohner wollen schnell handeln. In Tamarin stoppte die Polizei im April Schutzarbeiten eines '
              'Aktivisten, weil sie nicht genehmigt waren.', "L'Express", szene_anwohner, pause_nach=1.4),
    # --- Rettung und offene Fragen
    Szene(25, 'Was lässt sich tun? Steinschüttungen, Sandsäcke, Gabionen, Mauern, Sandaufspülung und bepflanzte '
              'Dünen.', 'Defimedia', szene_massnahmen),
    Szene(26, 'Die Bilanz ist gemischt: In Flic-en-Flac gewann der Strand von 2009 bis 2018 durch Aufspülung rund '
              '6.571 Quadratmeter. In Mont-Choisy ging er trotz Eingriffen weiter zurück.', 'Defimedia',
          szene_bilanz),
    Szene(27, 'Das Schutzprogramm der Regierung umfasst 33 Standorte auf 31 Kilometern und soll etwa fünf Milliarden '
              'Rupien kosten. Im Haushalt 2026/27 stehen vier Milliarden Rupien für 11,5 Kilometer an 17 Standorten '
              'bereit.', "L'Express, Defimedia", szene_programm),
    Szene(28, 'MauRisCot empfiehlt, die Pufferzone von heute 30 auf bis zu 100 Meter ab der Hochwasserlinie '
              'auszuweiten. Heute reiche sie nicht aus.', 'Defimedia (MauRisCot)', szene_puffer),
    Szene(29, 'Offen bleibt vieles: Sind es 32 oder 37 Kilometer? Wie weit zieht sich die Küste zurück? Und ist das '
              'Schutzprogramm finanziert?', 'Dossier', szene_offen, pause_nach=1.4),
    Szene(30, 'Die Frage ist also nicht nur, ob Strände verschwinden, sondern wer was dagegen unternimmt: schützen '
              'oder zurückweichen. Mehr Hintergründe, alle Quellen und die neuesten Meldungen finden Sie auf '
              'gazet.morisyen.de. Und unsere täglichen Nachrichten aus Mauritius gibt es hier auf unserem Kanal. '
              'Bis bald!', '', szene_ende30),
]

TEXT_EN: dict[int, str] = {
    1: 'By the end of April 2026, the beach at Tamarin has lost about 30 metres of width, along 150 metres of shoreline. And Tamarin is not an isolated case.',
    2: 'Is the dream coastline of Mauritius disappearing? Depending on the report, more than 32 to more than 37 kilometres of the coast are affected by erosion. As of early December 2026.',
    3: 'A beach is not solid land, but a stock of sand that is constantly on the move.',
    4: 'Swell, tides, cyclones and currents carry sand away and deposit it again. As long as this stays in balance, the beach stays.',
    5: 'On top of that, the sea is rising: for about thirty years, by four to six millimetres a year. In Port Louis it averaged 4.7 millimetres between 1987 and 2020.',
    6: 'Cyclones make this worse. After Belal in January 2024, several beaches showed erosion scarps.',
    7: "Coral reefs are the island's natural breakwaters. They slow the waves before they reach the beach.",
    8: 'When reefs are damaged by coral bleaching, more energy reaches the coast. At Flic-en-Flac the reefs are described as degraded.',
    9: 'Dunes and coastal plants hold the sand in place.',
    10: "Mangroves are also part of natural coastal protection. The L'Express report expressly names the destruction of mangroves and dunes as one cause of erosion.",
    11: 'Seagrass meadows in the shallow water help too: they help protect sandy beaches by limiting coastal erosion.',
    12: 'At Roches-Noires, a seagrass trial has been running since July 2025, testing three techniques. The organisation Reef Conservation leads it, the EU pays, and hotel groups are partners. After about ten months, the first results are said to be encouraging.',
    13: 'People intervene too: buildings right on the shore or on dunes, plants removed, vehicles driving on the sand.',
    14: 'Walls and rock revetments disturb the movement of sand along the coast. Protection at one spot can shift the problem to the next stretch.',
    15: 'At Tamarin, a channel was dug at the river mouth without permission in December 2025, says the environment minister. The current shifted and the beach collapsed.',
    16: 'How big is the risk? The MauRisCot study shows it. The French geological survey BRGM carried it out with Mauritius, and the development agency AFD paid one million euros.',
    17: 'It calculates the risks for today, for 2050 and for 2100. The report was published in November 2025.',
    18: 'By 2050, more than 4,000 built units could be affected, by 2100 around 19,000. About half are apartments, the rest mostly hotels. A unit is not the same as a building.',
    19: 'By 2100, the coast at Flic-en-Flac could retreat by 75 to 120 metres.',
    20: "Who is involved? The ministry, hotels and owners, citizens' groups, residents and the scientists. Each side has its own interests.",
    21: 'Environment Minister Rajesh Bhagwan says: Laissez-faire is no longer an option. He proposes a central coordinating body and a national code of conduct for beaches.',
    22: 'Hotels and owners want to keep the beach and their buildings, and often rely on protective structures. MauRisCot recommends reviewing such structures for new buildings and moving facilities back where possible.',
    23: 'Groups such as AKNL call for a strategic retreat. Only about 15 per cent of the coast is officially public beach. At Bel Ombre, a collective demands 67,000 square metres of state land as a public beach.',
    24: 'Residents also want to act quickly. At Tamarin in April, police stopped protective works by an activist because they were not authorised.',
    25: 'What can be done? Rock revetments, sandbags, gabions, walls, beach replenishment and planted dunes.',
    26: 'The record is mixed: at Flic-en-Flac the beach gained, from 2009 to 2018, through replenishment, about 6,571 square metres. At Mont-Choisy it kept retreating despite interventions.',
    27: "The government's protection programme covers 33 sites over 31 kilometres and is expected to cost about five billion rupees. The 2026/27 budget provides four billion rupees for 11.5 kilometres at 17 sites.",
    28: "MauRisCot recommends widening the buffer zone from today's 30 metres to up to 100 metres from the high-water line. Today it is not enough.",
    29: 'Much remains open: is it 32 or 37 kilometres? How far will the coast retreat? And is the protection programme funded?',
    30: 'The question is therefore not only whether beaches will disappear, but who does what about it: protect or retreat. More background, all sources and the latest news are at gazet.morisyen.de. And our daily news from Mauritius is right here on our channel. See you soon!',
}

TEXT_FR: dict[int, str] = {
    1: "Fin avril 2026, la plage de Tamarin a perdu environ 30 mètres de largeur, sur 150 mètres de long. Et Tamarin n'est pas un cas isolé.",
    2: "La côte de rêve de Maurice est-elle en train de disparaître ? Selon les rapports, plus de 32 à plus de 37 kilomètres de côte sont touchés par l'érosion. Situation début décembre 2026.",
    3: "Une plage n'est pas une terre ferme, mais un stock de sable en perpétuel mouvement.",
    4: "La houle, les marées, les cyclones et les courants emportent du sable et le redéposent. Tant que cet équilibre est préservé, la plage subsiste.",
    5: "En plus, la mer monte : depuis environ trente ans, de quatre à six millimètres par an. À Port-Louis, entre 1987 et 2020, la hausse moyenne était de 4,7 millimètres.",
    6: "Les cyclones aggravent la situation. Après Belal, en janvier 2024, plusieurs plages présentaient des falaises d'érosion.",
    7: "Les récifs coralliens sont les brise-lames naturels de l'île. Ils freinent les vagues avant qu'elles n'atteignent la plage.",
    8: "Quand les récifs sont abîmés par le blanchissement des coraux, davantage d'énergie arrive sur la côte. À Flic-en-Flac, les récifs sont jugés dégradés.",
    9: "Les dunes et la végétation littorale retiennent le sable.",
    10: "Les mangroves font aussi partie de la protection naturelle de la côte. L'article de L'Express cite expressément la destruction des mangroves et des dunes parmi les causes de l'érosion.",
    11: "Les herbiers marins, en eau peu profonde, aident aussi : ils contribuent à protéger les plages de sable en limitant l'érosion côtière.",
    12: "À Roches-Noires, un essai avec des herbiers marins est en cours depuis juillet 2025, avec trois techniques testées. La direction est assurée par l'organisation Reef Conservation, l'Union européenne finance, des groupes hôteliers sont partenaires. Après environ dix mois, les premiers résultats sont jugés encourageants.",
    13: "L'homme intervient aussi : bâtiments en bord de mer ou sur les dunes, végétation retirée, véhicules sur le sable.",
    14: "Les murs et les enrochements perturbent le transport du sable le long de la côte. La protection d'un endroit peut déplacer le problème vers le tronçon voisin.",
    15: "À Tamarin, en décembre 2025, un canal a été creusé sans autorisation à l'embouchure de la rivière, selon le ministre de l'Environnement. Le courant s'est déplacé et la plage s'est effondrée.",
    16: "Quelle est l'ampleur du risque ? C'est ce que montre l'étude MauRisCot. Le bureau géologique français BRGM l'a réalisée avec Maurice, et l'agence de développement AFD a versé un million d'euros.",
    17: "Elle calcule les risques pour aujourd'hui, pour 2050 et pour 2100. Le rapport a été publié en novembre 2025.",
    18: "Dès 2050, plus de 4 000 unités bâties pourraient être touchées, environ 19 000 en 2100. Environ la moitié sont des logements, le reste surtout des hôtels. Une unité n'est pas la même chose qu'un bâtiment.",
    19: "D'ici 2100, la côte de Flic-en-Flac pourrait reculer de 75 à 120 mètres.",
    20: "Qui est concerné ? Le ministère, les hôtels et les propriétaires, les collectifs citoyens, les riverains et les scientifiques. Chaque partie a ses propres intérêts.",
    21: "Le ministre de l'Environnement, Rajesh Bhagwan, déclare : le laisser-faire n'est plus une option. Il propose un organe central de coordination et un code de conduite national pour les plages.",
    22: "Les hôtels et les propriétaires veulent préserver la plage et leurs bâtiments, et misent souvent sur des ouvrages de protection. MauRisCot recommande de réexaminer ces ouvrages pour les nouvelles constructions et de reculer les installations lorsque c'est possible.",
    23: "Des collectifs comme l'AKNL réclament un recul stratégique. Seulement environ 15 pour cent du littoral sont des plages officiellement publiques. À Bel Ombre, un collectif demande 67 000 mètres carrés de terres de l'État comme plage publique.",
    24: "Les riverains veulent aussi agir vite. À Tamarin, en avril, la police a arrêté des travaux de protection menés par un militant, parce qu'ils n'étaient pas autorisés.",
    25: "Que faire ? Des enrochements, des sacs de sable, des gabions, des murs, du rechargement en sable et des dunes replantées.",
    26: "Le bilan est mitigé : à Flic-en-Flac, la plage a gagné, de 2009 à 2018, grâce au rechargement, environ 6 571 mètres carrés. À Mont-Choisy, elle a continué de reculer malgré les interventions.",
    27: "Le programme de protection du gouvernement couvre 33 sites sur 31 kilomètres et doit coûter environ cinq milliards de roupies. Pour l'exercice budgétaire 2026 à 2027, quatre milliards de roupies sont prévus pour 11,5 kilomètres sur 17 sites.",
    28: "MauRisCot recommande d'élargir la zone tampon, aujourd'hui de 30 mètres, jusqu'à 100 mètres à partir de la ligne des hautes eaux. Aujourd'hui, elle ne suffit pas.",
    29: "Beaucoup de choses restent ouvertes : est-ce 32 ou 37 kilomètres ? Jusqu'où la côte reculera-t-elle ? Et le programme de protection est-il financé ?",
    30: "La question n'est donc pas seulement de savoir si les plages disparaissent, mais qui fait quoi : protéger ou reculer. Pour plus de contexte, toutes les sources et les dernières informations, rendez-vous sur gazet.morisyen.de. Et nos informations quotidiennes de Maurice sont ici, sur notre chaîne. À bientôt !",
}

TEXTE: dict[str, dict[int, str]] = {'en': TEXT_EN, 'fr': TEXT_FR}

# Wort-Anker je Szene für EN/FR: (deutsches Wort, englisches Wort, französisches Wort). Die Einsatzzeiten der Grafiken sind
# an der deutschen Tonspur entworfen; lernvideo.T bildet sie über Satzgrenzen und diese Anker auf die Wörter der anderen
# Sprache ab. Ein leerer Eintrag bedeutet: für diese Sprache kein Anker (nur Satzgrenzen). Prüfen mit
# lernvideo_pruefen.py wortsync.
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('Ende', 'end', ''), ('verliert', 'lost', ''), ('30', '30', ''), ('150', '150', ''), ('kein', 'not', '')],
    2: [('Je', 'Depending', ''), ('32', '32', ''), ('37', '37', ''), ('Erosion', 'erosion', ''), ('Stand', 'As', '')],
    3: [('sondern', 'but', ''), ('ständig', 'constantly', '')],
    4: [('Dünung', 'Swell', ''), ('Gezeiten', 'tides', ''), ('Zyklone', 'cyclones', ''), ('Strömungen', 'currents', ''),
        ('Gleichgewicht', 'balance', '')],
    5: [('Dazu', 'top', ''), ('etwa', 'about', ''), ('4', '4', ''), ('Schnitt', 'averaged', '')],
    6: [('verstärken', 'worse', ''), ('Januar', 'January', ''), ('zeigten', 'showed', ''), ('Abbruchkanten', 'scarps', '')],
    7: [('Wellenbrecher', 'breakwaters', ''), ('bremsen', 'slow', '')],
    8: [('Korallenbleiche', 'bleaching', ''), ('Energie', 'energy', ''), ('degradiert', 'degraded', '')],
    9: [('Küstenpflanzen', 'plants', ''), ('Sand', 'sand', '')],
    10: [('Mangroven', 'Mangroves', ''), ('Küstenschutz', 'protection', ''), ('Zerstörung', 'destruction', ''),
         ('Dünen', 'dunes', ''), ('Ursache', 'cause', '')],
    11: [('flachen', 'shallow', ''), ('sandige', 'sandy', ''), ('begrenzen', 'limiting', '')],
    12: [('Juli', 'July', ''), ('drei', 'three', ''), ('Organisation', 'organisation', ''), ('EU', 'EU', ''), ('Hotelgruppen', 'hotel', ''),
         ('Monaten', 'months', ''), ('ermutigend', 'encouraging', '')],
    13: [('Gebäude', 'Buildings', ''), ('entfernte', 'removed', ''), ('Fahrzeuge', 'vehicles', '')],
    14: [('Mauern', 'Walls', ''), ('Sandtransport', 'movement', ''), ('Schutz', 'Protection', ''),
         ('verlagern', 'shift', '')],
    15: [('Tamarin', 'Tamarin', ''), ('ohne', 'without', ''), ('Genehmigung', 'permission', ''), ('Umweltminister', 'Minister', ''),
         ('Strömung', 'current', ''), ('Strand', 'beach', '')],
    16: [('Risiko', 'risk', ''), ('Studie', 'study', ''), ('Institut', 'Survey', ''), ('Mauritius', 'Mauritius', ''),
         ('AFD', 'AFD', ''), ('Million', 'million', '')],
    17: [('heute', 'today', ''), ('2050', '2050', ''), ('und', 'and', ''), ('Bericht', 'report', ''),
         ('November', 'November', '')],
    18: [('2050', '2050', ''), ('4', '4000', ''), ('19', '19000', ''), ('Hälfte', 'half', ''), ('Hotels', 'hotels', ''),
         ('Einheit', 'unit', '')],
    19: [('2100', '2100', ''), ('75', '75', ''), ('120', '120', '')],
    20: [('beteiligt', 'involved', ''), ('Ministerium', 'ministry', ''), ('Hotels', 'hotels', ''),
         ('Bürgerinitiativen', 'groups', ''), ('Anwohner', 'residents', ''), ('Wissenschaft', 'scientists', ''),
         ('Interessen', 'interests', '')],
    21: [('Umweltminister', 'Minister', ''), ('keine', 'no', ''), ('zentrale', 'central', ''),
         ('nationalen', 'national', '')],
    22: [('Hotels', 'Hotels', ''), ('Gebäude', 'buildings', ''), ('Schutzbauten', 'structures', ''),
         ('Neubauten', 'new', ''), ('zurück', 'back', '')],
    23: [('AKNL', 'AKNL', ''), ('Rückzug', 'retreat', ''), ('15', '15', ''), ('67', '67', ''), ('Staatsland', 'state', '')],
    24: [('Anwohner', 'Residents', ''), ('Tamarin', 'Tamarin', ''), ('Polizei', 'police', ''),
         ('genehmigt', 'authorised', '')],
    25: [('tun', 'done', ''), ('Steinschüttungen', 'revetments', ''),
         ('Gabionen', 'gabions', ''), ('Mauern', 'walls', ''), ('Sandaufspülung', 'replenishment', ''),
         ('Dünen', 'dunes', '')],
    26: [('Bilanz', 'record', ''), ('2009', '', ''), ('2018', '2018', ''), ('Aufspülung', 'replenishment', ''),
         ('6571', '6', ''), ('Quadratmeter', 'square', '')],
    27: [('33', '33', ''), ('31', '31', ''), ('5', '5', ''), ('Haushalt', 'budget', ''), ('Milliarden', 'billion', ''),
         ('11', '11.5', ''), ('17', '17', '')],
    28: [('Pufferzone', 'buffer', ''), ('30', '30', ''), ('100', '100', ''), ('Heute', 'Today', '')],
    29: [('32', '32', ''), ('37', '37', ''), ('Wie', 'How', ''), ('Schutzprogramm', 'programme', '')],
    30: [('oder', 'or', ''), ('Mehr', 'background', '')],
}


# französische Anker (gleiche Reihenfolge wie die deutschen je Szene)
_ANKER_FR = {
    1: ['fin', 'perdu', '30', '150', 'pas'], 2: ['Selon', '32', '37', 'érosion', 'Situation'],
    3: ['mais', 'perpétuel'], 4: ['houle', 'marées', 'cyclones', 'courants', 'équilibre'],
    5: ['plus', 'environ', 'quatre', 'moyenne'], 6: ['aggravent', 'janvier', 'présentaient', 'falaises'],
    7: ['brise-lames', 'freinent'], 8: ['blanchissement', 'énergie', 'dégradés'], 9: ['végétation', 'sable'],
    10: ['mangroves', 'protection', 'destruction', 'dunes', 'causes'], 11: ['peu', 'sable', 'limitant'],
    12: ['juillet', 'trois', 'organisation', 'Union', 'hôteliers', 'mois', 'encourageants'],
    13: ['bâtiments', 'retirée', 'véhicules'], 14: ['murs', 'transport', 'protection', 'déplacer'],
    15: ['Tamarin', 'sans', 'autorisation', 'ministre', 'courant', 'plage'],
    16: ['risque', 'étude', 'géologique', 'Maurice', 'développement', 'million'],
    17: ["aujourd'hui", '2050', 'et', 'rapport', 'novembre'],
    18: ['2050', '4000', '19000', 'moitié', 'hôtels', 'unité'], 19: ['2100', 'reculer', '120'],
    20: ['concerné', 'ministère', 'hôtels', 'collectifs', 'riverains', 'scientifiques', 'intérêts'],
    21: ['ministre', 'plus', 'central', 'national'], 22: ['hôtels', 'bâtiments', 'ouvrages', 'nouvelles', 'reculer'],
    23: ['AKNL', 'recul', '15', '67', 'terres'], 24: ['riverains', 'Tamarin', 'police', 'autorisés'],
    25: ['faire', 'enrochements', 'gabions', 'murs', 'rechargement', 'dunes'],
    26: ['bilan', '2009', '2018', 'rechargement', '6', 'mètres'],
    27: ['33', '31', 'cinq', 'budget', 'milliards', '11', '17'], 28: ['zone', '30', '100', "Aujourd'hui"],
    29: ['32', '37', 'Jusqu', 'programme'], 30: ['ou', 'plus'],
}
for _nr, _fr in _ANKER_FR.items():
    assert len(_fr) == len(ANKER[_nr]), _nr
    ANKER[_nr] = [(d, e, f) for (d, e, _), f in zip(ANKER[_nr], _fr)]


UI_EN: dict[str, str] = {
    '11,5 km': '11.5 km', '2009 bis 2018, durch Aufspülung': '2009 to 2018, through replenishment',
    '30 m Breite': '30 m of width', '32 oder 37 km?': '32 or 37 km?', '4 Mrd. Rupien': 'Rs 4 billion',
    '4 bis 6 mm pro Jahr': '4 to 6 mm a year', 'AKNL: strategischer Rückzug': 'AKNL: strategic retreat',
    'Abbruchkante': 'Erosion scarp',
    'Alle Quellen, Hintergründe und neue Meldungen': 'All sources, background and latest news',
    'Anlagen, wo möglich, zurückverlegen': 'Move facilities back where possible', 'Anwohner': 'Residents',
    'Aussage des Umweltministers': 'Statement by the environment minister', 'BELAL · JANUAR 2024': 'BELAL · JANUARY 2024',
    'Bel Ombre: 67.000 m² Staatsland als öffentlicher Strand': 'Bel Ombre: 67,000 m² of state land as a public beach',
    'Bericht': 'Report', 'Betroffene bebaute Einheiten': 'Affected built units', 'Bürgerinitiativen': "Citizens' groups",
    'DOSSIER: KÜSTENEROSION · STAND 1.12.2026': 'EXPLAINER: COASTAL EROSION · AS OF 1 DEC 2026',
    'Darstellung stark übertrieben': 'Greatly exaggerated for clarity',
    'Das Laisser-faire ist keine Option mehr.': 'Laissez-faire is no longer an option.',
    'Das Meer steigt': 'The sea is rising', "L'Express (5.7.2026)": "L'Express (5 July 2026)",
    'Dossier': 'Explainer', 'Der Mensch greift ein': 'People intervene', 'Die Bilanz ist gemischt': 'The record is mixed',
    'Dünen': 'Dunes', 'Dünen und Küstenpflanzen halten den Sand fest': 'Dunes and coastal plants hold the sand',
    'Dünung': 'Swell', 'Ein Strand ist ein Vorrat aus Sand': 'A beach is a stock of sand',
    'Eine Einheit ist nicht dasselbe wie ein Gebäude': 'A unit is not the same as a building',
    'Erste Ergebnisse: ermutigend': 'First results: encouraging', 'Europäische Union': 'European Union',
    'FINANZIERUNG': 'FUNDING', 'FLIC-EN-FLAC · BIS 2100': 'FLIC-EN-FLAC · BY 2100',
    'FLIC-EN-FLAC: RIFFE DEGRADIERT': 'FLIC-EN-FLAC: REEFS DEGRADED', 'Fahrzeuge': 'Vehicles', 'Fluss': 'River',
    'Gabionen': 'Gabions', 'Gebäude am Ufer': 'Buildings on the shore', 'Gezeiten': 'Tides',
    'Grund: nicht genehmigt': 'Reason: not authorised', 'Haushalt 2026/27: 17 Standorte': '2026/27 budget: 17 sites',
    'Heute': 'Today', 'Heute reicht sie nicht aus': 'Today it is not enough', 'Hochwasserlinie': 'High-water line',
    'Hotelgruppen': 'Hotel groups', 'Hotels und Eigentümer': 'Hotels and owners',
    'Im Gleichgewicht bleibt der Strand': 'In balance, the beach stays',
    'Ist das Schutzprogramm finanziert?': 'Is the protection programme funded?', 'Jahr': 'year',
    'Jede Seite hat eigene Interessen': 'Each side has its own interests', 'Juli 2025': 'July 2025',
    'Kein Einzelfall': 'Not an isolated case', 'Korallenbleiche': 'Coral bleaching', 'Korallenriff': 'Coral reef',
    'Korallenriffe: natürliche Wellenbrecher': 'Coral reefs: natural breakwaters', 'Küste': 'Coast',
    'LEITUNG': 'LEAD', 'MAURISCOT EMPFIEHLT': 'MAURISCOT RECOMMENDS', 'Mangroven': 'Mangroves', 'Mauern': 'Walls',
    'Mauern und Steinschüttungen': 'Walls and rock revetments', 'Ministerium': 'Ministry',
    'Offen bleibt vieles': 'Much remains open', 'PARTNER': 'PARTNERS', 'Pflanzen entfernt': 'Plants removed',
    'Polizei stoppt Schutzarbeiten eines Aktivisten': "Police stop an activist's protective works",
    'Port-Louis 1987–2020': 'Port Louis 1987–2020', 'Programm: 33 Standorte': 'Programme: 33 sites',
    'Pufferzone ab Hochwasserlinie': 'Buffer zone from the high-water line',
    'ROCHES-NOIRES · SEEGRAS-VERSUCH': 'ROCHES-NOIRES · SEAGRASS TRIAL',
    'Risiken für heute, 2050 und 2100': 'Risks for today, 2050 and 2100',
    'STAND: ANFANG DEZEMBER 2026': 'AS OF EARLY DECEMBER 2026', 'Sand weg': 'Sand lost', 'Sand zurück': 'Sand returns',
    'Sandaufspülung': 'Beach replenishment', 'Sandsäcke': 'Sandbags',
    'Sandtransport entlang der Küste': 'Sand transport along the coast', 'Sandvorrat': 'Sand stock',
    'Schutzbauten bei Neubauten prüfen': 'Review protective structures for new buildings',
    'Schutzprogramm der Regierung': 'Government protection programme', 'Seegras': 'Seagrass',
    'Seegraswiesen': 'Seagrass meadows', 'Steinschüttungen': 'Rock revetments', 'Strand gewonnen': 'beach gained',
    'Strand und Gebäude erhalten': 'Keep beach and buildings',
    'Strömung verlagert sich, der Strand bricht ein': 'The current shifts, the beach collapses',
    'Strömungen': 'Currents', 'Studie zu Küstenrisiken': 'Coastal risk study',
    'TAMARIN · BIS ENDE APRIL 2026': 'TAMARIN · BY THE END OF APRIL 2026', 'TAMARIN · DEZEMBER 2025': 'TAMARIN · DECEMBER 2025',
    'Technik 1': 'Technique 1', 'Technik 2': 'Technique 2', 'Technik 3': 'Technique 3',
    'Umweltminister Rajesh Bhagwan': 'Environment Minister Rajesh Bhagwan', 'Umweltministerium': 'Environment Ministry',
    "Verschwindet Mauritius' Traumküste?": "Is Mauritius's dream coastline disappearing?",
    'Was lässt sich tun?': 'What can be done?', 'Wer ist beteiligt?': 'Who is involved?',
    'Wer unternimmt was?': 'Who does what?', 'Wie groß ist das Risiko?': 'How big is the risk?',
    'Wie weit zieht sich die Küste zurück?': 'How far will the coast retreat?', 'Wissenschaft': 'Science',
    'Wohnungen': 'Apartments', 'Wurzeln halten den Sand': 'Roots hold the sand', 'ZUM DOSSIER': 'TO THE EXPLAINER',
    'Zerstörung von Mangroven und Dünen = Ursache der Erosion': 'Destruction of mangroves and dunes = cause of erosion',
    'Zyklone': 'Cyclones', 'auf 150 m Länge': 'along 150 m of shoreline', 'begrenzen die Erosion': 'limit erosion',
    'bepflanzte Dünen': 'Planted dunes', 'ca. 5 Mrd. Rupien': 'about Rs 5 billion',
    'der Küste: offiziell öffentliche Strände': 'of the coast is officially public beach',
    'empfohlen: bis zu 100 m': 'recommended: up to 100 m', 'französisches Geologisches Institut': 'French geological survey',
    'gebleichtes Riff': 'Bleached reef', 'geht weiter zurück': 'keeps retreating', 'geschützt': 'protected',
    'heute': 'today', 'heute: 30 m': 'today: 30 m', 'hohe Wellen': 'high waves', 'immer in Bewegung': 'always on the move',
    'mehr Energie an der Küste': 'more energy at the coast', 'meist Hotels': 'mostly hotels',
    'nach etwa 10 Monaten': 'after about 10 months',
    'nationaler Verhaltenskodex für Strände': 'national code of conduct for beaches',
    'natürlicher Küstenschutz': 'natural coastal protection', 'neuer Kanal': 'new channel',
    'nächster Abschnitt: Erosion': 'next stretch: erosion', 'oft: Schutzbauten': 'often: protective structures',
    'ohne Genehmigung gegraben': 'dug without permission', 'rund 19.000': 'about 19,000',
    'schwächere Wellen': 'weaker waves', 'schützen': 'protect', 'schützen sandige Strände': 'protect sandy beaches',
    'seit etwa 30 Jahren': 'for about 30 years', 'trotz Eingriffen': 'despite interventions',
    'von Erosion betroffene Küste': 'coast affected by erosion', 'wollen schnell handeln': 'want to act quickly',
    'zahlte 1 Million Euro': 'paid €1 million', 'zentrale Koordinierungsstelle': 'central coordinating body',
    'zurückweichen': 'retreat', 'über 32 km': 'over 32 km', 'über 37 km': 'over 37 km', 'über 4.000': 'over 4,000',
}

UI_FR: dict[str, str] = {
    '2009 bis 2018, durch Aufspülung': '2009 à 2018, grâce au rechargement', '30 m Breite': '30 m de largeur',
    '32 oder 37 km?': '32 ou 37 km ?', '4 Mrd. Rupien': '4 Mds de roupies', '4 bis 6 mm pro Jahr': '4 à 6 mm par an',
    'AKNL: strategischer Rückzug': 'AKNL : recul stratégique', 'Abbruchkante': "Falaise d'érosion",
    'Alle Quellen, Hintergründe und neue Meldungen': 'Sources, contexte et dernières informations',
    'Anlagen, wo möglich, zurückverlegen': 'Reculer les installations si possible', 'Anwohner': 'Riverains',
    'Aussage des Umweltministers': "Déclaration du ministre de l'Environnement",
    'BELAL · JANUAR 2024': 'BELAL · JANVIER 2024',
    'Bel Ombre: 67.000 m² Staatsland als öffentlicher Strand': "Bel Ombre : 67 000 m² de terres de l'État comme plage publique",
    'Bericht': 'Rapport', 'Betroffene bebaute Einheiten': 'Unités bâties touchées',
    'Bürgerinitiativen': 'Collectifs citoyens',
    'DOSSIER: KÜSTENEROSION · STAND 1.12.2026': 'DOSSIER : ÉROSION CÔTIÈRE · AU 01/12/2026',
    'Darstellung stark übertrieben': 'Représentation très exagérée',
    'Das Laisser-faire ist keine Option mehr.': "Le laisser-faire n'est plus une option.",
    'Das Meer steigt': 'La mer monte', "L'Express (5.7.2026)": "L'Express (5 juillet 2026)",
    'Der Mensch greift ein': "L'homme intervient", 'Die Bilanz ist gemischt': 'Le bilan est mitigé',
    'Dünen': 'Dunes', 'Dünen und Küstenpflanzen halten den Sand fest': 'Dunes et végétation retiennent le sable',
    'Dünung': 'Houle', 'Ein Strand ist ein Vorrat aus Sand': 'Une plage est un stock de sable',
    'Eine Einheit ist nicht dasselbe wie ein Gebäude': "Une unité n'est pas un bâtiment",
    'Erste Ergebnisse: ermutigend': 'Premiers résultats : encourageants', 'Europäische Union': 'Union européenne',
    'FINANZIERUNG': 'FINANCEMENT', 'FLIC-EN-FLAC · BIS 2100': "FLIC-EN-FLAC · D'ICI 2100",
    'FLIC-EN-FLAC: RIFFE DEGRADIERT': 'FLIC-EN-FLAC : RÉCIFS DÉGRADÉS', 'Fahrzeuge': 'Véhicules', 'Fluss': 'Rivière',
    'Gabionen': 'Gabions', 'Gebäude am Ufer': 'Bâtiments en bord de mer', 'Gezeiten': 'Marées',
    'Grund: nicht genehmigt': 'Motif : non autorisé', 'Haushalt 2026/27: 17 Standorte': 'Budget 2026/27 : 17 sites',
    'Heute': "Aujourd'hui", 'Heute reicht sie nicht aus': "Aujourd'hui, elle ne suffit pas",
    'Hochwasserlinie': 'Ligne des hautes eaux', 'Hotelgruppen': 'Groupes hôteliers',
    'Hotels und Eigentümer': 'Hôtels et propriétaires', 'Im Gleichgewicht bleibt der Strand': "À l'équilibre, la plage subsiste",
    'Ist das Schutzprogramm finanziert?': 'Le programme de protection est-il financé ?', 'Jahr': 'an',
    'Jede Seite hat eigene Interessen': 'Chaque partie a ses intérêts', 'Juli 2025': 'Juillet 2025',
    'Kein Einzelfall': 'Pas un cas isolé', 'Korallenbleiche': 'Blanchissement des coraux',
    'Korallenriff': 'Récif corallien', 'Korallenriffe: natürliche Wellenbrecher': 'Récifs coralliens : brise-lames naturels',
    'Küste': 'Côte', 'LEITUNG': 'DIRECTION', 'MAURISCOT EMPFIEHLT': 'MAURISCOT RECOMMANDE', 'Mangroven': 'Mangroves',
    'Mauern': 'Murs', 'Mauern und Steinschüttungen': 'Murs et enrochements', 'Mauritius': 'Maurice',
    'Ministerium': 'Ministère', 'November 2025': 'novembre 2025', 'Offen bleibt vieles': 'Beaucoup reste ouvert',
    'PARTNER': 'PARTENAIRES', 'Pflanzen entfernt': 'Végétation retirée',
    'Polizei stoppt Schutzarbeiten eines Aktivisten': "La police arrête les travaux d'un militant",
    'Port-Louis 1987–2020': 'Port-Louis 1987–2020', 'Programm: 33 Standorte': 'Programme : 33 sites',
    'Pufferzone ab Hochwasserlinie': 'Zone tampon depuis la ligne des hautes eaux',
    'ROCHES-NOIRES · SEEGRAS-VERSUCH': 'ROCHES-NOIRES · ESSAI SUR LES HERBIERS',
    'Risiken für heute, 2050 und 2100': "Risques pour aujourd'hui, 2050 et 2100",
    'STAND: ANFANG DEZEMBER 2026': 'SITUATION : DÉBUT DÉCEMBRE 2026', 'Sand weg': 'Sable emporté',
    'Sand zurück': 'Sable redéposé', 'Sandaufspülung': 'Rechargement en sable', 'Sandsäcke': 'Sacs de sable',
    'Sandtransport entlang der Küste': 'Transport du sable le long de la côte', 'Sandvorrat': 'Stock de sable',
    'Schutzbauten bei Neubauten prüfen': 'Réexaminer les ouvrages pour les nouvelles constructions',
    'Schutzprogramm der Regierung': 'Programme de protection du gouvernement', 'Seegras': 'Herbier marin',
    'Seegraswiesen': 'Herbiers marins', 'Steinschüttungen': 'Enrochements', 'Strand gewonnen': 'de plage gagnés',
    'Strand und Gebäude erhalten': 'Préserver plage et bâtiments',
    'Strömung verlagert sich, der Strand bricht ein': "Le courant se déplace, la plage s'effondre",
    'Strömungen': 'Courants', 'Studie zu Küstenrisiken': 'Étude des risques côtiers',
    'TAMARIN · APRIL': 'TAMARIN · AVRIL', 'TAMARIN · BIS ENDE APRIL 2026': 'TAMARIN · FIN AVRIL 2026',
    'TAMARIN · DEZEMBER 2025': 'TAMARIN · DÉCEMBRE 2025', 'Technik 1': 'Technique 1', 'Technik 2': 'Technique 2',
    'Technik 3': 'Technique 3', 'Umweltminister Rajesh Bhagwan': "Ministre de l'Environnement Rajesh Bhagwan",
    'Umweltministerium': "Ministère de l'Environnement",
    "Verschwindet Mauritius' Traumküste?": 'La côte de rêve de Maurice disparaît-elle ?',
    'Was lässt sich tun?': 'Que faire ?', 'Wer ist beteiligt?': 'Qui est concerné ?', 'Wer unternimmt was?': 'Qui fait quoi ?',
    'Wie groß ist das Risiko?': "Quelle est l'ampleur du risque ?",
    'Wie weit zieht sich die Küste zurück?': "Jusqu'où la côte reculera-t-elle ?", 'Wissenschaft': 'Science',
    'Wohnungen': 'Logements', 'Wurzeln halten den Sand': 'Les racines retiennent le sable',
    'ZUM DOSSIER': 'VERS LE DOSSIER',
    'Zerstörung von Mangroven und Dünen = Ursache der Erosion': "Destruction des mangroves et des dunes = cause d'érosion",
    'Zyklone': 'Cyclones', 'auf 150 m Länge': 'sur 150 m de long', 'begrenzen die Erosion': "limitent l'érosion",
    'bepflanzte Dünen': 'Dunes replantées', 'ca. 5 Mrd. Rupien': 'env. 5 Mds de roupies',
    'der Küste: offiziell öffentliche Strände': 'du littoral : plages officiellement publiques',
    'empfohlen: bis zu 100 m': "recommandé : jusqu'à 100 m", 'französisches Geologisches Institut': 'bureau géologique français',
    'gebleichtes Riff': 'Récif blanchi', 'geht weiter zurück': 'continue de reculer', 'geschützt': 'protégé',
    'heute': "aujourd'hui", 'heute: 30 m': "aujourd'hui : 30 m", 'hohe Wellen': 'vagues hautes',
    'immer in Bewegung': 'toujours en mouvement', 'mehr Energie an der Küste': "plus d'énergie sur la côte",
    'meist Hotels': 'surtout des hôtels', 'nach etwa 10 Monaten': 'après environ 10 mois',
    'nationaler Verhaltenskodex für Strände': 'code de conduite national pour les plages',
    'natürlicher Küstenschutz': 'protection naturelle de la côte', 'neuer Kanal': 'nouveau canal',
    'nächster Abschnitt: Erosion': 'tronçon voisin : érosion', 'oft: Schutzbauten': 'souvent : ouvrages de protection',
    'ohne Genehmigung gegraben': 'creusé sans autorisation', 'rund 19.000': 'environ 19 000',
    'schwächere Wellen': 'vagues plus faibles', 'schützen': 'protéger', 'schützen sandige Strände': 'protègent les plages de sable',
    'seit etwa 30 Jahren': 'depuis environ 30 ans', 'trotz Eingriffen': 'malgré les interventions',
    'von Erosion betroffene Küste': "côte touchée par l'érosion", 'wollen schnell handeln': 'veulent agir vite',
    'zahlte 1 Million Euro': "a versé 1 million d'euros", 'zentrale Koordinierungsstelle': 'organe central de coordination',
    'zurückweichen': 'reculer', 'über 32 km': 'plus de 32 km', 'über 37 km': 'plus de 37 km', 'über 4.000': 'plus de 4 000',
}

UI: dict[str, dict[str, str]] = {'en': UI_EN, 'fr': UI_FR}

QUELLEN = [
    ('Defimedia – Érosion : jusqu\'où retenir la mer ? (23.8.2026)',
     'https://defimedia.info/erosion-jusquou-retenir-la-mer'),
    ("L'Express/allAfrica – Un littoral qui recule, un pays face à ses choix (25.4.2026)",
     'https://fr.allafrica.com/stories/202604250220.html'),
    ("L'Express/allAfrica – Tamarin : comment la nature change la plage (6.5.2026)",
     'https://fr.allafrica.com/stories/202605060648.html'),
    ("L'Express/allAfrica – Des solutions pour renforcer la résilience des zones côtières (5.7.2026)",
     'https://fr.allafrica.com/stories/202607060577.html'),
    ("AFD – Financer l'étude du littoral de Maurice et de Rodrigues",
     'https://www.afd.fr/fr/carte-des-projets/financer-letude-du-littoral-de-maurice-et-de-rodrigues'),
    ('Foto: Flic-en-Flac beach, Benoît Prieur (CC0)',
     'https://commons.wikimedia.org/wiki/File:Flic-en-Flac_beach,_March_2020_(4).jpg'),
]

VORSCHAU_FOTO = Path(__file__).resolve().parent / 'kuestenerosion-foto.jpg'  # Flic-en-Flac, Benoît Prieur, CC0
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Verschwindet', "Mauritius'", 'Traumküste?'],
           'zahl': '32–37 km', 'zahl_text': 'Küste betroffen', 'stand': 'STAND: DEZ. 2026',
           'foto': 'Foto: Benoît Prieur, CC0'},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ["Is Mauritius's", 'dream coast', 'disappearing?'],
           'zahl': '32–37 km', 'zahl_text': 'coast affected', 'stand': 'AS OF DEC 2026',
           'foto': 'Photo: Benoît Prieur, CC0'},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Maurice', 'perd-elle ses', 'plages ?'],
           'zahl': '32–37 km', 'zahl_text': 'de côte touchés', 'stand': 'SITUATION : DÉC. 2026',
           'foto': 'Photo : Benoît Prieur, CC0'},
}
FOTO_SEITE = 'https://commons.wikimedia.org/wiki/File:Flic-en-Flac_beach,_March_2020_(4).jpg'
YOUTUBE = {
    'de': {
        'datei': 'lernvideo-kuestenerosion',
        'titel': "Verschwindet Mauritius' Traumküste? Erosion der Strände (Dez. 2026) | Gazet Morisyen erklärt",
        'text': ('Je nach Bericht sind mehr als 32 bis mehr als 37 Kilometer der Küste von Mauritius von Erosion '
                 'betroffen. Wir erklären, warum Strände verschwinden, welche Rolle Korallenriffe, Mangroven und '
                 'Seegras spielen, wie Bebauung und Schutzmauern die Küste verändern, was die Studie MauRisCot '
                 'für 2050 und 2100 berechnet, wer beteiligt ist und welche Interessen im Spiel sind, und ob sich '
                 'Strände künstlich retten lassen.\n\n'
                 'Stand: Anfang Dezember 2026. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': 'Foto Vorschaubild: Benoît Prieur, CC0 (Wikimedia Commons)',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Küstenerosion', 'Strände', 'Korallenriffe', 'Mangroven', 'Meeresspiegel',
                 'Klimawandel', 'Tourismus', 'Erklärvideo', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': 'lernvideo-kuestenerosion-en',
        'titel': "Is Mauritius's dream coast disappearing? Beach erosion (Dec 2026) | Gazet Morisyen explains",
        'text': ('Depending on the report, more than 32 to more than 37 kilometres of the Mauritian coast are '
                 'affected by erosion. We explain why beaches disappear, the role of coral reefs, mangroves and '
                 'seagrass, how buildings and sea walls change the coast, what the MauRisCot study calculates for '
                 '2050 and 2100, who is involved and which interests are at stake, and whether beaches can be '
                 'saved artificially.\n\n'
                 'As of early December 2026. All figures, sources and latest news in our explainer:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': 'Thumbnail photo: Benoît Prieur, CC0 (Wikimedia Commons)',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'coastal erosion', 'beaches', 'coral reefs', 'mangroves', 'sea level rise',
                 'climate change', 'tourism', 'explainer', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': 'lernvideo-kuestenerosion-fr',
        'titel': "La côte de Maurice disparaît-elle ? L'érosion des plages (déc. 2026) | Gazet Morisyen explique",
        'text': ("Selon les rapports, plus de 32 à plus de 37 kilomètres du littoral mauricien sont touchés par "
                 "l'érosion. Nous expliquons pourquoi les plages disparaissent, le rôle des récifs coralliens, des "
                 "mangroves et des herbiers marins, comment les constructions et les murs de protection modifient "
                 "la côte, ce que l'étude MauRisCot calcule pour 2050 et 2100, qui est concerné et quels intérêts "
                 "s'opposent, et si l'on peut sauver les plages artificiellement.\n\n"
                 'Situation début décembre 2026. Chiffres, sources et dernières informations dans notre dossier :\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': 'Photo de la vignette : Benoît Prieur, CC0 (Wikimedia Commons)',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'érosion côtière', 'plages', 'récifs coralliens', 'mangroves', 'montée du niveau de la mer',
                 'changement climatique', 'tourisme', 'explication', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
