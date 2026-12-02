"""
Lernvideo „Warum wird der Strom auf Mauritius knapp?“ (Dossier energie-ceb): Szenen, Texte je Sprache,
Vorschaubild-Texte und YouTube-Metadaten. Gebaut mit dem Baukasten lernvideo.py.

Zusätzlich zum Dossier (Stand 2.12.2026) erklärt das Video, wie der Strom erzeugt wird, und gibt einen Ausblick auf den
Ausbau der Erneuerbaren. Diese Angaben stammen aus der CEB-Produktionsübersicht, von der EDB und von L'Express;
sie stehen im Dossier erst nach Freigabe (siehe QUELLEN_NEU).
"""

from __future__ import annotations

import datetime as dt
import math
from pathlib import Path

import cairo
from PIL import Image, ImageDraw

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import (B, GRAU, H, HELL, L, NAVY, ROT, Szene, T, WASSER, WEISS, glatt, leinwand, phase, qr_bild,
                       runde_box, text, ueberschrift, zahl_de, zu_pil)

STAMM = 'lernvideo-strom'  # Dateinamen: lernvideo-strom.mp4, lernvideo-strom-en.mp4, …
STAND_DATUM = dt.date(2026, 12, 2)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/energie-ceb'

STAND = {'de': 'Stand: 2. Dezember 2026', 'en': 'As of 2 December 2026', 'fr': 'Situation au 2 décembre 2026'}


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    """Platzhalter, bis die Animationen nach der Freigabe des Tons gebaut werden."""
    fl, _c = leinwand()
    return zu_pil(fl)


# ----------------------------------------------------------------- Farben und Zeichenhilfen

GELB = (1.0, 0.78, 0.24)
GELB_PIL = (255, 200, 60)
ROT_PIL = (255, 120, 128)
MINT_PIL = (140, 235, 190)
KOHLE = (0.33, 0.38, 0.47)


def passend(bild: Image.Image, xy, inhalt: str, max_breite: float, groesse: int, farbe=es.WEISS, anker: str = 'ma',
            deckkraft: float = 1.0, schrift=None) -> None:
    """Titelschrift; wird verkleinert, bis der Text in max_breite passt (verhindert Überlaufen, vor allem EN/FR)."""
    d = ImageDraw.Draw(bild)
    schrift = schrift or es.titel_schrift
    while groesse > 22 and d.textlength(inhalt, font=schrift(groesse)) > max_breite:
        groesse -= 2
    text(bild, xy, inhalt, schrift(groesse), farbe, anker, deckkraft)


def absatz(bild: Image.Image, xm: float, y: float, inhalt: str, breite: float, groesse: int = 34, farbe=es.HELLBLAU,
           a: float = 1.0, zeile: int = 46) -> int:
    """Zentrierter, umbrochener Text; gibt die Zeilenzahl zurück."""
    d = ImageDraw.Draw(bild)
    zeilen = es.umbrechen(d, inhalt, es.text_schrift(groesse), breite)
    for k, zl in enumerate(zeilen):
        text(bild, (xm, y + k * zeile), zl, es.text_schrift(groesse), farbe, 'ma', a)
    return len(zeilen)


def kasten(c: cairo.Context, x: float, y: float, b: float, h: float, a: float, akzent=None) -> None:
    if a <= 0:
        return
    c.set_source_rgba(1, 1, 1, 0.1 * a)
    runde_box(c, x, y, b, h, 20)
    c.fill()
    if akzent:
        c.set_source_rgba(*akzent, a)
        runde_box(c, x, y, b, 12, 6)
        c.fill()


def haken(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=WASSER) -> None:
    c.set_source_rgba(*farbe, a)
    c.set_line_width(g * 0.16)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x - g * 0.5, y)
    c.line_to(x - g * 0.12, y + g * 0.38)
    c.line_to(x + g * 0.55, y - g * 0.42)
    c.stroke()


def kreuz(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=ROT) -> None:
    c.set_source_rgba(*farbe, a)
    c.set_line_width(g * 0.2)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):
        c.move_to(x - g * 0.5, y - g * 0.5 * sx)
        c.line_to(x + g * 0.5, y + g * 0.5 * sx)
        c.stroke()


def ampel(c: cairo.Context, x: float, y: float, h: float, hell: dict[str, float], a: float = 1.0) -> None:
    """Ampel mit drei Lampen; hell = {'rot': 0..1, 'gelb': 0..1, 'gruen': 0..1}."""
    b = h * 0.42
    c.set_source_rgba(1, 1, 1, 0.12 * a)
    runde_box(c, x - b / 2, y, b, h, b * 0.3)
    c.fill()
    c.set_source_rgba(*HELL, 0.55 * a)
    c.set_line_width(4)
    runde_box(c, x - b / 2, y, b, h, b * 0.3)
    c.stroke()
    r = b * 0.34
    for i, (name, farbe) in enumerate((('rot', ROT), ('gelb', GELB), ('gruen', WASSER))):
        cy = y + h * (0.19 + i * 0.31)
        w = hell.get(name, 0)
        c.set_source_rgba(*farbe, (0.16 + 0.84 * w) * a)
        c.arc(x, cy, r, 0, 2 * math.pi)
        c.fill()
        if w > 0.05:
            glow = cairo.RadialGradient(x, cy, r, x, cy, r * 2.1)
            glow.add_color_stop_rgba(0, *farbe, 0.45 * w * a)
            glow.add_color_stop_rgba(1, *farbe, 0)
            c.set_source(glow)
            c.arc(x, cy, r * 2.1, 0, 2 * math.pi)
            c.fill()


def kraftwerk(c: cairo.Context, x: float, y: float, g: float, a: float, t: float = 0.0, rauch: bool = True,
              farbe=WEISS) -> None:
    """Wärmekraftwerk (Halle + zwei Schlote), (x, y) = Mitte der Grundlinie, g = Breite."""
    c.set_source_rgba(*farbe, a)
    c.set_line_width(max(4, g * 0.04))
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.rectangle(x - g * 0.5, y - g * 0.34, g * 0.62, g * 0.34)
    c.stroke()
    for dx in (0.28, 0.46):
        c.move_to(x + g * (dx - 0.06), y)
        c.line_to(x + g * (dx - 0.04), y - g * 0.75)
        c.line_to(x + g * (dx + 0.04), y - g * 0.75)
        c.line_to(x + g * (dx + 0.06), y)
        c.stroke()
    for i in range(3):
        c.rectangle(x - g * 0.42 + i * g * 0.17, y - g * 0.22, g * 0.09, g * 0.12)
        c.fill()
    if rauch:
        for dx in (0.28, 0.46):
            for k in range(3):
                u = (t * 0.5 + k / 3 + dx) % 1
                c.set_source_rgba(*HELL, a * 0.5 * (1 - u))
                c.arc(x + g * dx + u * g * 0.1, y - g * 0.78 - u * g * 0.45, g * (0.04 + 0.06 * u), 0, 2 * math.pi)
                c.fill()


def solarpanel(c: cairo.Context, x: float, y: float, g: float, a: float) -> None:
    c.set_source_rgba(*WASSER, a)
    c.set_line_width(max(3, g * 0.035))
    c.move_to(x - g * 0.45, y)
    c.line_to(x - g * 0.25, y - g * 0.45)
    c.line_to(x + g * 0.5, y - g * 0.45)
    c.line_to(x + g * 0.3, y)
    c.close_path()
    c.stroke()
    for i in (1, 2):
        c.move_to(x - g * 0.45 + i * g * 0.25, y)
        c.line_to(x - g * 0.25 + i * g * 0.25, y - g * 0.45)
        c.stroke()
    c.move_to(x - g * 0.35, y - g * 0.22)
    c.line_to(x + g * 0.4, y - g * 0.22)
    c.stroke()
    c.move_to(x - g * 0.07, y)
    c.line_to(x - g * 0.07, y + g * 0.2)
    c.stroke()


def windrad(c: cairo.Context, x: float, y: float, g: float, a: float, t: float, farbe=WASSER) -> None:
    c.set_source_rgba(*farbe, a)
    c.set_line_width(max(3, g * 0.045))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    nabe = (x, y - g * 0.6)
    c.move_to(x, y)
    c.line_to(*nabe)
    c.stroke()
    for k in range(3):
        w = t * 1.6 + k * 2 * math.pi / 3
        c.move_to(*nabe)
        c.line_to(nabe[0] + math.sin(w) * g * 0.55, nabe[1] - math.cos(w) * g * 0.55)
        c.stroke()
    c.arc(*nabe, g * 0.05, 0, 2 * math.pi)
    c.fill()


def batterie(c: cairo.Context, x: float, y: float, g: float, a: float, fuell: float = 1.0, farbe=WASSER) -> None:
    c.set_source_rgba(*farbe, a)
    c.set_line_width(max(4, g * 0.05))
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    runde_box(c, x - g * 0.4, y - g * 0.4, g * 0.8, g * 0.8, g * 0.08)
    c.stroke()
    c.rectangle(x - g * 0.12, y - g * 0.5, g * 0.24, g * 0.1)
    c.fill()
    for i in range(3):
        if fuell > i / 3 + 0.05:
            runde_box(c, x - g * 0.3, y + g * 0.3 - (i + 1) * g * 0.23, g * 0.6, g * 0.18, g * 0.03)
            c.fill()


def klima(c: cairo.Context, x: float, y: float, g: float, a: float, t: float = 0.0) -> None:
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(max(4, g * 0.05))
    runde_box(c, x - g * 0.5, y - g * 0.2, g, g * 0.38, g * 0.08)
    c.stroke()
    c.move_to(x - g * 0.38, y + g * 0.08)
    c.line_to(x + g * 0.38, y + g * 0.08)
    c.stroke()
    c.set_source_rgba(*HELL, a * 0.8)
    for k in range(3):
        u = (t * 0.6 + k / 3) % 1
        c.move_to(x - g * 0.3 + k * g * 0.3, y + g * 0.25 + u * g * 0.3)
        c.line_to(x - g * 0.3 + k * g * 0.3, y + g * 0.3 + u * g * 0.3 + g * 0.1)
        c.stroke()


def kohlehaufen(c: cairo.Context, x: float, y: float, g: float, a: float) -> None:
    c.set_line_width(max(3, g * 0.03))
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for dx, dy, r in ((-0.28, 0, 0.2), (0.0, -0.02, 0.24), (0.28, 0, 0.2), (-0.12, -0.2, 0.18), (0.14, -0.22, 0.18)):
        pts = [(x + g * (dx + r * math.cos(w + dx * 3)), y + g * (dy - 0.1 + r * 0.8 * math.sin(w + dx * 3)))
               for w in [i * math.pi / 3 for i in range(6)]]
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
        c.set_source_rgba(*KOHLE, a)
        c.fill_preserve()
        c.set_source_rgba(*HELL, a * 0.8)
        c.stroke()


def zuckerrohr(c: cairo.Context, x: float, y: float, g: float, a: float) -> None:
    c.set_source_rgba(*MINT_RGB, a)
    c.set_line_width(max(4, g * 0.05))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, dx in enumerate((-0.22, 0.0, 0.22)):
        c.move_to(x + g * dx, y)
        c.line_to(x + g * dx * 1.2, y - g * 0.8)
        c.stroke()
        for j in (0.2, 0.42, 0.64):
            c.move_to(x + g * (dx * (1 + j * 0.2) - 0.04), y - g * j)
            c.line_to(x + g * (dx * (1 + j * 0.2) + 0.04), y - g * j)
            c.stroke()
        c.move_to(x + g * dx * 1.2, y - g * 0.8)
        c.curve_to(x + g * (dx * 1.2 + 0.15), y - g * 0.95, x + g * (dx * 1.2 + 0.28), y - g * 0.9,
                   x + g * (dx * 1.2 + 0.3), y - g * 0.78)
        c.stroke()


MINT_RGB = WASSER


def tropfen_oel(c: cairo.Context, x: float, y: float, g: float, a: float) -> None:
    lv.tropfen(c, x, y, g * 0.28)
    c.set_source_rgba(*KOHLE, a)
    c.fill_preserve()
    c.set_source_rgba(*HELL, a)
    c.set_line_width(max(3, g * 0.035))
    c.stroke()


def zaehler(c: cairo.Context, x: float, y: float, g: float, a: float, t: float = 0.0) -> None:
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(max(4, g * 0.05))
    runde_box(c, x - g * 0.38, y - g * 0.45, g * 0.76, g * 0.9, g * 0.1)
    c.stroke()
    c.arc(x, y - g * 0.12, g * 0.24, 0, 2 * math.pi)
    c.stroke()
    w = -0.6 + 0.25 * math.sin(t * 2)
    c.move_to(x, y - g * 0.12)
    c.line_to(x + math.sin(w) * g * 0.2, y - g * 0.12 - math.cos(w) * g * 0.2)
    c.stroke()
    c.rectangle(x - g * 0.22, y + g * 0.22, g * 0.44, g * 0.1)
    c.fill()


def stern_blitz(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=GELB) -> None:
    c.set_source_rgba(*farbe, a)
    c.move_to(x + g * 0.1, y - g * 0.5)
    c.line_to(x - g * 0.3, y + g * 0.08)
    c.line_to(x - g * 0.02, y + g * 0.08)
    c.line_to(x - g * 0.1, y + g * 0.5)
    c.line_to(x + g * 0.3, y - g * 0.1)
    c.line_to(x + g * 0.02, y - g * 0.1)
    c.close_path()
    c.fill()


def etikett(bild: Image.Image, xy, inhalt: str, groesse: int = 28, farbe=es.HELLBLAU, a: float = 1.0,
            anker: str = 'ma') -> None:
    text(bild, xy, L(inhalt), es.mono(groesse, True), farbe, anker, a)


def saeulen(c: cairo.Context, werte: list[tuple[str, float, bool]], starts: list[float], t: float, maximum: float,
            x0: float = 420, x1: float = 1500, basis: float = 780, hoehe: float = 470,
            ) -> list[tuple[float, float, float]]:
    """Senkrechte Balken mit eigenen Einsatzzeiten; (x-Mitte, y-Oberkante, Fortschritt) je Balken."""
    n = len(werte)
    breite = min(220, (x1 - x0) / n * 0.55)
    schritt = (x1 - x0) / n
    c.set_source_rgba(1, 1, 1, 0.6)
    c.set_line_width(3)
    c.move_to(x0 - 30, basis)
    c.line_to(x1 + 30, basis)
    c.stroke()
    lage = []
    for i, (_, wert, hervor) in enumerate(werte):
        p = phase(t, starts[i], 0.9)
        xm = x0 + schritt * (i + 0.5)
        h = hoehe * wert / maximum * p
        c.set_source_rgba(*(ROT if hervor else WASSER), 0.95 if p > 0 else 0)
        runde_box(c, xm - breite / 2, basis - h, breite, h + 0.01, 10)
        c.fill()
        c.rectangle(xm - breite / 2, basis - min(h, 10), breite, min(h, 10))
        c.fill()
        lage.append((xm, basis - h, p))
    return lage


def zwei_karten(t: float, s: Szene, titel: str, eintraege: list[tuple[str, str]], starts: list[float],
                titel_start: float = 0.4) -> Image.Image:
    fl, c = leinwand()
    b, abstand = 780, 70
    x0 = (B - (2 * b + abstand)) / 2
    for i in range(2):
        kasten(c, x0 + i * (b + abstand), 300, b, 380, phase(t, starts[i] - 0.2, 0.5), WASSER if i == 0 else GELB)
    bild = zu_pil(fl)
    passend(bild, (B / 2, 150), L(titel), 1700, 64, deckkraft=phase(t, titel_start, 0.5))
    for i, (kopf, zeile) in enumerate(eintraege):
        p = phase(t, starts[i] - 0.2, 0.5)
        x = x0 + i * (b + abstand) + b / 2
        passend(bild, (x, 350), L(kopf), b - 60, 46, deckkraft=p)
        absatz(bild, x, 450, L(zeile), b - 100, 38, es.HELLBLAU, p, 52)
    return bild


# ----------------------------------------------------------------- Szene 1: gelbe Alarmstufe

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    auf = phase(t, T(s, 3.4), 0.7)  # „stellt“
    x0, y0, h = 190, 330, 400
    punkt = lv.insel_pfad(c, x0, y0, h)
    c.set_source_rgba(1, 1, 1, 0.12 * auf)
    c.fill_preserve()
    c.set_source_rgba(*HELL, 0.5 * auf)
    c.set_line_width(3)
    c.stroke()
    c.new_path()
    for dx, dy in ((200, 150), (330, 230), (250, 290)):  # Knoten des Netzes
        p = phase(t, T(s, 4.1), 0.8)
        c.set_source_rgba(*GELB, 0.9 * p * (0.7 + 0.3 * math.sin(t * 3 + dx)))
        c.arc(x0 + dx, y0 + dy, 11, 0, 2 * math.pi)
        c.fill()
    gelb = phase(t, T(s, 7.7), 0.5)
    ampel(c, 1130, 280, 560, {'gelb': gelb * (0.85 + 0.15 * math.sin(t * 4))}, auf)
    haken_a = phase(t, T(s, 9.9), 0.5)
    haken(c, 560, 900, 56, haken_a)
    bild = zu_pil(fl)
    etikett(bild, (x0 + 330, y0 + h + 60), 'STROMNETZ MAURITIUS', 28, es.HELLBLAU, phase(t, T(s, 6.0), 0.5))
    text(bild, (1130, 250), 'CEB', es.titel_schrift(70), es.WEISS, 'ms', phase(t, T(s, 5.1), 0.5))
    text(bild, (1400, 450), L('GELBE'), es.titel_schrift(64), GELB_PIL, 'la', gelb)
    text(bild, (1400, 525), L('ALARMSTUFE'), es.titel_schrift(64), GELB_PIL, 'la', gelb)
    etikett(bild, (190, 190), '2. DEZEMBER 2026', 38, es.WEISS, phase(t, T(s, 0.8), 0.6), 'la')
    text(bild, (620, 900), L('Abschaltungen: bisher keine'), es.titel_schrift(52), MINT_PIL, 'lm', haken_a)
    return bild


# ----------------------------------------------------------------- Szene 2: zwei Fragen

def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    b, abstand = 780, 70
    x0 = (B - (2 * b + abstand)) / 2
    p1, p2 = phase(t, T(s, 0.4), 0.5), phase(t, T(s, 3.9), 0.5)
    kasten(c, x0, 300, b, 470, p1, ROT)
    kasten(c, x0 + b + abstand, 300, b, 470, p2, WASSER)
    klima(c, x0 + b / 2, 690, 220, p1, t)
    kraftwerk(c, x0 + b + abstand + b / 2 - 40, 740, 300, p2, t)
    bild = zu_pil(fl)
    passend(bild, (x0 + b / 2, 380), L('Warum wird der Strom knapp?'), b - 70, 46, deckkraft=phase(t, T(s, 0.5), 0.5))
    passend(bild, (x0 + b + abstand + b / 2, 380), L('Woher kommt er überhaupt?'), b - 70, 46,
            deckkraft=phase(t, T(s, 4.0), 0.5))
    text(bild, (x0 + b / 2, 440), '?', es.titel_schrift(150), ROT_PIL, 'ma', p1 * 0.9)
    text(bild, (x0 + b + abstand + b / 2 + 200, 440), '?', es.titel_schrift(150), MINT_PIL, 'ma', p2 * 0.9)
    etikett(bild, (B / 2, 905), 'STAND: ANFANG DEZEMBER 2026', 30, es.HELLBLAU, phase(t, T(s, 6.3), 0.6))
    return bild


# ----------------------------------------------------------------- Szene 3: Inselnetz

def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, y0, h = 720, 440, 380
    auf = phase(t, T(s, 0.5), 0.8)
    lv.insel_pfad(c, x0, y0, h)
    c.set_source_rgba(1, 1, 1, 0.12 * auf)
    c.fill_preserve()
    c.set_source_rgba(*HELL, 0.55 * auf)
    c.set_line_width(3)
    c.stroke()
    c.new_path()
    kab = phase(t, T(s, 2.8), 0.9)  # „Verbindung“
    for xa, xb, sg in ((700, 300, -1), (1220, 1620, 1)):  # Kabel zu den Nachbarn: gestrichelt und durchkreuzt
        c.set_source_rgba(*HELL, 0.7 * kab)
        c.set_line_width(5)
        c.set_dash([16, 12])
        c.move_to(xa, 680)
        c.line_to(xa + (xb - xa) * kab, 680)
        c.stroke()
        c.set_dash([])
        kreuz(c, (xa + xb) / 2, 680, 56, phase(t, T(s, 3.4), 0.5))
        c.set_source_rgba(*HELL, 0.6 * kab)
        c.arc(xb, 680, 20, 0, 2 * math.pi)
        c.fill()
    for i, (dx, dy) in enumerate(((90, 300), (170, 350), (250, 270))):  # eigene Kraftwerke
        kraftwerk(c, x0 + dx, y0 + dy, 80, phase(t, T(s, 7.2 + i * 0.25), 0.5), t)
    sp = phase(t, T(s, 5.8), 0.7)  # Lastspitze
    if sp > 0:
        c.set_source_rgba(*ROT, 0.95 * sp)
        c.set_line_width(7)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        pts = [(800, 400), (880, 400), (920, 270 + 130 * (1 - sp)), (960, 400), (1040, 400), (1120, 400)]
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.stroke()
    bild = zu_pil(fl)
    etikett(bild, (B / 2, 190), 'INSELNETZ', 34, es.HELLBLAU, phase(t, T(s, 2.0), 0.5))
    etikett(bild, (480, 740), 'kein Kabel zum Nachbarland', 26, es.HELLBLAU, kab * phase(t, T(s, 3.4), 0.5))
    etikett(bild, (1440, 740), 'kein Kabel zum Nachbarland', 26, es.HELLBLAU, kab * phase(t, T(s, 3.4), 0.5))
    text(bild, (1170, 330), L('Lastspitze'), es.titel_schrift(52), ROT_PIL, 'lm', sp)
    etikett(bild, (B / 2, 900), 'eigene Kraftwerke decken jede Spitze', 30, es.WEISS, phase(t, T(s, 7.4), 0.6))
    return bild


# ----------------------------------------------------------------- Szene 4: CEB selbst und privat

def szene_04(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    cx, cy, r, w = 600, 560, 240, 72
    p_ceb = phase(t, T(s, 6.0), 1.3)
    p_priv = phase(t, T(s, 12.6), 1.3)
    c.set_line_width(w)
    c.set_source_rgba(1, 1, 1, 0.08 * phase(t, T(s, 0.5), 0.5))
    c.arc(cx, cy, r, 0, 2 * math.pi)
    c.stroke()
    a0 = -math.pi / 2
    a1 = a0 + 2 * math.pi * 0.4703 * p_ceb
    if p_ceb > 0:
        c.set_source_rgba(*WASSER, 0.95)
        c.arc(cx, cy, r, a0, a1)
        c.stroke()
    if p_priv > 0:
        c.set_source_rgba(*HELL, 0.9)
        c.arc(cx, cy, r, a0 + 2 * math.pi * 0.4703, a0 + 2 * math.pi * (0.4703 + 0.5297 * p_priv))
        c.stroke()
    kraftwerk(c, 1680, 430, 130, phase(t, T(s, 9.0), 0.5), t, farbe=WASSER)
    bild = zu_pil(fl)
    text(bild, (cx, cy - 20), '3.326', es.titel_schrift(76), es.WEISS, 'mm', phase(t, T(s, 2.6), 0.6))
    text(bild, (cx, cy + 50), 'GWh', es.mono(32, True), es.HELLBLAU, 'mm', phase(t, T(s, 2.6), 0.6))
    passend(bild, (B / 2, 130), L('Woher kommt der Strom?'), 1600, 60, deckkraft=phase(t, T(s, 0.5), 0.5))
    etikett(bild, (cx, 235), 'GESCHÄFTSJAHR BIS 30. JUNI 2024', 28, es.HELLBLAU, phase(t, T(s, 2.6), 0.6))
    ad = phase(t, T(s, 6.4), 0.6)
    text(bild, (1000, 330), '47 %', es.titel_schrift(110), MINT_PIL, 'la', ad)
    text(bild, (1000, 450), L('vom CEB selbst erzeugt'), es.text_schrift(40), es.WEISS, 'la', phase(t, T(s, 7.9), 0.6))
    text(bild, (1000, 510), L('4 Wärmekraftwerke'), es.text_schrift(34), es.HELLBLAU, 'la', phase(t, T(s, 8.9), 0.6))
    text(bild, (1000, 555), L('10 Wasserkraftwerke'), es.text_schrift(34), es.HELLBLAU, 'la', phase(t, T(s, 10.4), 0.6))
    ap = phase(t, T(s, 12.7), 0.6)
    text(bild, (1000, 700), '53 %', es.titel_schrift(110), es.HELLBLAU, 'la', ap)
    text(bild, (1000, 820), L('von privaten Erzeugern gekauft'), es.text_schrift(40), es.WEISS, 'la',
         phase(t, T(s, 14.0), 0.6))
    return bild


# ----------------------------------------------------------------- Szene 5: Brennstoffe

def szene_05(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    xs = (430, 960, 1490)
    b = 440
    starts = (T(s, 2.4), T(s, 3.3), T(s, 7.3))
    for x, st, akzent in zip(xs, starts, (HELL, HELL, WASSER)):
        kasten(c, x - b / 2, 260, b, 400, phase(t, st - 0.2, 0.5), akzent)
    tropfen_oel(c, xs[0], 420, 200, phase(t, starts[0], 0.5))
    kohlehaufen(c, xs[1], 450, 250, phase(t, starts[1], 0.5))
    zuckerrohr(c, xs[2], 480, 240, phase(t, starts[2], 0.5))
    klammer = phase(t, T(s, 0.8), 0.7)  # „Großteil“
    if klammer > 0:
        c.set_source_rgba(*GELB, 0.9 * klammer)
        c.set_line_width(6)
        c.move_to(xs[0] - b / 2, 235)
        c.line_to(xs[1] + b / 2 * klammer, 235)
        c.stroke()
    pf = phase(t, T(s, 5.4), 0.8)  # Pfeile zum Kraftwerk
    if pf > 0:
        c.set_source_rgba(*HELL, 0.6 * pf)
        c.set_line_width(5)
        for x in xs:
            c.move_to(x, 740)
            c.line_to(x + (960 - x) * 0.7, 740 + 90 * pf)
            c.stroke()
        kraftwerk(c, 960, 985, 190, pf, t)
    bild = zu_pil(fl)
    text(bild, (xs[0] / 2 + xs[1] / 2, 188), L('Den Großteil des Stroms'), es.mono(30, True), GELB_PIL, 'ma', klammer)
    for x, st, name in zip(xs, starts, ('Schweröl', 'Kohle', 'Bagasse')):
        passend(bild, (x, 540), L(name), b - 50, 54, deckkraft=phase(t, st, 0.5))
    etikett(bild, (xs[2], 615), 'Rückstand des Zuckerrohrs', 24, es.HELLBLAU, phase(t, T(s, 8.7), 0.5))
    etikett(bild, (xs[2], 695), 'private Kraftwerke · Erntezeit', 24, MINT_PIL, phase(t, T(s, 6.2), 0.5))
    etikett(bild, (xs[1], 695), 'auch private Kraftwerke, sonst', 24, es.HELLBLAU, phase(t, T(s, 11.2), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 6: Erneuerbare heute

def szene_06(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, maxb = 220, 520
    zeilen = (('Bagasse', 9, 3.1, 420), ('Wasserkraft', 4, 4.9, 640))
    for name, v, st, y in zeilen:
        p = phase(t, T(s, st), 0.9)
        c.set_source_rgba(*WASSER, 0.95 * (p > 0))
        runde_box(c, x0, y, maxb * v / 9 * p + 0.01, 84, 12)
        c.fill()
    zuckerrohr(c, 110, 450, 110, phase(t, T(s, 3.1), 0.5))
    lv.damm(c, 90, 690, phase(t, T(s, 4.9), 0.5))
    kasten(c, 1050, 290, 720, 620, phase(t, T(s, 7.4), 0.5), WASSER)
    solarpanel(c, 1250, 690, 210, phase(t, T(s, 7.7), 0.5))
    windrad(c, 1570, 700, 230, phase(t, T(s, 8.2), 0.5), t)
    bild = zu_pil(fl)
    etikett(bild, (x0, 290), 'ANTEIL AM STROM, LAUT CEB', 26, es.HELLBLAU, phase(t, T(s, 0.5), 0.6), 'la')
    for name, v, st, y in zeilen:
        p = phase(t, T(s, st), 0.9)
        text(bild, (x0, y - 8), L(name), es.titel_schrift(40), es.WEISS, 'ld', min(1, p * 2))
        text(bild, (x0 + maxb * v / 9 * p + 24, y + 42), f'{v} %' if lv.SPRACHE != 'en' else f'{v}%',
             es.titel_schrift(58), MINT_PIL, 'lm', min(1, p * 2))
    text(bild, (1410, 340), L('Solar + Wind'), es.titel_schrift(46), es.WEISS, 'ma', phase(t, T(s, 7.7), 0.5))
    text(bild, (1410, 770), L('über 120 MW'), es.titel_schrift(72), MINT_PIL, 'ma', phase(t, T(s, 9.4), 0.6))
    etikett(bild, (1410, 860), 'installiert (EDB)', 24, es.HELLBLAU, phase(t, T(s, 10.7), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 7: installierte und verfügbare Leistung

def szene_07(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, x1 = 260, 1660
    laenge = x1 - x0
    p1 = phase(t, T(s, 4.6), 1.4)
    c.set_source_rgba(*WASSER, 0.95 * (p1 > 0))
    runde_box(c, x0, 300, laenge * p1 + 0.01, 120, 14)
    c.fill()
    p2 = phase(t, T(s, 8.2), 0.9)
    if p2 > 0:  # am Abend verfügbar: Stück für Stück weniger (schematisch)
        weg1, weg2 = phase(t, T(s, 11.5), 0.6), phase(t, T(s, 12.1), 0.6)
        c.set_source_rgba(*HELL, 0.9 * p2)
        runde_box(c, x0, 600, laenge * p2 * 0.74 + 0.01, 120, 14)
        c.fill()
        for k, (st, wk, farbe) in enumerate(((0.74, weg1, GELB), (0.88, weg2, ROT))):
            if wk > 0:
                c.set_source_rgba(*farbe, 0.85 * wk)
                c.set_dash([14, 10])
                c.set_line_width(5)
                runde_box(c, x0 + laenge * st - (0.14 if k else 0.0) * laenge * 0 + (0.0), 600,
                          laenge * (0.14 if k == 0 else 0.12), 120, 14)
                c.stroke()
                c.set_dash([])
    bild = zu_pil(fl)
    text(bild, (x0, 250), L('installiert (Mitte 2024)'), es.mono(30, True), es.HELLBLAU, 'la', phase(t, T(s, 2.2), 0.5))
    text(bild, (x0 + 40, 360), '882 MW', es.titel_schrift(84), NAVY_TEXT, 'lm', p1)
    text(bild, (x0, 550), L('am Abend verfügbar'), es.mono(30, True), es.HELLBLAU, 'la', phase(t, T(s, 7.8), 0.5))
    text(bild, (x0 + 40, 660), L('weniger'), es.titel_schrift(60), NAVY_TEXT, 'lm', p2)
    text(bild, (x0 + laenge * 0.805, 770), L('Wartung'), es.mono(28, True), GELB_PIL, 'ma', phase(t, T(s, 11.5), 0.5))
    text(bild, (x0 + laenge * 0.94, 770), L('Ausfall'), es.mono(28, True), ROT_PIL, 'ma', phase(t, T(s, 12.1), 0.5))
    etikett(bild, (B / 2, 900), 'schematisch, ohne Zahlenangabe', 24, es.HELLBLAU, phase(t, T(s, 8.2), 0.6))
    return bild


NAVY_TEXT = (13, 32, 62)


# ----------------------------------------------------------------- Szene 8: Bedarf, Leistung, Reserve

def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('Spitzenbedarf', 600, False), ('Verfügbare Leistung', 610, False), ('Reserve', 10, True)]
    starts = [T(s, 6.4), T(s, 2.6), T(s, 9.4)]
    lage = saeulen(c, werte, starts, t, 650)
    bild = zu_pil(fl)
    ueberschrift(bild, L('Stromnetz im Sommer'), t, 150)
    for (label, wert, hervor), (xm, y, p) in zip(werte, lage):
        if p <= 0:
            continue
        text(bild, (xm, y - 74), f'{zahl_de(wert * p, 0)} MW', es.titel_schrift(56),
             (255, 120, 128) if hervor else es.WEISS, 'ma', min(1.0, p * 2))
        passend(bild, (xm, 802), L(label), 330, 28, es.HELLBLAU, 'ma', min(1.0, p * 2), schrift=lambda g: es.mono(g, True))
    return bild


# ----------------------------------------------------------------- Szene 9: die Abendspitze

def szene_09(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    xa, xe, basis, hoch = 300, 1620, 800, 430

    def xh(stunde: float) -> float:
        return xa + (stunde - 12) / 12 * (xe - xa)

    def yh(stunde: float) -> float:
        return basis - hoch * (0.28 + 0.1 * math.sin((stunde - 12) / 3) + 0.62 * math.exp(-((stunde - 19.6) / 1.5) ** 2))

    c.set_source_rgba(1, 1, 1, 0.55)
    c.set_line_width(3)
    c.move_to(xa - 20, basis)
    c.line_to(xe + 20, basis)
    c.stroke()
    band = phase(t, T(s, 8.7), 0.8)
    if band > 0:
        c.set_source_rgba(*WASSER, 0.2 * band)
        c.rectangle(xh(18), 330, xh(21) - xh(18), basis - 330)
        c.fill()
    prog = phase(t, T(s, 0.6), 3.6)
    stunde_bis = 12 + 12 * prog
    c.set_source_rgba(*ROT, 0.95)
    c.set_line_width(8)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    n = 200
    for i in range(n + 1):
        h_ = 12 + 12 * i / n
        if h_ > stunde_bis:
            break
        (c.move_to if i == 0 else c.line_to)(xh(h_), yh(h_))
    c.stroke()
    klima(c, xh(16.2), 470, 120, phase(t, T(s, 3.5), 0.5), t)
    bild = zu_pil(fl)
    passend(bild, (B / 2, 150), L('Stromverbrauch im Tagesverlauf'), 1600, 60, deckkraft=phase(t, T(s, 0.3), 0.5))
    for stunde in (12, 18, 21, 24):
        text(bild, (xh(stunde), basis + 20), f'{stunde} {L("Uhr")}', es.mono(26, True), es.HELLBLAU, 'ma', 1.0)
    text(bild, (xh(21) + 40, yh(19.6) + 10), L('Spitze'), es.titel_schrift(50), ROT_PIL, 'lm', phase(t, T(s, 1.0), 0.5))
    text(bild, ((xh(18) + xh(21)) / 2, 285), L('18–21 Uhr: Strom sparen'), es.mono(28, True), MINT_PIL, 'ma', band)
    etikett(bild, (B / 2, 905), 'schematisch, nicht gemessen', 24, es.HELLBLAU, phase(t, T(s, 0.6), 0.6))
    return bild


# ----------------------------------------------------------------- Szene 10: Bedarf wächst schneller

def szene_10(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, skala = 330, 20.0  # Pixel je MW
    zeilen = (('Zuletzt', 40, 50, ROT, 3.3, 330), ('Üblich pro Jahr', 15, 20, WASSER, 7.2, 580))
    for name, lo, hi, farbe, st, y in zeilen:
        p = phase(t, T(s, st), 0.9)
        c.set_source_rgba(*farbe, 0.95 * (p > 0))
        runde_box(c, x0, y, skala * lo * p + 0.01, 90, 12)
        c.fill()
        c.set_source_rgba(*farbe, 0.5 * p)  # Schwankungsbreite
        c.rectangle(x0 + skala * lo, y, skala * (hi - lo) * p, 90)
        c.fill()
    klima(c, 1590, 800, 170, phase(t, T(s, 11.0), 0.5), t)
    bild = zu_pil(fl)
    passend(bild, (B / 2, 150), L('Zuwachs des Bedarfs gegenüber dem Vorjahr'), 1700, 58,
            deckkraft=phase(t, T(s, 0.5), 0.5))
    for name, lo, hi, farbe, st, y in zeilen:
        p = phase(t, T(s, st), 0.9)
        text(bild, (x0, y - 12), L(name), es.titel_schrift(42), es.WEISS, 'ld', min(1, p * 2))
        text(bild, (x0 + skala * hi * p + 30, y + 46), f'+{lo}–{hi} MW', es.titel_schrift(62),
             ROT_PIL if farbe == ROT else MINT_PIL, 'lm', min(1, p * 2))
    etikett(bild, (x0, 760), 'Als Treiber gelten vor allem Klimaanlagen', 28, es.HELLBLAU, phase(t, T(s, 9.7), 0.6), 'la')
    return bild


# ----------------------------------------------------------------- Szene 11: Ausfälle

def szene_11(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    y = 640
    c.set_source_rgba(*HELL, 0.6 * phase(t, T(s, 1.2), 0.6))
    c.set_line_width(6)
    c.move_to(240, y)
    c.line_to(1680, y)
    c.stroke()
    n1, n2 = 640, 1360
    for x, st in ((n1, 4.4), (n2, 12.2)):
        p = phase(t, T(s, st), 0.5)
        c.set_source_rgba(*GELB, p)
        c.arc(x, y, 18, 0, 2 * math.pi)
        c.fill()
    p1, p2 = phase(t, T(s, 6.1), 0.6), phase(t, T(s, 15.5), 0.6)
    kraftwerk(c, n1, y - 70, 190, phase(t, T(s, 4.4), 0.6), t, rauch=p1 < 0.1)
    kraftwerk(c, n2, y - 70, 190, phase(t, T(s, 12.2), 0.6), t, rauch=p2 < 0.1)
    if p1 > 0:
        kreuz(c, n1 - 36, y - 105, 60, p1)
    if p2 > 0:
        kreuz(c, n2 - 36, y - 105, 60, p2)
    bild = zu_pil(fl)
    passend(bild, (B / 2, 150), L('Große Einheiten fehlten'), 1600, 64, deckkraft=phase(t, T(s, 1.2), 0.5))
    text(bild, (n1, y + 40), L('OKT. 2025'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, T(s, 4.4), 0.5))
    text(bild, (n2, y + 40), L('19. NOV. 2026'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, T(s, 12.2), 0.5))
    text(bild, (n1, y + 100), L('mehrere Motoren fallen aus'), es.text_schrift(34), es.WEISS, 'ma', phase(t, T(s, 6.8), 0.5))
    text(bild, (n1, y + 160), '−55 MW', es.titel_schrift(76), ROT_PIL, 'ma', phase(t, T(s, 9.8), 0.6))
    text(bild, (n2, y + 100), L('Block im Kraftwerk Nicolay'), es.text_schrift(34), es.WEISS, 'ma', phase(t, T(s, 15.5), 0.5))
    text(bild, (n2, y + 160), L('fällt aus'), es.titel_schrift(60), ROT_PIL, 'ma', phase(t, T(s, 17.0), 0.6))
    return bild


# ----------------------------------------------------------------- Szene 12: Warnstufen

def szene_12(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    b, abstand = 780, 70
    x0 = (B - (2 * b + abstand)) / 2
    pg, pr = phase(t, T(s, 4.2), 0.5), phase(t, T(s, 6.2), 0.5)
    kasten(c, x0, 270, b, 470, pg, GELB)
    kasten(c, x0 + b + abstand, 270, b, 470, pr, ROT)
    ampel(c, x0 + 150, 330, 330, {'gelb': 1.0}, pg)
    ampel(c, x0 + b + abstand + 150, 330, 330, {'rot': 1.0}, pr)
    ausl = phase(t, T(s, 11.1), 0.6)
    if ausl > 0:  # Pfeil „20. November: Gelb“ auf die gelbe Karte
        c.set_source_rgba(*GELB, ausl)
        c.set_line_width(7)
        c.move_to(x0 + b / 2 - 140, 840)
        c.line_to(x0 + b / 2 - 140, 770)
        c.stroke()
        c.move_to(x0 + b / 2 - 165, 795)
        c.line_to(x0 + b / 2 - 140, 765)
        c.line_to(x0 + b / 2 - 115, 795)
        c.stroke()
    bild = zu_pil(fl)
    passend(bild, (B / 2, 150), L('Die Warnstufen des CEB'), 1600, 64, deckkraft=phase(t, T(s, 2.0), 0.5))
    xg, xr = x0 + 330, x0 + b + abstand + 330
    text(bild, (xg, 340), L('GELB'), es.titel_schrift(80), GELB_PIL, 'la', pg)
    absatz(bild, xg + 150, 450, L('Reserve knapp'), 400, 40, es.WEISS, phase(t, T(s, 5.0), 0.5), 52)
    text(bild, (xr, 340), L('ROT'), es.titel_schrift(80), ROT_PIL, 'la', pr)
    absatz(bild, xr + 150, 450, L('Abschaltungen einzelner Gebiete drohen'), 400, 40, es.WEISS, phase(t, T(s, 6.6), 0.5), 52)
    text(bild, (x0 + b / 2, 880), L('20. November: Gelb ausgelöst'), es.mono(30, True), GELB_PIL, 'ma',
         phase(t, T(s, 9.6), 0.6))
    text(bild, (x0 + b + abstand + b / 2, 880), L('Abschaltungen: keine'), es.mono(30, True), MINT_PIL, 'ma',
         phase(t, T(s, 12.1), 0.6))
    return bild


# ----------------------------------------------------------------- Szene 13: 2. Dezember

def szene_13(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    b, abstand = 520, 60
    x0 = (B - (3 * b + 2 * abstand)) / 2
    starts = (T(s, 0.8), T(s, 3.9), T(s, 10.6))
    akz = (GELB, WASSER, GELB)
    for i in range(3):
        kasten(c, x0 + i * (b + abstand), 270, b, 560, phase(t, starts[i] - 0.2, 0.5), akz[i])
    xs = [x0 + i * (b + abstand) + b / 2 for i in range(3)]
    ampel(c, xs[0], 360, 300, {'gelb': 0.85 + 0.15 * math.sin(t * 4)}, phase(t, starts[0], 0.5))
    lv.sonne(c, xs[1], 480, phase(t, starts[1], 0.5), t * 0.3)
    kraftwerk(c, xs[2], 540, 220, phase(t, T(s, 12.4), 0.5), t)
    stern_blitz(c, xs[2] + 130, 450, 90, phase(t, T(s, 13.6), 0.5))
    bild = zu_pil(fl)
    text(bild, (xs[0], 700), L('2. Dezember'), es.titel_schrift(48), es.WEISS, 'ma', phase(t, T(s, 1.3), 0.5))
    text(bild, (xs[0], 770), L('bleibt bei Gelb'), es.titel_schrift(40), GELB_PIL, 'ma', phase(t, T(s, 2.5), 0.5))
    text(bild, (xs[1], 640), L('NACHMITTAG'), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, T(s, 4.1), 0.5))
    text(bild, (xs[1], 700), '520–530 MW', es.titel_schrift(56), es.WEISS, 'ma', phase(t, T(s, 5.8), 0.6))
    text(bild, (xs[1], 780), L('Nachfrage erwartet'), es.text_schrift(34), es.HELLBLAU, 'ma', phase(t, T(s, 8.7), 0.5))
    text(bild, (xs[2], 640), L('ABEND'), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, T(s, 10.9), 0.5))
    text(bild, (xs[2], 700), '+16 MW', es.titel_schrift(56), MINT_PIL, 'ma', phase(t, T(s, 13.6), 0.6))
    passend(bild, (xs[2], 780), L('Motor in Saint-Louis, bei Bedarf'), b - 50, 34, es.HELLBLAU, 'ma',
            phase(t, T(s, 12.4), 0.5), schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 14: Hotels und Rückkehr aus der Wartung

def szene_14(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    ph = phase(t, T(s, 0.3), 0.5)
    pw = phase(t, T(s, 6.1), 0.5)
    kasten(c, 140, 270, 700, 560, ph, WASSER)
    kasten(c, 920, 270, 860, 560, pw, GELB)
    lv.symbol(c, 'hotel', 490, 450, phase(t, T(s, 0.5), 0.5))
    for i, (st, mw, y) in enumerate(((8.2, 15, 470), (10.1, 20, 600))):
        p = phase(t, T(s, st), 0.8)
        c.set_source_rgba(*GELB, 0.95 * (p > 0))
        runde_box(c, 980, y, 18 * mw * p + 0.01, 70, 10)
        c.fill()
    bild = zu_pil(fl)
    text(bild, (490, 560), '17', es.titel_schrift(150), MINT_PIL, 'ma', phase(t, T(s, 0.5), 0.5))
    text(bild, (490, 725), L('Hotels in der Laststeuerung'), es.text_schrift(36), es.WEISS, 'ma', phase(t, T(s, 1.0), 0.5))
    text(bild, (490, 780), L('stärken die Reserve'), es.mono(26, True), es.HELLBLAU, 'ma', phase(t, T(s, 4.4), 0.5))
    text(bild, (1350, 320), L('in Wartung'), es.titel_schrift(46), es.WEISS, 'ma', phase(t, T(s, 7.3), 0.5))
    text(bild, (980, 430), L('Saint-Louis'), es.mono(26, True), es.HELLBLAU, 'la', phase(t, T(s, 9.4), 0.5))
    text(bild, (980, 560), 'Fort George', es.mono(26, True), es.HELLBLAU, 'la', phase(t, T(s, 10.8), 0.5))
    text(bild, (980 + 18 * 15 + 24, 505), '15 MW', es.titel_schrift(48), GELB_PIL, 'lm', phase(t, T(s, 8.5), 0.5))
    text(bild, (980 + 18 * 20 + 24, 635), '20 MW', es.titel_schrift(48), GELB_PIL, 'lm', phase(t, T(s, 10.5), 0.5))
    text(bild, (1350, 740), L('zurück bis 10. Dezember'), es.mono(30, True), MINT_PIL, 'ma', phase(t, T(s, 12.0), 0.6))
    return bild


# ----------------------------------------------------------------- Szene 15: Wie ernst ist die Lage?

def szene_15(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Wie ernst ist die Lage?', [
        ('CEB-Generaldirektor', 'sieht ausreichend Kapazität, schwierig werde es nur bei einem großen Ausfall'),
        ('Fachleute und Presse', 'weisen darauf hin: Die volle Leistung ist bei Lastspitzen möglicherweise nicht in Betrieb')],
        [T(s, 2.8), T(s, 10.6)], titel_start=T(s, 0.5))


# ----------------------------------------------------------------- Szene 16: Ziel 675 MW

def szene_16(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('Verfügbar im Sommer 2026/27', 610, False), ('Ziel Sommer 2027', 675, False)]
    starts = [T(s, 0.8), T(s, 7.3)]
    lage = saeulen(c, werte, starts, t, 720, x0=520, x1=1400)
    uhr = phase(t, T(s, 12.0), 0.6)
    bild = zu_pil(fl)
    passend(bild, (B / 2, 150), L('Wie geht es weiter?'), 1600, 64, deckkraft=phase(t, T(s, 0.5), 0.5))
    for (label, wert, hervor), (xm, y, p) in zip(werte, lage):
        if p <= 0:
            continue
        text(bild, (xm, y - 74), f'{zahl_de(wert * p, 0)} MW', es.titel_schrift(60), MINT_PIL if wert == 675 else es.WEISS,
             'ma', min(1.0, p * 2))
        passend(bild, (xm, 802), L(label), 460, 28, es.HELLBLAU, 'ma', min(1.0, p * 2), schrift=lambda g: es.mono(g, True))
    text(bild, (1560, 400), '+65 MW', es.titel_schrift(64), GELB_PIL, 'ma', phase(t, T(s, 8.8), 0.6))
    text(bild, (1560, 880), L('Zeitplan gilt als knapp'), es.mono(30, True), GELB_PIL, 'ma', uhr)
    return bild


# ----------------------------------------------------------------- Szene 17: Ziel 60 Prozent

def szene_17(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, x1, y = 260, 1660, 430
    laenge = x1 - x0
    c.set_source_rgba(1, 1, 1, 0.12 * phase(t, T(s, 0.5), 0.5))
    runde_box(c, x0, y, laenge, 110, 14)
    c.fill()
    p35 = phase(t, T(s, 9.4), 0.7)
    p60 = phase(t, T(s, 10.4), 1.1)
    if p35 > 0:
        c.set_source_rgba(*GRAU, 0.9 * p35)
        runde_box(c, x0, y, laenge * 0.35 * p35 + 0.01, 110, 14)
        c.fill()
    if p60 > 0:
        c.set_source_rgba(*WASSER, 0.95 * p60)
        runde_box(c, x0 + laenge * 0.35 * min(1, p60 * 1.4), y, laenge * 0.25 * p60 + 0.01, 110, 14)
        c.fill()
    sk = phase(t, T(s, 14.1), 0.6)
    kohlehaufen(c, 1500, 850, 190, 1 - 0.55 * sk)
    if sk > 0:
        kreuz(c, 1500, 790, 150, sk)
    bild = zu_pil(fl)
    passend(bild, (B / 2, 150), L('Ziel: Anteil erneuerbarer Energien'), 1700, 62, deckkraft=phase(t, T(s, 0.5), 0.5))
    for v in (0, 50, 100):
        text(bild, (x0 + laenge * v / 100, y + 130), f'{v} %' if lv.SPRACHE != 'en' else f'{v}%', es.mono(26, True),
             es.HELLBLAU, 'ma', phase(t, T(s, 0.5), 0.5))
    text(bild, (x0 + laenge * 0.175, y - 18), '35 %', es.titel_schrift(60), es.HELLBLAU, 'md', p35)
    text(bild, (x0 + laenge * 0.175, y + 60), L('bisher'), es.mono(26, True), NAVY_TEXT, 'mm', p35)
    text(bild, (x0 + laenge * 0.475, y - 18), '60 %', es.titel_schrift(76), MINT_PIL, 'md', phase(t, T(s, 10.6), 0.6))
    text(bild, (x0 + laenge * 0.475, y + 60), L('bis 2030'), es.mono(28, True), NAVY_TEXT, 'mm', phase(t, T(s, 11.5), 0.6))
    text(bild, (x0, 270), L('2021–2022 angehoben'), es.mono(28, True), GELB_PIL, 'la', phase(t, T(s, 6.1), 0.6))
    text(bild, (x0, 760), L('Plan: Ausstieg aus der Kohle'), es.titel_schrift(46), es.WEISS, 'la', phase(t, T(s, 13.5), 0.6))
    return bild


# ----------------------------------------------------------------- Szene 18: Solar mit Speichern

def szene_18(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    solarpanel(c, 400, 620, 300, phase(t, T(s, 3.6), 0.6))
    batterie(c, 760, 520, 240, phase(t, T(s, 4.9), 0.6), phase(t, T(s, 5.2), 1.0))
    kasten(c, 1060, 270, 700, 520, phase(t, T(s, 9.7), 0.5), WASSER)
    p = phase(t, T(s, 12.2), 1.0)
    c.set_source_rgba(1, 1, 1, 0.15 * phase(t, T(s, 10.0), 0.5))
    runde_box(c, 1110, 600, 600, 70, 10)
    c.fill()
    c.set_source_rgba(*WASSER, 0.95 * (p > 0))
    runde_box(c, 1110, 600, 600 * 0.4 * p + 0.01, 70, 10)
    c.fill()
    bild = zu_pil(fl)
    passend(bild, (B / 2, 130), L('Ausbau der erneuerbaren Energien'), 1600, 60, deckkraft=phase(t, T(s, 0.5), 0.5))
    text(bild, (580, 230), L('Solar + Batteriespeicher'), es.titel_schrift(46), es.WEISS, 'ma', phase(t, T(s, 3.6), 0.5))
    text(bild, (580, 800), '> 300 MW', es.titel_schrift(100), MINT_PIL, 'ma', phase(t, T(s, 6.6), 0.6))
    etikett(bild, (580, 910), 'in Planung (EDB)', 28, es.HELLBLAU, phase(t, T(s, 8.1), 0.5))
    text(bild, (1410, 340), L('Anteil erneuerbarer Energien'), es.text_schrift(36), es.WEISS, 'ma', phase(t, T(s, 10.2), 0.5))
    text(bild, (1410, 440), L('über 40 %'), es.titel_schrift(96), MINT_PIL, 'ma', phase(t, T(s, 12.2), 0.6))
    for v in (0, 100):
        text(bild, (1110 + 6 * v, 690), f'{v} %' if lv.SPRACHE != 'en' else f'{v}%', es.mono(24, True), es.HELLBLAU,
             'ma' if v else 'la', phase(t, T(s, 10.0), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 19: kleinere Vorhaben

def szene_19(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pb, pz = phase(t, T(s, 2.9), 0.5), phase(t, T(s, 5.4), 0.5)
    kasten(c, 140, 270, 520, 520, pb, WASSER)
    kasten(c, 700, 270, 520, 520, pz, WASSER)
    batterie(c, 400, 450, 190, pb, phase(t, T(s, 3.0), 1.0))
    zaehler(c, 960, 450, 190, pz, t)
    pw = phase(t, T(s, 8.8), 0.5)
    kasten(c, 1260, 270, 520, 520, pw, GELB)
    windrad(c, 1380, 540, 130, phase(t, T(s, 9.3), 0.5), t)
    solarpanel(c, 1530, 540, 110, phase(t, T(s, 10.8), 0.5))
    lv.damm(c, 1680, 510, phase(t, T(s, 12.5), 0.5))
    bild = zu_pil(fl)
    passend(bild, (B / 2, 150), L('Kleinere Vorhaben'), 1600, 60, deckkraft=phase(t, T(s, 1.3), 0.5))
    text(bild, (400, 620), '20 MW', es.titel_schrift(70), MINT_PIL, 'ma', phase(t, T(s, 3.4), 0.5))
    text(bild, (400, 710), L('Batteriespeicher'), es.text_schrift(36), es.WEISS, 'ma', phase(t, T(s, 4.1), 0.5))
    text(bild, (960, 620), '150.000', es.titel_schrift(70), MINT_PIL, 'ma', phase(t, T(s, 5.5), 0.5))
    text(bild, (960, 710), L('intelligente Stromzähler'), es.text_schrift(34), es.WEISS, 'ma', phase(t, T(s, 6.7), 0.5))
    text(bild, (1520, 330), L('Machbarkeitsstudien'), es.titel_schrift(44), GELB_PIL, 'ma', pw)
    text(bild, (1520, 590), L('Windkraft auf See'), es.text_schrift(30), es.WEISS, 'ma', phase(t, T(s, 9.3), 0.5))
    text(bild, (1520, 640), L('schwimmende Solaranlagen'), es.text_schrift(30), es.WEISS, 'ma', phase(t, T(s, 10.8), 0.5))
    text(bild, (1520, 690), L('Pumpspeicher'), es.text_schrift(30), es.WEISS, 'ma', phase(t, T(s, 12.5), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 20: Kohle und Biomasse

def szene_20(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, y0, bw, bh = 200, 340, 110, 100
    for i in range(20):  # 5 × 4 Blöcke, 3 davon (15 %) werden zu Biomasse
        col, row = i % 5, i // 5
        bio = i in (0, 1, 2)
        wechsel = phase(t, T(s, 3.4 + 0.4 * i), 0.5) if bio else 0
        a = phase(t, T(s, 0.7), 0.5)
        farbe = tuple(KOHLE[k] * (1 - wechsel) + WASSER[k] * wechsel for k in range(3))
        c.set_source_rgba(*farbe, a)
        runde_box(c, x0 + col * (bw + 16), y0 + row * (bh + 16), bw, bh, 12)
        c.fill()
    kasten(c, 1100, 300, 680, 520, phase(t, T(s, 7.7), 0.5), GELB)
    bild = zu_pil(fl)
    passend(bild, (B / 2, 150), L('Kohle und Biomasse'), 1600, 64, deckkraft=phase(t, T(s, 0.5), 0.5))
    text(bild, (x0, 270), L('Zweijähriger Versuch'), es.mono(30, True), GELB_PIL, 'la', phase(t, T(s, 1.7), 0.5))
    text(bild, (x0 + 300, 840), L('15 % der Kohle'), es.titel_schrift(56), MINT_PIL, 'ma', phase(t, T(s, 4.0), 0.5))
    etikett(bild, (x0 + 300, 910), 'sollen durch Biomasse ersetzt werden', 28, es.HELLBLAU, phase(t, T(s, 5.0), 0.5))
    text(bild, (1440, 340), L('Termin für den Kohleausstieg?'), es.titel_schrift(42), es.WEISS, 'ma', phase(t, T(s, 7.2), 0.5))
    text(bild, (1440, 470), '?', es.titel_schrift(150), GELB_PIL, 'ma', phase(t, T(s, 7.9), 0.5))
    text(bild, (1440, 660), L('L\'Express: kein fester Termin'), es.text_schrift(34), es.HELLBLAU, 'ma', phase(t, T(s, 9.7), 0.5))
    text(bild, (1440, 740), L('EDB: 2030'), es.titel_schrift(54), MINT_PIL, 'ma', phase(t, T(s, 11.9), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 21: offene Fragen

def szene_21(t: float, s: Szene) -> Image.Image:
    return lv.karten(t, s, [('10. Dezember', 'Kehren die Einheiten aus der Wartung zurück?'),
                            ('Zweiter Ausfall', 'Reicht die Reserve, wenn ein weiterer Block ausfällt?'),
                            ('Sommer 2027', 'Wird die Leistung rechtzeitig erreicht?'),
                            ('Speicher, Solar, Sparen', 'Wie weit helfen sie?')],
                     L('Offen bleibt'), fragen=True)


# ----------------------------------------------------------------- Szene 22: Angebot und Bedarf, Abspann

def szene_22(t: float, s: Szene) -> Image.Image:
    vorn = 1 - phase(t, T(s, 8.7), 0.6)
    fl, c = leinwand()
    bild = zu_pil(fl)
    if vorn > 0:
        pa, pb = phase(t, T(s, 4.0), 0.6), phase(t, T(s, 4.9), 0.6)
        ueber = Image.new('RGBA', bild.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ueber)
        for x, st in ((560, pa), (1360, pb)):
            d.rounded_rectangle([x - 380, 400, x + 380, 700], radius=24, fill=(255, 255, 255, round(26 * st * vorn)))
        bild.paste(ueber, (0, 0), ueber)
        passend(bild, (B / 2, 220), L('Passen Angebot und Bedarf zusammen?'), 1700, 70, es.WEISS, 'ma',
                phase(t, T(s, 0.9), 0.7) * vorn)
        passend(bild, (560, 530), L('Angebot'), 680, 88, MINT_PIL, 'ma', pa * vorn)
        passend(bild, (1360, 530), L('Bedarf'), 680, 88, ROT_PIL, 'ma', pb * vorn)
        text(bild, (B / 2, 800), L('abends, wenn alle Klimaanlagen laufen'), es.mono(30, True), es.HELLBLAU, 'ma',
             phase(t, T(s, 6.4), 0.7) * vorn)
    a = phase(t, T(s, 9.0), 0.6)
    if a > 0:
        logo = es.logo_weiss(150)
        alpha = logo.getchannel('A').point(lambda v: round(v * a))
        logo.putalpha(alpha)
        bild.paste(logo, (260, 300), logo)
    text(bild, (440, 330), 'gazet.morisyen.de', es.titel_schrift(96), deckkraft=a)
    text(bild, (444, 460), L('DOSSIER: STROM UND CEB · STAND 2.12.2026'), es.mono(30, True), es.HELLBLAU, 'la',
         phase(t, T(s, 9.6), 0.5))
    text(bild, (444, 520), L('Alle Quellen, Hintergründe und neue Meldungen'), es.text_schrift(38), es.WEISS, 'la',
         phase(t, T(s, 10.4), 0.5))
    q = phase(t, T(s, 15.5), 0.5)
    if q > 0:
        qr = lv.qr_bild(300, DOSSIER_URL)
        bild.paste(Image.blend(Image.new('RGB', qr.size, es.NAVY), qr, q), (1380, 280))
        text(bild, (1530, 600), L('ZUM DOSSIER'), es.mono(26, True), es.HELLBLAU, 'ma', q)
    return bild


SZENEN = [
    # --- Einstieg
    Szene(1, 'Am 2. Dezember 2026 stellt der Stromversorger CEB das Netz von Mauritius erneut auf gelbe '
             'Alarmstufe. Abschaltungen gibt es bisher nicht.', 'Défi Media', szene_01),
    Szene(2, 'Warum wird der Strom auf einer Insel knapp? Und woher kommt er überhaupt? Stand: Anfang Dezember '
             '2026.', 'Dossier', szene_02, pause_nach=1.4),
    # --- Wie wird der Strom erzeugt?
    Szene(3, 'Mauritius betreibt ein Inselnetz ohne Verbindung zu Nachbarländern. Jede Lastspitze muss mit eigenen '
             'Kraftwerken gedeckt werden.', 'Dossier', szene_03),
    Szene(4, 'Woher kommt der Strom? Im Geschäftsjahr bis Juni 2024 erzeugte der CEB 47 Prozent selbst, in vier '
             'Wärmekraftwerken und zehn Wasserkraftwerken. 53 Prozent kaufte er von privaten Erzeugern.',
          'CEB', szene_04),
    Szene(5, 'Den Großteil des Stroms liefern Schweröl und Kohle. Die privaten Kraftwerke verbrennen in der '
             'Zuckerrohrernte Bagasse, den faserigen Rückstand des Zuckerrohrs, und sonst Kohle.', 'CEB',
          szene_05),
    Szene(6, 'Erneuerbare tragen weniger bei: Bagasse etwa 9 Prozent, Wasserkraft etwa 4 Prozent. Dazu kommen '
             'Solar- und Windparks mit über 120 Megawatt Leistung.', 'CEB, EDB', szene_06),
    Szene(7, 'Die installierte Leistung lag Mitte 2024 bei rund 882 Megawatt. Davon steht an einem Abend aber nicht '
             'alles bereit, denn Anlagen sind in Wartung oder fallen aus.', 'CEB', szene_07,
          pause_nach=1.4),
    # --- Warum ist die Reserve knapp?
    Szene(8, 'Für den Sommer rechnet der CEB mit rund 610 Megawatt verfügbarer Leistung, bei einem Bedarf von etwa '
             '600. Die Reserve beträgt rund 10 Megawatt.', 'Newsmoris', szene_08),
    Szene(9, 'Die Spitze kommt im Sommer am frühen Abend, wenn Klimaanlagen laufen. Das Energieministerium bittet '
             'deshalb um Stromsparen zwischen 18 und 21 Uhr.', 'Newsmoris', szene_09),
    Szene(10, 'Der Bedarf wächst: Zuletzt stieg er um 40 bis 50 Megawatt gegenüber dem Vorjahr, üblich sind 15 bis '
              '20. Als Treiber gelten vor allem Klimaanlagen.', 'Newsmoris', szene_10),
    Szene(11, 'Dazu fehlten zuletzt mehrfach große Einheiten. Im Oktober 2025 fielen mehrere Motoren aus, das Netz '
              'verlor zeitweise 55 Megawatt. Am 19. November 2026 fiel ein Block im Kraftwerk Nicolay aus.',
          'Défi Media, L\'Express', szene_11, pause_nach=1.4),
    # --- Warnstufen und die aktuelle Lage
    Szene(12, 'Der CEB teilt die Lage in Warnstufen ein. Bei Gelb ist die Reserve knapp, bei Rot drohen '
              'Abschaltungen einzelner Gebiete. Am 20. November löste er Gelb aus, Abschaltungen gab es nicht.',
          "L'Express", szene_12),
    Szene(13, 'Am 2. Dezember bleibt es bei Gelb. Für den Nachmittag erwartet der CEB 520 bis 530 Megawatt '
              'Nachfrage. Für den Abend kann ein zusätzlicher Motor in Saint-Louis mit 16 Megawatt zugeschaltet '
              'werden.', 'Défi Media', szene_13),
    Szene(14, '17 Hotels beteiligen sich am Programm zur Laststeuerung und stärken so die Reserve. Zwei Einheiten in '
              'Wartung, 15 Megawatt in Saint-Louis und 20 in Fort George, sollen bis zum 10. Dezember '
              'zurückkehren.', 'Défi Media, Newsmoris', szene_14),
    Szene(15, 'Wie ernst ist die Lage? Der Generaldirektor des CEB sieht ausreichend Kapazität. Schwierig werde es '
              'nur bei einem großen Ausfall. Fachleute und Presse weisen darauf hin, dass die volle Leistung bei '
              'Lastspitzen möglicherweise nicht in Betrieb ist.', 'Newsmoris', szene_15,
          pause_nach=1.4),
    # --- Ausblick: Ausbau und erneuerbare Energien
    Szene(16, 'Wie geht es weiter? Für den Sommer 2027 peilt der CEB eine Gesamtleistung von 675 Megawatt an. Der '
              'Zeitplan für neue Kapazität gilt laut Fachleuten als knapp.', 'Newsmoris', szene_16),
    Szene(17, 'Langfristig soll der Strom grüner werden. Mauritius hob sein Ziel für erneuerbare Energien 2021 bis '
              '2022 von 35 auf 60 Prozent bis 2030 an und plant den Ausstieg aus der Kohle.', 'EDB',
          szene_17),
    Szene(18, 'Dafür sind laut der Wirtschaftsförderung EDB Solaranlagen mit Batteriespeichern von mehr als 300 '
              'Megawatt in Planung. Sie sollen den Anteil erneuerbarer Energien auf über 40 Prozent heben.', 'EDB',
          szene_18),
    Szene(19, 'Hinzu kommen kleinere Vorhaben: 20 Megawatt Batteriespeicher und 150.000 intelligente Stromzähler. '
              'Für Windkraft auf See, schwimmende Solaranlagen und Pumpspeicher laufen Machbarkeitsstudien.', 'EDB',
          szene_19),
    Szene(20, "Bei der Kohle läuft ein zweijähriger Versuch: Biomasse soll 15 Prozent der Kohle ersetzen. Einen "
              "festen Termin für den Kohleausstieg nennt der Bericht von L'Express nicht, die EDB nennt das Jahr "
              "2030.", "L'Express, EDB", szene_20, pause_nach=1.4),
    # --- Offene Fragen und Abspann
    Szene(21, 'Offen bleibt: Kehren die Einheiten bis zum 10. Dezember zurück? Reicht die Reserve, wenn ein '
              'weiterer großer Block ausfällt? Wird die Leistung für 2027 rechtzeitig erreicht? Und wie weit helfen '
              'Batteriespeicher, Solaranlagen und Stromsparen?', 'Dossier', szene_21, pause_nach=1.4),
    Szene(22, 'Die Frage ist also nicht nur, woher der Strom kommt, sondern ob Angebot und Bedarf zusammenpassen, '
              'wenn abends alle Klimaanlagen laufen. Mehr Hintergründe, alle Quellen und die neuesten Meldungen '
              'finden Sie auf gazet.morisyen.de. Und unsere täglichen Nachrichten aus Mauritius gibt es hier auf '
              'unserem Kanal. Bis bald!', '', szene_22),
]

TEXTE: dict[str, dict[int, str]] = {'en': {}, 'fr': {}}
ANKER: dict[int, list[tuple[str, str, str]]] = {}
UI: dict[str, dict[str, str]] = {'en': {}, 'fr': {}}


# ----------------------------------------------------------------- Vorschaubild, Quellen, YouTube

def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Vorschaubild-Grafik: gelb leuchtende Ampel mit Blitz (Alarmstufe Gelb im Stromnetz)."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    c.set_source_rgb(*NAVY)
    c.paint()
    x = breite - 190
    ampel(c, x, 90, 450, {'gelb': 1.0}, 1.0)
    stern_blitz(c, x, 630, 110, 0.95)
    bild = Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')
    return bild


VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Warum wird', 'der Strom', 'knapp?'],
           'zahl': '10 MW', 'zahl_text': 'Reserve im Sommer', 'stand': 'STAND: DEZ. 2026', 'foto': ''},
}

QUELLEN = [
    ('CEB – Production overview (Geschäftsjahr bis 30.6.2024)', 'https://ceb.mu/our-activities/production-overview'),
    ('EDB Mauritius – Renewable Energy', 'https://edbmauritius.org/renewable-energy'),
    ("L'Express/allAfrica – Biomasse und schrittweiser Kohleausstieg (21.5.2026)",
     'https://fr.allafrica.com/stories/202605210669.html'),
    ('Newsmoris – 10 MW Reserve',
     'https://newsmoris.com/mauritius-grid-faces-tight-10-mw-reserve-margin-as-summer-demand-surges/'),
    ('Newsmoris – 675 MW Ziel', 'https://newsmoris.com/ceb-targets-675-mw-capacity-to-avert-summer-grid-power-cuts/'),
    ('Newsmoris – Stromsparen 18–21 Uhr',
     'https://newsmoris.com/public-urged-to-cut-power-use-between-6pm-and-9pm-this-summer/'),
    ('Défi Media – Defizit von 55 MW',
     'https://defimedia.info/deficit-de-55-megawatts-sur-le-reseau-electrique-risque-dune-situation-compliquee-pour-le-ceb-et-les-abonnes'),
    ("L'Express/allAfrica – rote Stufe vermieden (23.11.2026)", 'https://fr.allafrica.com/stories/202611230395.html'),
    ('Défi Media – gelbe Warnstufe, 2. Dezember 2026',
     'https://defimedia.info/reseau-electrique-le-ceb-declenche-lalerte-jaune-ce-mercredi'),
    ('Défi Media – gelbe Alarmstufe bleibt am Abend',
     'https://defimedia.info/reseau-electrique-le-ceb-maintient-lalerte-jaune-pour-ce-soir'),
]

YOUTUBE = {
    'de': {
        'datei': 'lernvideo-strom',
        'titel': 'Warum wird der Strom auf Mauritius knapp? Erzeugung, Reserve und Ausbau (Dez. 2026) | Gazet Morisyen erklärt',
        'text': ('Am 2. Dezember 2026 stellt der CEB das Stromnetz von Mauritius erneut auf gelbe Alarmstufe. Wir '
                 'erklären, woher der Strom kommt (CEB und private Erzeuger, Schweröl, Kohle, Bagasse, Wasser, Solar '
                 'und Wind), warum die Reserve im Sommer nur rund 10 Megawatt beträgt, was Warnstufen bedeuten, '
                 'welche Anlagen ausgefallen sind und wie es mit dem Ausbau der erneuerbaren Energien weitergehen '
                 'soll.\n\n'
                 'Stand: 2. Dezember 2026. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Strom', 'CEB', 'Stromversorgung', 'erneuerbare Energien', 'Solar', 'Kohle',
                 'Klimaanlagen', 'Erklärvideo', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
}
