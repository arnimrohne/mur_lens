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


def pz(v) -> str:
    """Prozentangabe im Format der Fassung (de/fr „47 %“, en „47%“)."""
    return f'{v}%' if lv.SPRACHE == 'en' else f'{v} %'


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
    text(bild, (cx, cy - 20), zahl_de(3326, 0), es.titel_schrift(76), es.WEISS, 'mm', phase(t, T(s, 2.6), 0.6))
    text(bild, (cx, cy + 50), 'GWh', es.mono(32, True), es.HELLBLAU, 'mm', phase(t, T(s, 2.6), 0.6))
    passend(bild, (B / 2, 130), L('Woher kommt der Strom?'), 1600, 60, deckkraft=phase(t, T(s, 0.5), 0.5))
    etikett(bild, (cx, 235), 'GESCHÄFTSJAHR BIS 30. JUNI 2024', 28, es.HELLBLAU, phase(t, T(s, 2.6), 0.6))
    ad = phase(t, T(s, 6.4), 0.6)
    text(bild, (1000, 330), pz(47), es.titel_schrift(110), MINT_PIL, 'la', ad)
    text(bild, (1000, 450), L('vom CEB selbst erzeugt'), es.text_schrift(40), es.WEISS, 'la', phase(t, T(s, 7.9), 0.6))
    text(bild, (1000, 510), L('4 Wärmekraftwerke'), es.text_schrift(34), es.HELLBLAU, 'la', phase(t, T(s, 8.9), 0.6))
    text(bild, (1000, 555), L('10 Wasserkraftwerke'), es.text_schrift(34), es.HELLBLAU, 'la', phase(t, T(s, 10.4), 0.6))
    ap = phase(t, T(s, 12.7), 0.6)
    text(bild, (1000, 700), pz(53), es.titel_schrift(110), es.HELLBLAU, 'la', ap)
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
        text(bild, (x0 + maxb * v / 9 * p + 24, y + 42), pz(v),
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
        text(bild, (x0 + laenge * v / 100, y + 130), pz(v), es.mono(26, True),
             es.HELLBLAU, 'ma', phase(t, T(s, 0.5), 0.5))
    text(bild, (x0 + laenge * 0.175, y - 18), pz(35), es.titel_schrift(60), es.HELLBLAU, 'md', p35)
    text(bild, (x0 + laenge * 0.175, y + 60), L('bisher'), es.mono(26, True), NAVY_TEXT, 'mm', p35)
    text(bild, (x0 + laenge * 0.475, y - 18), pz(60), es.titel_schrift(76), MINT_PIL, 'md', phase(t, T(s, 10.6), 0.6))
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
        text(bild, (1110 + 6 * v, 690), pz(v), es.mono(24, True), es.HELLBLAU,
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
    text(bild, (960, 620), zahl_de(150000, 0), es.titel_schrift(70), MINT_PIL, 'ma', phase(t, T(s, 5.5), 0.5))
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
    passend(bild, (444, 460), L('DOSSIER: STROM UND CEB · STAND 2.12.2026'), 880, 30, es.HELLBLAU, 'la',
            phase(t, T(s, 9.6), 0.5), schrift=lambda g: es.mono(g, True))
    passend(bild, (444, 520), L('Alle Quellen, Hintergründe und neue Meldungen'), 880, 38, es.WEISS, 'la',
            phase(t, T(s, 10.4), 0.5), schrift=es.text_schrift)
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

TEXT_EN: dict[int, str] = {
    1: 'On 2 December 2026, the electricity company CEB puts the grid of Mauritius on yellow alert again. There have been no power cuts so far.',
    2: 'Why does electricity run short on an island? And where does it actually come from? As of early December 2026.',
    3: 'Mauritius runs an island grid with no connection to neighbouring countries. Every demand peak has to be met by its own power stations.',
    4: 'Where does the electricity come from? In the financial year to June 2024, the CEB generated 47 per cent itself, in four thermal power stations and ten hydroelectric plants. It bought 53 per cent from private producers.',
    5: 'Most of the electricity comes from heavy fuel oil and coal. The private power stations burn bagasse, the fibrous residue of sugar cane, during the harvest, and coal otherwise.',
    6: 'Renewables contribute less: bagasse about 9 per cent, hydropower about 4 per cent. In addition there are solar and wind farms with more than 120 megawatts of capacity.',
    7: 'Installed capacity stood at around 882 megawatts in mid-2024. But not all of it is available on a given evening, because plants are under maintenance or break down.',
    8: 'For the summer, the CEB expects around 610 megawatts of available capacity, against demand of about 600. The reserve is around 10 megawatts.',
    9: 'The peak comes in summer in the early evening, when air conditioners are running. The energy ministry therefore asks people to save electricity between 6 and 9 pm.',
    10: 'Demand is growing: most recently it rose by 40 to 50 megawatts compared with the previous year, while 15 to 20 is usual. Air conditioners are seen as the main driver.',
    11: 'On top of that, large units have been missing several times lately. In October 2025, several engines failed and the grid temporarily lost 55 megawatts. On 19 November 2026, a unit at the Nicolay power station failed.',
    12: 'The CEB classifies the situation in alert levels. At yellow, the reserve is tight, and at red, power cuts in individual areas are looming. On 20 November it triggered yellow, and there were no power cuts.',
    13: 'On 2 December, it stays at yellow. For the afternoon, the CEB expects demand of 520 to 530 megawatts. For the evening, an additional engine at Saint-Louis with 16 megawatts can be switched on.',
    14: '17 hotels are taking part in the demand response programme and thereby strengthen the reserve. Two units under maintenance, 15 megawatts at Saint-Louis and 20 at Fort George, are due back by 10 December.',
    15: "How serious is the situation? The CEB's director general sees sufficient capacity. It would only become difficult with a major outage. Experts and the press point out that the full capacity may not be in operation during demand peaks.",
    16: 'What happens next? For summer 2027, the CEB is aiming for a total capacity of 675 megawatts. According to experts, the schedule for new capacity is tight.',
    17: 'In the long term, electricity is meant to become greener. In 2021 to 2022, Mauritius raised its renewable energy target from 35 to 60 per cent by 2030 and plans to phase out coal.',
    18: 'For this, according to the Economic Development Board, the EDB, solar plants with battery storage of more than 300 megawatts are planned. They are meant to lift the share of renewable energy above 40 per cent.',
    19: 'There are also smaller projects: 20 megawatts of battery storage and 150,000 smart meters. Feasibility studies are under way for offshore wind, floating solar plants and pumped storage.',
    20: "On coal, a two-year trial is under way: biomass is meant to replace 15 per cent of the coal. The L'Express report gives no fixed date for the coal phase-out, the EDB names the year 2030.",
    21: 'What remains open: Will the units return from maintenance by 10 December? Will the reserve suffice if another large unit fails? Will the capacity for 2027 be reached on time? And how far will batteries, solar plants and saving electricity help?',
    22: 'So the question is not only where the electricity comes from, but whether supply and demand match when all the air conditioners run in the evening. More background, all sources and the latest news are at gazet.morisyen.de. And our daily news from Mauritius is right here on our channel. See you soon!',
}

TEXT_FR: dict[int, str] = {
    1: "Le 2 décembre 2026, le fournisseur d'électricité CEB place de nouveau le réseau de Maurice en alerte jaune. Il n'y a pas eu de coupures jusqu'ici.",
    2: "Pourquoi l'électricité vient-elle à manquer sur une île ? Et d'où vient-elle exactement ? Situation début décembre 2026.",
    3: 'Maurice exploite un réseau insulaire sans liaison avec les pays voisins. Chaque pointe de consommation doit être couverte par ses propres centrales.',
    4: "D'où vient l'électricité ? Durant l'exercice clos en juin 2024, le CEB en a produit 47 pour cent lui-même, dans quatre centrales thermiques et dix centrales hydroélectriques. Il a acheté 53 pour cent à des producteurs privés.",
    5: "L'essentiel vient du fioul lourd et du charbon. Les centrales privées brûlent de la bagasse, le résidu fibreux de la canne à sucre, pendant la récolte, et du charbon le reste du temps.",
    6: "Les renouvelables contribuent moins : la bagasse environ 9 pour cent, l'hydroélectricité environ 4 pour cent. S'y ajoutent des parcs solaires et éoliens de plus de 120 mégawatts.",
    7: "La puissance installée atteignait environ 882 mégawatts mi-2024. Mais tout n'est pas disponible un soir donné, car des installations sont en maintenance ou tombent en panne.",
    8: "Pour l'été, le CEB compte sur environ 610 mégawatts disponibles, pour une demande d'environ 600. La réserve est d'environ 10 mégawatts.",
    9: "La pointe arrive en été en début de soirée, quand les climatiseurs tournent. Le ministère de l'Énergie demande donc d'économiser l'électricité entre dix-huit heures et vingt et une heures.",
    10: "La demande augmente : récemment, elle a progressé de 40 à 50 mégawatts par rapport à l'année précédente, contre 15 à 20 habituellement. Les climatiseurs sont considérés comme le principal moteur.",
    11: 'De plus, de grandes unités ont fait défaut à plusieurs reprises. En octobre 2025, plusieurs moteurs sont tombés en panne et le réseau a perdu temporairement 55 mégawatts. Le 19 novembre 2026, un groupe de la centrale de Nicolay est tombé en panne.',
    12: "Le CEB classe la situation en niveaux d'alerte. Au jaune, la réserve est serrée, et au rouge, des coupures dans certaines zones menacent. Le 20 novembre, il a déclenché le jaune, sans coupures.",
    13: "Le 2 décembre, l'alerte reste jaune. Pour l'après-midi, le CEB attend une demande de 520 à 530 mégawatts. Pour la soirée, un moteur supplémentaire à Saint-Louis de 16 mégawatts peut être mis en service.",
    14: "17 hôtels participent au programme de pilotage de la demande et renforcent ainsi la réserve. Deux unités en maintenance, 15 mégawatts à Saint-Louis et 20 à Fort George, doivent revenir d'ici le 10 décembre.",
    15: "Quelle est la gravité de la situation ? Le directeur général du CEB estime la capacité suffisante. Il ne deviendrait difficile qu'en cas de grosse panne. Des experts et la presse soulignent que la pleine puissance n'est peut-être pas en service lors des pointes.",
    16: "Et ensuite ? Pour l'été 2027, le CEB vise une puissance totale de 675 mégawatts. Selon des experts, le calendrier des nouvelles capacités est serré.",
    17: "À long terme, l'électricité doit devenir plus verte. En 2021 et 2022, Maurice a relevé son objectif d'énergies renouvelables de 35 à 60 pour cent d'ici 2030 et prévoit de sortir du charbon.",
    18: "Pour cela, selon l'agence de promotion économique EDB, des centrales solaires avec stockage par batteries de plus de 300 mégawatts sont prévues. Elles doivent porter la part des énergies renouvelables à plus de 40 pour cent.",
    19: "S'y ajoutent des projets plus petits : 20 mégawatts de stockage par batteries et 150 000 compteurs intelligents. Des études de faisabilité sont en cours pour l'éolien en mer, le solaire flottant et le pompage-turbinage.",
    20: "Côté charbon, un essai de deux ans est en cours : la biomasse doit remplacer 15 pour cent du charbon. L'article de L'Express ne donne pas de date ferme pour la sortie du charbon, l'EDB cite l'année 2030.",
    21: "Plusieurs questions restent ouvertes : les unités reviendront-elles de maintenance d'ici le 10 décembre ? La réserve suffira-t-elle si un autre grand groupe tombe en panne ? La puissance de 2027 sera-t-elle atteinte à temps ? Et jusqu'où les batteries, le solaire et les économies d'électricité aideront-ils ?",
    22: "La question n'est donc pas seulement d'où vient l'électricité, mais si l'offre et la demande concordent quand tous les climatiseurs tournent le soir. Pour plus de contexte, toutes les sources et les dernières informations, rendez-vous sur gazet.morisyen.de. Et nos informations quotidiennes de Maurice sont ici, sur notre chaîne. À bientôt !",
}

TEXTE: dict[str, dict[int, str]] = {'en': TEXT_EN, 'fr': TEXT_FR}
ANKER: dict[int, list[tuple[str, str, str]]] = {}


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


# Wort-Anker je Szene (deutsches Wort, englisches Wort, französisches Wort): die Einsatzzeiten der Grafiken sind an der
# deutschen Tonspur entworfen; lernvideo.T bildet sie über Satzgrenzen und diese Anker auf die Wörter der anderen Sprache
# ab. Ein leerer Eintrag bedeutet: für diese Sprache kein Anker. Prüfen mit lernvideo_pruefen.py wortsync.
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('Stromversorger', 'electricity', 'fournisseur'), ('Netz', 'grid', 'réseau'), ('gelbe', 'yellow', 'jaune'),
        ('Abschaltungen', 'power', 'coupure')],
    2: [('Stand', 'As', 'Situation')],
    3: [('Inselnetz', 'island', 'insulaire'), ('Verbindung', 'connection', 'liaison'),
        ('Nachbarländern', 'neighbouring', 'voisins'), ('Lastspitze', 'demand', 'pointe'),
        ('Kraftwerken', 'stations', 'centrales')],
    4: [('Geschäftsjahr', 'financial', 'exercice'), ('erzeugte', 'generated', 'produit'), ('47', '47', '47'),
        ('Wärmekraftwerken', 'thermal', 'thermiques'), ('Wasserkraftwerken', 'hydroelectric', 'hydroélectriques'),
        ('53', '53', '53')],
    5: [('Großteil', 'Most', 'essentiel'), ('Kohle', 'coal', 'charbon'), ('verbrennen', 'burn', 'brûles'),
        ('faserigen', 'fibrous', 'fibreux'), ('sonst', 'otherwise', 'reste')],
    6: [('etwa', 'about', 'environ'), ('Wasserkraft', 'hydropower', 'hydroélectricité'), ('Solar', 'solar', 'solaires'),
        ('120', '120', '120')],
    7: [('882', '882', '882'), ('Abend', 'evening', 'soir'), ('Wartung', 'maintenance', 'maintenance')],
    8: [('Sommer', 'summer', 'été'), ('610', '610', '610'), ('Bedarf', 'demand', 'demande'), ('600.', '600', '600'),
        ('Reserve', 'reserve', 'réserve')],
    9: [('Spitze', 'peak', 'pointe'), ('Klimaanlagen', 'conditioners', 'climatiseurs'),
        ('Energieministerium', 'ministry', 'ministère'), ('zwischen', 'between', 'entre')],
    10: [('Zuletzt', 'recently', 'Récemment'), ('40', '40', '40'), ('50', '50', '50'),
         ('Klimaanlagen', 'conditioners', 'climatiseurs')],
    11: [('Einheiten', 'units', 'unités'), ('Oktober', 'October', 'octobre'), ('Motoren', 'engines', 'moteurs'),
         ('55', '55', '55'), ('November', 'November', 'novembre'), ('Kraftwerk', 'Power', 'centrale')],
    12: [('Warnstufen', 'alert', 'alerte'), ('gelb', 'yellow', 'jaune'), ('Reserve', 'reserve', 'réserve'),
         ('knapp,', 'tight', 'serrée'), ('Abschaltungen', 'cuts', 'coupures'), ('November', 'November', 'novembre')],
    13: [('Dezember', 'December', 'décembre'), ('Nachmittag', 'afternoon', 'midi'), ('Abend', 'evening', 'soirée'),
         ('Motor', 'engine', 'moteur')],
    14: [('Hotels', 'hotels', 'hôtels'), ('Laststeuerung', 'Response', 'pilotage'), ('Wartung', 'maintenance', 'maintenance'),
         ('Fort', 'Fort', 'Forte'), ('Dezember', 'December', 'décembre')],
    15: [],
    16: [('675', '675', '675'), ('Zeitplan', 'schedule', 'calendrier')],
    17: [('grüner', 'greener', 'verte'), ('35', '35', '35'), ('60', '60', '60'), ('2030', '2030', '2030'),
         ('Kohle', 'coal', 'charbon')],
    18: [('Solar', 'Solar', 'solaires'), ('Batteriespeichern', 'Battery', 'batterie'), ('300', '300', '300'),
         ('Planung.', 'planned', 'prévu'), ('Anteil', 'share', 'part'), ('40', '40', '40')],
    19: [('Vorhaben.', 'projects', 'projets'), ('20', '20', '20'), ('150', '150', '150'),
         ('intelligente', 'smart', 'compteurs'), ('schwimmende', 'floating', 'flottant'),
         ('Pumpspeicher', 'pumped', 'pompage')],
    20: [('15', '15', '15'), ('Bericht', '', 'article'), ('2030.', '2030', '2030')],
    21: [],
    22: [('Angebot', 'supply', 'offre'), ('Bedarf', 'demand', 'demande'), ('Klimaanlagen', 'conditioners', 'climatiseurs')],
}


UI_EN: dict[str, str] = {
    'STROMNETZ MAURITIUS': 'MAURITIUS POWER GRID', 'GELBE': 'YELLOW', 'ALARMSTUFE': 'ALERT',
    '2. DEZEMBER 2026': '2 DECEMBER 2026', 'Abschaltungen: bisher keine': 'Power cuts: none so far',
    'Warum wird der Strom knapp?': 'Why is power running short?', 'Woher kommt er überhaupt?': 'Where does it come from?',
    'STAND: ANFANG DEZEMBER 2026': 'AS OF EARLY DECEMBER 2026', 'INSELNETZ': 'ISLAND GRID',
    'kein Kabel zum Nachbarland': 'no cable to a neighbour', 'Lastspitze': 'Demand peak',
    'eigene Kraftwerke decken jede Spitze': 'own power stations cover every peak',
    'Woher kommt der Strom?': 'Where does the electricity come from?',
    'GESCHÄFTSJAHR BIS 30. JUNI 2024': 'FINANCIAL YEAR TO 30 JUNE 2024', 'vom CEB selbst erzeugt': 'generated by the CEB itself',
    '4 Wärmekraftwerke': '4 thermal power stations', '10 Wasserkraftwerke': '10 hydroelectric plants',
    'von privaten Erzeugern gekauft': 'bought from private producers', 'Den Großteil des Stroms': 'MOST OF THE ELECTRICITY',
    'Schweröl': 'Heavy fuel oil', 'Kohle': 'Coal', 'Bagasse': 'Bagasse',
    'Rückstand des Zuckerrohrs': 'residue of sugar cane', 'private Kraftwerke · Erntezeit': 'private plants · harvest',
    'auch private Kraftwerke, sonst': 'also private plants, otherwise', 'ANTEIL AM STROM, LAUT CEB': 'SHARE OF ELECTRICITY, ACCORDING TO CEB',
    'Wasserkraft': 'Hydropower', 'Solar + Wind': 'Solar + wind', 'über 120 MW': 'over 120 MW',
    'installiert (EDB)': 'installed (EDB)', 'installiert (Mitte 2024)': 'installed (mid-2024)',
    'am Abend verfügbar': 'available in the evening', 'weniger': 'less', 'Wartung': 'Maintenance', 'Ausfall': 'Outage',
    'schematisch, ohne Zahlenangabe': 'schematic, no figures given', 'Stromnetz im Sommer': 'The grid in summer',
    'Verfügbare Leistung': 'Available capacity', 'Spitzenbedarf': 'Peak demand', 'Reserve': 'Reserve',
    'Stromverbrauch im Tagesverlauf': 'Electricity use over the day', 'Uhr': 'h', 'Spitze': 'Peak',
    '18–21 Uhr: Strom sparen': '6–9 pm: save power', 'schematisch, nicht gemessen': 'schematic, not measured',
    'Zuwachs des Bedarfs gegenüber dem Vorjahr': 'Growth in demand compared with the previous year',
    'Zuletzt': 'Most recently', 'Üblich pro Jahr': 'Usual per year',
    'Als Treiber gelten vor allem Klimaanlagen': 'Air conditioners are seen as the main driver',
    'Große Einheiten fehlten': 'Large units were missing', 'OKT. 2025': 'OCT 2025', '19. NOV. 2026': '19 NOV 2026',
    'mehrere Motoren fallen aus': 'several engines fail', 'Block im Kraftwerk Nicolay': 'Unit at Nicolay power station',
    'fällt aus': 'fails', 'Die Warnstufen des CEB': 'The CEB alert levels', 'GELB': 'YELLOW', 'Reserve knapp': 'Reserve tight',
    'ROT': 'RED', 'Abschaltungen einzelner Gebiete drohen': 'Power cuts in some areas loom',
    '20. November: Gelb ausgelöst': '20 November: yellow triggered', 'Abschaltungen: keine': 'Power cuts: none',
    '2. Dezember': '2 December', 'bleibt bei Gelb': 'stays at yellow', 'NACHMITTAG': 'AFTERNOON',
    'Nachfrage erwartet': 'demand expected', 'ABEND': 'EVENING', 'Motor in Saint-Louis, bei Bedarf': 'Saint-Louis engine, if needed',
    'Hotels in der Laststeuerung': 'hotels in demand response', 'stärken die Reserve': 'strengthen the reserve',
    'in Wartung': 'under maintenance', 'Saint-Louis': 'Saint-Louis', 'zurück bis 10. Dezember': 'back by 10 December',
    'Wie ernst ist die Lage?': 'How serious is the situation?', 'CEB-Generaldirektor': 'CEB director general',
    'sieht ausreichend Kapazität, schwierig werde es nur bei einem großen Ausfall':
    'sees sufficient capacity, it would only become difficult with a major outage',
    'Fachleute und Presse': 'Experts and the press',
    'weisen darauf hin: Die volle Leistung ist bei Lastspitzen möglicherweise nicht in Betrieb':
    'point out: the full capacity may not be in operation at demand peaks',
    'Wie geht es weiter?': 'What happens next?', 'Verfügbar im Sommer 2026/27': 'Available in summer 2026/27',
    'Zeitplan gilt als knapp': 'Schedule is seen as tight', 'Ziel Sommer 2027': 'Target summer 2027',
    'Ziel: Anteil erneuerbarer Energien': 'Target: share of renewable energy', 'bisher': 'before',
    'bis 2030': 'by 2030', '2021–2022 angehoben': 'raised in 2021–2022', 'Plan: Ausstieg aus der Kohle': 'Plan: phase out coal',
    'Ausbau der erneuerbaren Energien': 'Expanding renewable energy', 'Solar + Batteriespeicher': 'Solar + battery storage',
    'in Planung (EDB)': 'planned (EDB)', 'Anteil erneuerbarer Energien': 'Share of renewable energy', 'über 40 %': 'over 40%',
    'Kleinere Vorhaben': 'Smaller projects', 'Batteriespeicher': 'battery storage', 'intelligente Stromzähler': 'smart meters',
    'Machbarkeitsstudien': 'Feasibility studies', 'Windkraft auf See': 'offshore wind',
    'schwimmende Solaranlagen': 'floating solar plants', 'Pumpspeicher': 'pumped storage',
    'Kohle und Biomasse': 'Coal and biomass', 'Zweijähriger Versuch': 'Two-year trial', '15 % der Kohle': '15% of the coal',
    'sollen durch Biomasse ersetzt werden': 'to be replaced by biomass', 'Termin für den Kohleausstieg?': 'Date for the coal phase-out?',
    "L'Express: kein fester Termin": "L'Express: no fixed date", 'EDB: 2030': 'EDB: 2030', 'Offen bleibt': 'Still open',
    '10. Dezember': '10 December', 'Kehren die Einheiten aus der Wartung zurück?': 'Will the units return from maintenance?',
    'Zweiter Ausfall': 'Second outage', 'Reicht die Reserve, wenn ein weiterer Block ausfällt?':
    'Is the reserve enough if another unit fails?', 'Sommer 2027': 'Summer 2027',
    'Wird die Leistung rechtzeitig erreicht?': 'Will the capacity be reached in time?',
    'Speicher, Solar, Sparen': 'Storage, solar, saving', 'Wie weit helfen sie?': 'How far will they help?',
    'Passen Angebot und Bedarf zusammen?': 'Do supply and demand match?', 'Angebot': 'Supply', 'Bedarf': 'Demand',
    'abends, wenn alle Klimaanlagen laufen': 'in the evening, when all air conditioners run',
    'DOSSIER: STROM UND CEB · STAND 2.12.2026': 'EXPLAINER: ELECTRICITY AND THE CEB · AS OF 2 DEC 2026',
    'Alle Quellen, Hintergründe und neue Meldungen': 'All sources, background and latest news',
    'ZUM DOSSIER': 'TO THE EXPLAINER', 'Dossier': 'Explainer', 'Défi Media': 'Défi Media',
}

UI_FR: dict[str, str] = {
    'STROMNETZ MAURITIUS': "RÉSEAU ÉLECTRIQUE DE MAURICE", 'GELBE': 'ALERTE', 'ALARMSTUFE': 'JAUNE',
    '2. DEZEMBER 2026': '2 DÉCEMBRE 2026', 'Abschaltungen: bisher keine': "Coupures : aucune jusqu'ici",
    'Warum wird der Strom knapp?': "Pourquoi l'électricité manque-t-elle ?", 'Woher kommt er überhaupt?': "D'où vient-elle ?",
    'STAND: ANFANG DEZEMBER 2026': 'SITUATION DÉBUT DÉCEMBRE 2026', 'INSELNETZ': 'RÉSEAU INSULAIRE',
    'kein Kabel zum Nachbarland': 'aucun câble vers un voisin', 'Lastspitze': 'Pointe de demande',
    'eigene Kraftwerke decken jede Spitze': 'ses propres centrales couvrent chaque pointe',
    'Woher kommt der Strom?': "D'où vient l'électricité ?",
    'GESCHÄFTSJAHR BIS 30. JUNI 2024': "EXERCICE CLOS LE 30 JUIN 2024", 'vom CEB selbst erzeugt': 'produits par le CEB lui-même',
    '4 Wärmekraftwerke': '4 centrales thermiques', '10 Wasserkraftwerke': '10 centrales hydroélectriques',
    'von privaten Erzeugern gekauft': 'achetés à des producteurs privés', 'Den Großteil des Stroms': "L'ESSENTIEL DE L'ÉLECTRICITÉ",
    'Schweröl': 'Fioul lourd', 'Kohle': 'Charbon', 'Bagasse': 'Bagasse',
    'Rückstand des Zuckerrohrs': 'résidu de la canne', 'private Kraftwerke · Erntezeit': 'centrales privées · récolte',
    'auch private Kraftwerke, sonst': 'aussi centrales privées, sinon', 'ANTEIL AM STROM, LAUT CEB': "PART DE L'ÉLECTRICITÉ, SELON LE CEB",
    'Wasserkraft': 'Hydroélectricité', 'Solar + Wind': 'Solaire + éolien', 'über 120 MW': 'plus de 120 MW',
    'installiert (EDB)': 'installés (EDB)', 'installiert (Mitte 2024)': 'installée (mi-2024)',
    'am Abend verfügbar': 'disponible le soir', 'weniger': 'moins', 'Wartung': 'Maintenance', 'Ausfall': 'Panne',
    'schematisch, ohne Zahlenangabe': 'schématique, sans chiffres', 'Stromnetz im Sommer': "Le réseau en été",
    'Verfügbare Leistung': 'Puissance disponible', 'Spitzenbedarf': 'Demande de pointe', 'Reserve': 'Réserve',
    'Stromverbrauch im Tagesverlauf': "Consommation d'électricité au fil de la journée", 'Uhr': 'h', 'Spitze': 'Pointe',
    '18–21 Uhr: Strom sparen': '18–21 h : économiser', 'schematisch, nicht gemessen': 'schématique, non mesuré',
    'Zuwachs des Bedarfs gegenüber dem Vorjahr': "Hausse de la demande par rapport à l'année précédente",
    'Zuletzt': 'Récemment', 'Üblich pro Jahr': 'Habituel par an',
    'Als Treiber gelten vor allem Klimaanlagen': 'Les climatiseurs sont le principal moteur',
    'Große Einheiten fehlten': 'De grandes unités ont fait défaut', 'OKT. 2025': 'OCT. 2025', '19. NOV. 2026': '19 NOV. 2026',
    'mehrere Motoren fallen aus': 'plusieurs moteurs en panne', 'Block im Kraftwerk Nicolay': 'Groupe de la centrale de Nicolay',
    'fällt aus': 'en panne', 'Die Warnstufen des CEB': "Les niveaux d'alerte du CEB", 'GELB': 'JAUNE', 'Reserve knapp': 'Réserve serrée',
    'ROT': 'ROUGE', 'Abschaltungen einzelner Gebiete drohen': 'Coupures dans certaines zones',
    '20. November: Gelb ausgelöst': '20 novembre : jaune déclenché', 'Abschaltungen: keine': 'Coupures : aucune',
    '2. Dezember': '2 décembre', 'bleibt bei Gelb': 'reste au jaune', 'NACHMITTAG': 'APRÈS-MIDI',
    'Nachfrage erwartet': 'de demande attendue', 'ABEND': 'SOIRÉE', 'Motor in Saint-Louis, bei Bedarf': 'moteur à Saint-Louis, si besoin',
    'Hotels in der Laststeuerung': 'hôtels dans le pilotage de la demande', 'stärken die Reserve': 'renforcent la réserve',
    'in Wartung': 'en maintenance', 'Saint-Louis': 'Saint-Louis', 'zurück bis 10. Dezember': "de retour d'ici le 10 décembre",
    'Wie ernst ist die Lage?': 'Quelle est la gravité de la situation ?', 'CEB-Generaldirektor': 'Directeur général du CEB',
    'sieht ausreichend Kapazität, schwierig werde es nur bei einem großen Ausfall':
    "estime la capacité suffisante, la difficulté n'apparaîtrait qu'en cas de grosse panne",
    'Fachleute und Presse': 'Experts et presse',
    'weisen darauf hin: Die volle Leistung ist bei Lastspitzen möglicherweise nicht in Betrieb':
    "soulignent que la pleine puissance n'est peut-être pas en service aux pointes",
    'Wie geht es weiter?': 'Et ensuite ?', 'Verfügbar im Sommer 2026/27': 'Disponible été 2026/27',
    'Zeitplan gilt als knapp': 'Calendrier jugé serré', 'Ziel Sommer 2027': 'Objectif été 2027',
    'Ziel: Anteil erneuerbarer Energien': "Objectif : part des énergies renouvelables", 'bisher': 'avant',
    'bis 2030': "d'ici 2030", '2021–2022 angehoben': 'relevé en 2021–2022', 'Plan: Ausstieg aus der Kohle': 'Prévu : sortie du charbon',
    'Ausbau der erneuerbaren Energien': 'Développer les énergies renouvelables', 'Solar + Batteriespeicher': 'Solaire + batteries',
    'in Planung (EDB)': 'prévu (EDB)', 'Anteil erneuerbarer Energien': 'Part des énergies renouvelables', 'über 40 %': 'plus de 40 %',
    'Kleinere Vorhaben': 'Projets plus petits', 'Batteriespeicher': 'stockage par batteries', 'intelligente Stromzähler': 'compteurs intelligents',
    'Machbarkeitsstudien': 'Études de faisabilité', 'Windkraft auf See': 'éolien en mer',
    'schwimmende Solaranlagen': 'solaire flottant', 'Pumpspeicher': 'pompage-turbinage',
    'Kohle und Biomasse': 'Charbon et biomasse', 'Zweijähriger Versuch': 'Essai de deux ans', '15 % der Kohle': '15 % du charbon',
    'sollen durch Biomasse ersetzt werden': 'à remplacer par de la biomasse', 'Termin für den Kohleausstieg?': 'Date de sortie du charbon ?',
    "L'Express: kein fester Termin": "L'Express : pas de date ferme", 'EDB: 2030': 'EDB : 2030', 'Offen bleibt': 'Questions ouvertes',
    '10. Dezember': '10 décembre', 'Kehren die Einheiten aus der Wartung zurück?': 'Les unités reviendront-elles de maintenance ?',
    'Zweiter Ausfall': 'Deuxième panne', 'Reicht die Reserve, wenn ein weiterer Block ausfällt?':
    'La réserve suffira-t-elle en cas de nouvelle panne ?', 'Sommer 2027': 'Été 2027',
    'Wird die Leistung rechtzeitig erreicht?': 'La puissance sera-t-elle atteinte à temps ?',
    'Speicher, Solar, Sparen': 'Stockage, solaire, économies', 'Wie weit helfen sie?': "Jusqu'où aideront-ils ?",
    'Passen Angebot und Bedarf zusammen?': "L'offre et la demande concordent-elles ?", 'Angebot': 'Offre', 'Bedarf': 'Demande',
    'abends, wenn alle Klimaanlagen laufen': 'le soir, quand tous les climatiseurs tournent',
    'DOSSIER: STROM UND CEB · STAND 2.12.2026': 'DOSSIER : ÉLECTRICITÉ ET CEB · SITUATION AU 2.12.2026',
    'Alle Quellen, Hintergründe und neue Meldungen': 'Toutes les sources, le contexte et les dernières informations',
    'ZUM DOSSIER': 'VOIR LE DOSSIER', 'Dossier': 'Dossier', 'Défi Media': 'Défi Media',
}
UI: dict[str, dict[str, str]] = {'en': UI_EN, 'fr': UI_FR}

VORSCHAU['en'] = {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Why is the', 'electricity', 'running short?'],
                  'zahl': '10 MW', 'zahl_text': 'summer reserve', 'stand': 'AS OF DEC 2026', 'foto': ''}
VORSCHAU['fr'] = {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Pourquoi', "l'électricité", 'manque-t-elle ?'],
                  'zahl': '10 MW', 'zahl_text': "de réserve l'été", 'stand': 'SITUATION : DÉC. 2026', 'foto': ''}
YOUTUBE['en'] = {
    'datei': 'lernvideo-strom-en',
    'titel': 'Why is electricity running short in Mauritius? Generation, reserve and expansion (Dec 2026) | Gazet Morisyen explains',
    'text': ('On 2 December 2026 the CEB put the Mauritian grid on yellow alert again. We explain where the '
             'electricity comes from (CEB and private producers, heavy fuel oil, coal, bagasse, hydropower, solar and '
             'wind), why the summer reserve is only around 10 megawatts, what the alert levels mean, which units '
             'have failed and how the expansion of renewable energy is meant to continue.\n\n'
             'As of 2 December 2026. All figures, sources and latest news in our explainer:\n'
             f'{DOSSIER_URL}'),
    'quellen': 'Sources',
    'foto': '',
    'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
    'tags': ['Mauritius', 'electricity', 'CEB', 'power supply', 'renewable energy', 'solar', 'coal',
             'air conditioning', 'explainer', 'Gazet Morisyen'],
    'untertitel': 'English',
}
YOUTUBE['fr'] = {
    'datei': 'lernvideo-strom-fr',
    'titel': "Pourquoi l'électricité manque-t-elle à Maurice ? Production, réserve et développement (déc. 2026) | Gazet Morisyen explique",
    'text': ("Le 2 décembre 2026, le CEB a de nouveau placé le réseau mauricien en alerte jaune. Nous expliquons d'où "
             "vient l'électricité (CEB et producteurs privés, fioul lourd, charbon, bagasse, hydroélectricité, solaire "
             "et éolien), pourquoi la réserve estivale n'est que d'environ 10 mégawatts, ce que signifient les niveaux "
             "d'alerte, quelles unités sont tombées en panne et comment le développement des énergies renouvelables "
             "doit se poursuivre.\n\n"
             'Situation au 2 décembre 2026. Chiffres, sources et dernières informations dans notre dossier :\n'
             f'{DOSSIER_URL}'),
    'quellen': 'Sources',
    'foto': '',
    'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
    'tags': ['Maurice', 'électricité', 'CEB', 'approvisionnement en électricité', 'énergies renouvelables', 'solaire',
             'charbon', 'climatisation', 'explication', 'Gazet Morisyen'],
    'untertitel': 'Français',
}
