"""
Lernvideo „Warum werden die Dorfratswahlen verschoben?“ (Dossier dorfratswahlen, Stand 5.12.2026).
Grundlage ist allein das Dossier. Gebaut mit dem Baukasten lernvideo.py; Zeichenhelfer teils aus lernvideos/strom.py.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image, ImageDraw

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import B, HELL, L, ROT, Szene, T, WASSER, leinwand, phase, runde_box, text, zahl_de, zu_pil
from lernvideos.strom import (GELB, GELB_PIL, MINT_PIL, ROT_PIL, absatz, etikett, haken, kasten, kreuz, passend, pz,
                              saeulen, zwei_karten)

STAMM = 'lernvideo-dorfratswahlen'
STAND_DATUM = dt.date(2026, 12, 5)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/dorfratswahlen'

# Einsatzzeiten der Grafiken je Szene (Sekunden ab Szenenbeginn, an der deutschen Tonspur); lernvideo.T bildet sie über
# ANKER auf EN/FR ab.
CUES: dict[int, list[float]] = {
    1: [0.5, 4.9, 5.7, 10.2],
    2: [0.5, 4.9, 6.4, 8.1],
    3: [0.9, 1.7, 2.5, 3.6, 4.4, 5.5],
    4: [0.5, 0.8, 1.4, 3.2],
    5: [0.5, 2.0, 9.5],
    6: [0.5, 1.9, 4.6],
    7: [1.0, 2.7, 5.4, 9.0, 10.5],
    8: [0.5, 0.8, 5.4, 7.6, 9.8, 13.3],
    9: [0.8, 2.4, 5.0],
    10: [0.5, 1.3, 10.4],
    11: [0.5, 0.5, 1.7],
    12: [0.5, 3.5, 10.8],
    13: [0.5, 4.4, 6.2, 7.9, 9.3, 13.3, 16.6],
    14: [0.5, 5.3, 7.0],
    15: [0.5, 1.9, 7.8, 10.5],
    17: [0.5, 3.8, 0.9, 5.6],
}


def Z(s: Szene, i: int) -> float:
    return T(s, CUES[s.nr][i])


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    return zu_pil(fl)


def titel(bild: Image.Image, inhalt: str, t: float, start: float, y: int = 150, farbe=es.WEISS) -> None:
    passend(bild, (B / 2, y), L(inhalt), 1700, 64, farbe, 'ma', phase(t, start, 0.5))


# ----------------------------------------------------------------- Zeichenhilfen

def urne(c: cairo.Context, x: float, y: float, g: float, a: float, zettel: float = 1.0) -> None:
    """Wahlurne mit Stimmzettel; x = Mitte, y = Oberkante der Urne, g = Breite."""
    if a <= 0:
        return
    c.save()
    if zettel > 0:
        c.set_source_rgba(1, 1, 1, 0.95 * a)
        hub = g * 0.34 * (1 - zettel)
        c.rectangle(x - g * 0.18, y - g * 0.42 - hub, g * 0.36, g * 0.46)
        c.fill()
        c.set_source_rgba(*lv.NAVY, 0.6 * a)
        c.set_line_width(g * 0.03)
        for i in range(2):
            c.move_to(x - g * 0.10, y - g * 0.30 - hub + i * g * 0.09)
            c.line_to(x + g * 0.10, y - g * 0.30 - hub + i * g * 0.09)
            c.stroke()
    c.set_source_rgba(*HELL, 0.95 * a)
    runde_box(c, x - g / 2, y, g, g * 0.72, g * 0.05)
    c.fill()
    c.set_source_rgba(*lv.NAVY, a)
    runde_box(c, x - g * 0.26, y + g * 0.06, g * 0.52, g * 0.045, g * 0.02)
    c.fill()
    c.restore()


def haus(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=HELL) -> None:
    """Kleines Haus (Dorfrat); x = Mitte, y = Firsthöhe, g = Breite."""
    if a <= 0:
        return
    c.set_source_rgba(*farbe, a)
    c.move_to(x, y)
    c.line_to(x + g * 0.6, y + g * 0.45)
    c.line_to(x - g * 0.6, y + g * 0.45)
    c.close_path()
    c.fill()
    c.rectangle(x - g * 0.42, y + g * 0.45, g * 0.84, g * 0.55)
    c.fill()


def symbol_aufgabe(c: cairo.Context, art: str, x: float, y: float, g: float, a: float) -> None:
    """Symbole der Aufgaben; x, y = Mitte, g = Größe."""
    if a <= 0:
        return
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if art == 'strasse':
        c.set_source_rgba(*HELL, 0.9 * a)
        c.move_to(x - g * 0.5, y + g * 0.5)
        c.line_to(x - g * 0.14, y - g * 0.5)
        c.line_to(x + g * 0.14, y - g * 0.5)
        c.line_to(x + g * 0.5, y + g * 0.5)
        c.close_path()
        c.fill()
        c.set_source_rgba(*lv.NAVY, a)
        c.set_line_width(g * 0.06)
        for k in range(3):
            c.move_to(x, y - g * 0.36 + k * g * 0.32)
            c.line_to(x, y - g * 0.22 + k * g * 0.32)
            c.stroke()
    elif art == 'graben':
        c.set_source_rgba(*HELL, 0.9 * a)
        c.set_line_width(g * 0.10)
        c.move_to(x - g * 0.5, y - g * 0.2)
        c.line_to(x - g * 0.28, y - g * 0.2)
        c.line_to(x - g * 0.16, y + g * 0.3)
        c.line_to(x + g * 0.16, y + g * 0.3)
        c.line_to(x + g * 0.28, y - g * 0.2)
        c.line_to(x + g * 0.5, y - g * 0.2)
        c.stroke()
        c.set_source_rgba(*WASSER, a)
        c.set_line_width(g * 0.08)
        c.move_to(x - g * 0.12, y + g * 0.12)
        c.curve_to(x - g * 0.04, y + g * 0.04, x + g * 0.04, y + g * 0.20, x + g * 0.12, y + g * 0.12)
        c.stroke()
    elif art == 'muell':
        c.set_source_rgba(*HELL, 0.9 * a)
        runde_box(c, x - g * 0.30, y - g * 0.28, g * 0.60, g * 0.78, g * 0.06)
        c.fill()
        runde_box(c, x - g * 0.38, y - g * 0.44, g * 0.76, g * 0.11, g * 0.04)
        c.fill()
        c.set_source_rgba(*lv.NAVY, a)
        c.set_line_width(g * 0.05)
        for k in (-1, 0, 1):
            c.move_to(x + k * g * 0.15, y - g * 0.14)
            c.line_to(x + k * g * 0.15, y + g * 0.36)
            c.stroke()
    elif art == 'saal':
        haus(c, x, y - g * 0.5, g * 0.9, 0.9 * a)
        c.set_source_rgba(*lv.NAVY, a)
        c.rectangle(x - g * 0.10, y + g * 0.10, g * 0.20, g * 0.30)
        c.fill()
    else:  # Gemeinschaftsprojekte: drei Personen
        c.set_source_rgba(*HELL, 0.9 * a)
        for k in (-1, 0, 1):
            xx = x + k * g * 0.32
            c.arc(xx, y - g * 0.22, g * 0.12, 0, 2 * math.pi)
            c.fill()
            runde_box(c, xx - g * 0.14, y - g * 0.05, g * 0.28, g * 0.45, g * 0.10)
            c.fill()
    c.restore()


def dokument(c: cairo.Context, x: float, y: float, b: float, h: float, a: float, farbe=(1, 1, 1)) -> None:
    """Gesetzestext als Blatt mit Zeilen; x, y = linke obere Ecke."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*farbe, 0.92 * a)
    runde_box(c, x, y, b, h, 12)
    c.fill()
    c.set_source_rgba(*lv.NAVY, 0.5 * a)
    c.set_line_width(8)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, anteil in enumerate((0.5, 0.74, 0.74, 0.74, 0.6)):
        yy = y + h * (0.18 + i * 0.14)
        c.move_to(x + b * 0.13, yy)
        c.line_to(x + b * (0.13 + anteil), yy)
        c.stroke()
    c.restore()


def pfeil(c: cairo.Context, x0: float, y: float, x1: float, a: float, farbe=HELL) -> None:
    if a <= 0:
        return
    xe = x0 + (x1 - x0) * a
    c.set_source_rgba(*farbe, 0.9)
    c.set_line_width(10)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x0, y)
    c.line_to(xe, y)
    c.stroke()
    c.move_to(xe - 26, y - 22)
    c.line_to(xe, y)
    c.line_to(xe - 26, y + 22)
    c.stroke()


# Fristen-Grafik (Szenen 7 und 8): Achse in Tagen ab Mandatsende am 22.11.2026
ACHSE_X0, ACHSE_X1, ACHSE_TAGE = 200, 1720, 290


def tag_x(tage: float) -> float:
    return ACHSE_X0 + (ACHSE_X1 - ACHSE_X0) * tage / ACHSE_TAGE


def fristen(c: cairo.Context, y: float, a_achse: float, a60: float, a150: float, a240: float = 0.0,
            a_aug: float = 0.0, blass: float = 1.0) -> None:
    """Zeitachse mit Fristbalken: 60 Tage (Ausschreibung), 150 Tage (Wahl), 240 Tage (Entwurf), August 2027."""
    if a_achse > 0:
        c.set_source_rgba(1, 1, 1, 0.6 * a_achse)
        c.set_line_width(4)
        c.move_to(ACHSE_X0, y)
        c.line_to(ACHSE_X0 + (ACHSE_X1 - ACHSE_X0) * a_achse, y)
        c.stroke()
        c.set_source_rgba(*GELB, a_achse)
        c.arc(ACHSE_X0, y, 16, 0, 2 * math.pi)
        c.fill()
    for tage, a, farbe, dy in ((60, a60, WASSER, -150), (150, a150, WASSER, -60)):
        if a > 0:
            c.set_source_rgba(*farbe, 0.9 * blass)
            runde_box(c, ACHSE_X0, y + dy, (tag_x(tage) - ACHSE_X0) * a + 0.01, 56, 12)
            c.fill()
    if a240 > 0:
        c.set_source_rgba(*ROT, 0.95)
        runde_box(c, ACHSE_X0, y + 40, (tag_x(240) - ACHSE_X0) * a240 + 0.01, 56, 12)
        c.fill()
    if a_aug > 0:
        c.set_source_rgba(*ROT, 0.35 * a_aug)
        c.rectangle(tag_x(252), y + 40, tag_x(282) - tag_x(252), 56)
        c.fill()
        c.set_source_rgba(*ROT, a_aug)
        c.set_line_width(6)
        c.move_to(tag_x(282), y - 170)
        c.line_to(tag_x(282), y + 110)
        c.stroke()


# ----------------------------------------------------------------- Szene 1: Titel

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, Z(s, 0), 0.6)
    for i in range(5):  # Dorf: Häuserreihe
        haus(c, 250 + i * 150, 640 - (i % 2) * 30, 110, a * 0.55)
    ua = phase(t, Z(s, 1), 0.6)
    urne(c, 550, 300, 230, ua, zettel=phase(t, Z(s, 1) + 0.3, 0.9) * 0.55)
    pa = phase(t, Z(s, 2), 0.4)
    if pa > 0:  # Pause-Zeichen: später
        c.set_source_rgba(*ROT, pa)
        for dx in (-34, 14):
            runde_box(c, 790 + dx, 340, 22, 90, 8)
            c.fill()
    bild = zu_pil(fl)
    passend(bild, (1000, 330), L('Dorfratswahlen'), 800, 110, es.WEISS, 'la', a)
    passend(bild, (1000, 480), L('Warum wird später gewählt?'), 800, 60, GELB_PIL, 'la', pa)
    etikett(bild, (1004, 620), 'STAND: ANFANG DEZEMBER 2026', 30, es.HELLBLAU, phase(t, Z(s, 3), 0.6), 'la')
    return bild


# ----------------------------------------------------------------- Szene 2: 130 Räte, 9 Mitglieder, 1.170

def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    xs = (430, 960, 1490)
    ps = [phase(t, Z(s, i + 1), 0.6) for i in range(3)]
    for x, p, farbe in zip(xs, ps, (WASSER, WASSER, GELB)):
        kasten(c, x - 230, 330, 460, 400, p, farbe)
    bild = zu_pil(fl)
    titel(bild, 'Die unterste gewählte Ebene des Staates', t, Z(s, 0))
    werte = ('130', '9', zahl_de(1170, 0))
    namen = ('Dorfräte', 'Mitglieder je Rat', 'Ratsmitglieder')
    for x, p, w, n, farbe in zip(xs, ps, werte, namen, (es.WEISS, es.WEISS, GELB_PIL)):
        passend(bild, (x, 400), w, 400, 150, farbe, 'ma', p)
        passend(bild, (x, 620), L(n), 400, 42, es.HELLBLAU, 'ma', p, schrift=es.text_schrift)
    text(bild, (695, 470), '×', es.titel_schrift(110), es.HELLBLAU, 'ma', ps[1])
    text(bild, (1225, 470), '=', es.titel_schrift(110), es.HELLBLAU, 'ma', ps[2])
    return bild


# ----------------------------------------------------------------- Szene 3: Aufgaben

def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    arten = ('strasse', 'graben', 'muell', 'saal', 'projekte')
    namen = ('Straßen', 'Gräben', 'Müllabfuhr', 'Gemeindehäuser', 'Kleine Projekte')
    b, abstand = 320, 30
    x0 = (B - (5 * b + 4 * abstand)) / 2
    ps = [phase(t, Z(s, i + 1), 0.5) for i in range(5)]
    for i, (art, p) in enumerate(zip(arten, ps)):
        kasten(c, x0 + i * (b + abstand), 330, b, 420, p, WASSER)
        symbol_aufgabe(c, art, x0 + i * (b + abstand) + b / 2, 500, 170, p)
    bild = zu_pil(fl)
    titel(bild, 'Wofür die Dorfräte zuständig sind', t, Z(s, 0))
    for i, (n, p) in enumerate(zip(namen, ps)):
        passend(bild, (x0 + i * (b + abstand) + b / 2, 650), L(n), b - 40, 40, es.WEISS, 'ma', p)
    return bild


# ----------------------------------------------------------------- Szene 4: Dorfräte wählen Distriktsräte

def szene_04(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa = phase(t, Z(s, 1), 0.9)
    n = 0
    for zeile in range(10):
        for spalte in range(13):
            if n / 130 < pa:
                haus(c, 190 + spalte * 52, 330 + zeile * 50, 30, 0.85)
            n += 1
    pfeil(c, 930, 570, 1130, phase(t, Z(s, 2), 0.6))
    pb = phase(t, Z(s, 3), 0.6)
    for i in range(7):
        x = 1250 + (i % 4) * 130 + (65 if i >= 4 else 0)
        y = 420 + (i // 4) * 170
        if pb > 0:
            c.set_source_rgba(*GELB, pb)
            runde_box(c, x - 48, y, 96, 96, 14)
            c.fill()
    bild = zu_pil(fl)
    titel(bild, 'Die Dorfräte wählen die Distriktsräte', t, Z(s, 0))
    passend(bild, (500, 870), L('130 Dorfräte'), 640, 52, es.WEISS, 'ma', phase(t, Z(s, 1), 0.5))
    passend(bild, (1445, 870), L('7 Distriktsräte'), 520, 52, GELB_PIL, 'ma', pb)
    return bild


# ----------------------------------------------------------------- Szene 5: lose Listen, Stimmungstest

def szene_05(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Kaum Parteien, trotzdem politisch',
                       [('Wer antritt', 'Parteien treten selten offen an. Meist kandidieren lose Listen und '
                                        'örtliche Gruppen.'),
                        ('Wie die Wahl gelesen wird', 'Als erster größerer Stimmungstest für die Regierung seit dem '
                                                      'Machtwechsel Ende 2024.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


# ----------------------------------------------------------------- Szene 6: letzte Wahl, Mandatsende

def szene_06(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    y = 560
    lauf = phase(t, Z(s, 1), 2.0)
    c.set_source_rgba(1, 1, 1, 0.6)
    c.set_line_width(5)
    c.move_to(330, y)
    c.line_to(330 + 1260 * lauf, y)
    c.stroke()
    pa, pb = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5)
    urne(c, 330, y - 250, 150, pa)
    c.set_source_rgba(*WASSER, pa)
    c.arc(330, y, 20, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(*ROT, pb)
    c.arc(1590, y, 20, 0, 2 * math.pi)
    c.fill()
    kreuz(c, 1590, y - 190, 110, pb)
    bild = zu_pil(fl)
    titel(bild, 'Sechs Jahre nach der letzten Wahl', t, Z(s, 0))
    passend(bild, (330, y + 50), L('November 2020'), 520, 56, es.WEISS, 'ma', pa)
    etikett(bild, (330, y + 130), 'LETZTE DORFRATSWAHL', 28, es.HELLBLAU, pa)
    passend(bild, (1590, y + 50), L('22. November 2026'), 560, 56, ROT_PIL, 'ma', pb)
    etikett(bild, (1590, y + 130), 'MANDAT ENDET', 28, es.HELLBLAU, pb)
    return bild


# ----------------------------------------------------------------- Szene 7: Fristen nach geltendem Gesetz

FRIST_Y = 640


def frist_texte(bild: Image.Image, a0: float, a60: float, a150: float, blass: bool = False) -> None:
    farbe = es.HELLBLAU if blass else es.WEISS
    etikett(bild, (ACHSE_X0, FRIST_Y + 150), 'MANDATSENDE 22.11.2026', 24, GELB_PIL, a0, 'la')
    text(bild, (ACHSE_X0 + 20, FRIST_Y - 122), L('60 Tage'), es.titel_schrift(34), es.NAVY, 'lm', a60)
    text(bild, (tag_x(60) + 24, FRIST_Y - 122), L('Ausschreibung bis 20. Januar 2027'), es.titel_schrift(36), farbe, 'lm',
         a60)
    text(bild, (ACHSE_X0 + 20, FRIST_Y - 32), L('150 Tage'), es.titel_schrift(34), es.NAVY, 'lm', a150)
    text(bild, (tag_x(150) + 24, FRIST_Y - 32), L('Wahl bis 21. April 2027'), es.titel_schrift(36), farbe, 'lm', a150)


def szene_07(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a0 = phase(t, Z(s, 0), 0.8)
    a60, a150 = phase(t, Z(s, 1), 0.9), phase(t, Z(s, 3), 0.9)
    fristen(c, FRIST_Y, a0, a60, a150)
    bild = zu_pil(fl)
    titel(bild, 'Das geltende Gesetz', t, Z(s, 0))
    frist_texte(bild, a0, phase(t, Z(s, 2), 0.5), phase(t, Z(s, 4), 0.5))
    if a60 > 0 and phase(t, Z(s, 2), 0.5) <= 0:
        text(bild, (ACHSE_X0 + 20, FRIST_Y - 122), L('60 Tage'), es.titel_schrift(34), es.NAVY, 'lm', a60)
    if a150 > 0 and phase(t, Z(s, 4), 0.5) <= 0:
        text(bild, (ACHSE_X0 + 20, FRIST_Y - 32), L('150 Tage'), es.titel_schrift(34), es.NAVY, 'lm', a150)
    return bild


# ----------------------------------------------------------------- Szene 8: der Entwurf, 240 Tage, August 2027

def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a240 = phase(t, Z(s, 3), 1.2)
    aug = phase(t, Z(s, 5), 0.6)
    fristen(c, FRIST_Y, 1.0, 1.0, 1.0, a240, aug, blass=1 - 0.55 * phase(t, Z(s, 2), 0.6))
    bild = zu_pil(fl)
    titel(bild, 'Der Entwurf vom 4. Dezember 2026', t, Z(s, 1), farbe=ROT_PIL)
    frist_texte(bild, 1.0, 1.0, 1.0, blass=phase(t, Z(s, 2), 0.6) > 0.5)
    text(bild, (ACHSE_X0 + 20, FRIST_Y + 68), L('240 Tage für die Ausschreibung'), es.titel_schrift(34), es.WEISS, 'lm',
         a240)
    etikett(bild, (ACHSE_X0 + 520, FRIST_Y + 150), 'EINMALIG, NUR FÜR DIESE WAHL', 24, ROT_PIL, phase(t, Z(s, 4), 0.5),
            'la')
    passend(bild, (tag_x(282) - 20, FRIST_Y - 230), L('Wahl spätestens August 2027'), 760, 44, ROT_PIL, 'ra', aug)
    return bild


# ----------------------------------------------------------------- Szene 9: Begründung der Regierung

def szene_09(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa = phase(t, Z(s, 1), 0.6)
    dokument(c, 380, 330, 320, 400, pa)
    pfeil(c, 800, 530, 1080, phase(t, Z(s, 2), 0.6))
    pb = phase(t, Z(s, 2) + 0.3, 0.6)
    urne(c, 1370, 430, 300, pb, zettel=0.55)
    bild = zu_pil(fl)
    titel(bild, 'Die Begründung der Regierung', t, Z(s, 0))
    passend(bild, (540, 780), L('Neues Kommunalgesetz'), 560, 46, GELB_PIL, 'ma', pa)
    passend(bild, (1370, 780), L('Wahl nach neuem Rahmen'), 620, 46, es.WEISS, 'ma', pb)
    etikett(bild, (1370, 850), 'NACH MÖGLICHKEIT', 26, es.HELLBLAU, pb)
    return bild


# ----------------------------------------------------------------- Szene 10: Inhalte der Reform

def szene_10(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Was die Reform bringen soll',
                       [('Mehr eigene Einnahmen', 'Grundsteuern auf Zweit-, Gewerbe- und Industrieimmobilien. '
                                                  'Hauptwohnsitze bleiben befreit.'),
                        ('Mehr online', 'Mehr Verwaltungsleistungen der Kommunen im Netz.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


# ----------------------------------------------------------------- Szene 11: zwei Gesetzentwürfe

def szene_11(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa, pb = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5)
    kasten(c, 260, 310, 1400, 240, pa, ROT)
    kasten(c, 260, 610, 1400, 240, pb, GELB)
    haken(c, 1540, 440, 70, pa)
    bild = zu_pil(fl)
    titel(bild, 'Zwei Gesetzentwürfe', t, Z(s, 0))
    for y, p, nr, kopf, zeile in ((310, pa, '1', 'Längere Frist für die Ausschreibung', 'Am 4. Dezember vom Ministerrat gebilligt'),
                                  (610, pb, '2', 'Neues Kommunalgesetz', 'Folgt erst nach Beratungen mit den Beteiligten')):
        text(bild, (350, y + 130), nr, es.titel_schrift(120), es.HELLBLAU, 'mm', p)
        passend(bild, (460, y + 95), L(kopf), 1000, 52, es.WEISS, 'lm', p)
        passend(bild, (460, y + 165), L(zeile), 1000, 36, es.HELLBLAU, 'lm', p, schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 12: Kritik

def szene_12(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Die Kritik',
                       [('Regierungsgegner', 'Die Regierung fürchte die Wahl und wolle Zeit gewinnen (laut einem '
                                             'Kommentar in L’Express).'),
                        ('Analyse von ION News', 'Die Verschiebung sei nicht akzeptabler, nur weil sie als Ausnahme '
                                                 'gilt.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


# ----------------------------------------------------------------- Szene 13: Vorgeschichte in den Städten

def szene_13(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    y = 520
    jahre = (('2015', 0, WASSER), ('2021', 2, ROT), ('2022', 3, ROT), ('2023', 4, ROT), ('Mai 2025', 5, WASSER))
    xs = (300, 760, 1000, 1240, 1620)
    a0 = phase(t, Z(s, 1), 1.0)
    c.set_source_rgba(1, 1, 1, 0.6)
    c.set_line_width(5)
    c.move_to(xs[0], y)
    c.line_to(xs[0] + (xs[-1] - xs[0]) * a0, y)
    c.stroke()
    ps = []
    for (name, cue, farbe), x in zip(jahre, xs):
        p = phase(t, Z(s, 1) if cue == 0 else Z(s, cue), 0.5)
        ps.append(p)
        c.set_source_rgba(*farbe, p)
        c.arc(x, y, 20, 0, 2 * math.pi)
        c.fill()
        if farbe == ROT:
            kreuz(c, x, y - 130, 80, p)
        elif p > 0:
            urne(c, x, y - 210, 130, p)
    bild = zu_pil(fl)
    titel(bild, 'Auch in den fünf Städten wurde verschoben', t, Z(s, 0))
    for (name, _cue, farbe), x, p in zip(jahre, xs, ps):
        passend(bild, (x, y + 46), L(name), 300, 50, ROT_PIL if farbe == ROT else es.WEISS, 'ma', p)
    etikett(bild, (xs[0], y + 120), 'LETZTE WAHL', 26, es.HELLBLAU, ps[0])
    etikett(bild, (xs[2], y + 120), 'VERTAGT', 26, ROT_PIL, ps[2])
    etikett(bild, (xs[4], y + 120), 'GEWÄHLT', 26, MINT_PIL, ps[4])
    absatz(bild, B / 2, 800, L('Zeitungskommentare erinnern: Die Arbeitspartei (Labour) kritisierte die Verschiebungen damals '
                              'als Opposition.'), 1400, 36, es.HELLBLAU, phase(t, Z(s, 6), 0.6), 50)
    return bild


# ----------------------------------------------------------------- Szene 14: Wahlbeteiligung

def szene_14(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('2015', 35, False), ('2025', 26, True)]
    # gesprochen wird zuerst 2025 (26 Prozent), dann 2015
    lage = saeulen(c, werte, [Z(s, 2), Z(s, 1)], t, 40, 560, 1360, 800, 480)
    bild = zu_pil(fl)
    titel(bild, 'Wahlbeteiligung bei den Kommunalwahlen', t, Z(s, 0))
    for (label, wert, hervor), (xm, yy, p) in zip(werte, lage):
        if p <= 0:
            continue
        text(bild, (xm, yy - 90), pz(wert), es.titel_schrift(70), ROT_PIL if hervor else es.WEISS, 'ma', min(1, p * 2))
        text(bild, (xm, 830), label, es.mono(34, True), es.HELLBLAU, 'ma', min(1, p * 2))
    return bild


# ----------------------------------------------------------------- Szene 15: Was bis zur Wahl gilt

def szene_15(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    zeilen = (('Dorfräte', 'Die bisherigen Mitglieder dürfen ihr Mandat nicht mehr ausüben', False, 1),
              ('Distriktsräte', 'Arbeiten weiter', True, 2),
              ('Grundlegende Dienste', 'Sollen ohne Unterbrechung laufen', True, 3))
    ps = []
    for i, (_k, _z, ok, cue) in enumerate(zeilen):
        p = phase(t, Z(s, cue), 0.5)
        ps.append(p)
        y = 300 + i * 210
        kasten(c, 260, y, 1400, 180, p, WASSER if ok else ROT)
        if ok:
            haken(c, 370, y + 95, 70, p)
        else:
            kreuz(c, 370, y + 95, 70, p)
    bild = zu_pil(fl)
    titel(bild, 'Bis zur Neuwahl', t, Z(s, 0))
    for i, ((kopf, zeile, _ok, _cue), p) in enumerate(zip(zeilen, ps)):
        y = 300 + i * 210
        passend(bild, (490, y + 70), L(kopf), 1100, 50, es.WEISS, 'lm', p)
        passend(bild, (490, y + 130), L(zeile), 1100, 34, es.HELLBLAU, 'lm', p, schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 16: offene Fragen

def szene_16(t: float, s: Szene) -> Image.Image:
    return lv.karten(t, s, [('Der Termin', 'Wann genau wird gewählt?'),
                            ('Das Parlament', 'Wann behandelt die Nationalversammlung den Entwurf?'),
                            ('Das Gesetz', 'Gilt für die Wahl schon das neue Kommunalgesetz?')],
                     L('Offen bleibt'), fragen=True)


# ----------------------------------------------------------------- Szene 17: Abspann

def szene_17(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    bild = zu_pil(fl)
    a = phase(t, Z(s, 0), 0.6)
    if a > 0:
        logo = es.logo_weiss(150)
        logo.putalpha(logo.getchannel('A').point(lambda v: round(v * a)))
        bild.paste(logo, (260, 300), logo)
    text(bild, (440, 330), 'gazet.morisyen.de', es.titel_schrift(96), deckkraft=a)
    passend(bild, (444, 460), L('DOSSIER: DORFRATSWAHLEN · STAND 5.12.2026'), 880, 30, es.HELLBLAU, 'la',
            phase(t, Z(s, 1), 0.5), schrift=lambda g: es.mono(g, True))
    passend(bild, (444, 520), L('Alle Zahlen, Quellen und neue Meldungen'), 880, 38, es.WEISS, 'la',
            phase(t, Z(s, 2), 0.5), schrift=es.text_schrift)
    q = phase(t, Z(s, 3), 0.5)
    if q > 0:
        qr = lv.qr_bild(300, DOSSIER_URL)
        bild.paste(Image.blend(Image.new('RGB', qr.size, es.NAVY), qr, q), (1380, 280))
        text(bild, (1530, 600), L('ZUM DOSSIER'), es.mono(26, True), es.HELLBLAU, 'ma', q)
    return bild


SZENEN = [
    # --- Einstieg
    Szene(1, 'Auf Mauritius gibt es seit Ende November keine Dorfräte mehr. Die neue Wahl soll später kommen als bisher '
             'vorgesehen. Warum? Stand: Anfang Dezember 2026.', 'Dossier', szene_01, pause_nach=1.4),
    # --- Was Dorfräte sind
    Szene(2, 'Die Dorfräte sind die unterste gewählte Ebene des Staates. Es gibt 130 Räte mit jeweils neun Mitgliedern, '
             'zusammen 1.170 Ratsmitglieder.', 'Wikipedia', szene_02),
    Szene(3, 'Sie sind zuständig für Straßen, Abflussgräben, Müllabfuhr, Gemeindehäuser und kleine '
             'Gemeinschaftsprojekte.', 'Dossier', szene_03),
    Szene(4, 'Die Dorfräte wählen außerdem die Vertreter in den sieben Distriktsräten.', 'Dossier', szene_04),
    Szene(5, 'Bei diesen Wahlen treten Parteien selten offen an. Meist kandidieren lose Listen und örtliche '
             'Gruppen. Trotzdem gilt die Wahl als erster größerer Stimmungstest für die Regierung seit dem Machtwechsel '
             'Ende 2024.', "L'Express", szene_05, pause_nach=1.4),
    # --- Fristen
    Szene(6, 'Gewählt wurde zuletzt im November 2020. Am 22. November 2026 endete das Mandat dieser Dorfräte.',
          'Défi Media', szene_06),
    Szene(7, 'Nach dem geltenden Gesetz muss die Wahl binnen 60 Tagen ausgeschrieben werden, also bis zum 20. Januar '
             '2027. Gewählt werden muss bis zum 21. April 2027.', 'Défi Media', szene_07, pause_nach=1.2),
    Szene(8, 'Am 4. Dezember hat der Ministerrat einen Gesetzentwurf gebilligt. Die Frist für die Ausschreibung soll '
             'von 60 auf 240 Tage steigen, einmalig und nur für diese Wahl. Gewählt würde dann spätestens im August '
             '2027.', 'Défi Media, ION News', szene_08, pause_nach=1.4),
    # --- Begründung und Reform
    Szene(9, 'Die Regierung begründet das mit einem neuen Kommunalgesetz. Die Wahl soll nach Möglichkeit schon unter '
             'dem neuen Rahmen stattfinden.', 'Défi Media', szene_09),
    Szene(10, 'Geplant sind mehr eigene Einnahmen der Kommunen, durch Grundsteuern auf Zweit-, Gewerbe- und '
              'Industrieimmobilien. Hauptwohnsitze bleiben befreit. Außerdem soll es mehr Verwaltungsleistungen '
              'online geben.', "L'Express", szene_10),
    Szene(11, 'Der Entwurf für das neue Kommunalgesetz soll erst nach Beratungen mit den Beteiligten folgen.',
          'Défi Media', szene_11, pause_nach=1.4),
    # --- Kritik und Vorgeschichte
    Szene(12, 'Es gibt aber Kritik. Regierungsgegner werfen der Regierung laut einem Kommentar in L\'Express '
              'vor, sie habe Angst vor der Wahl und wolle Zeit gewinnen. Eine Analyse von ION News hält die Verschiebung '
              'nicht für akzeptabler, nur weil sie als Ausnahme gilt.', "L'Express, ION News", szene_12),
    Szene(13, 'Verschoben wurde schon früher. Die Wahlen in den fünf Städten, zuletzt 2015, wurden 2021, 2022 und '
              '2023 vertagt. Sie fanden erst im Mai 2025 statt. Zeitungskommentare erinnern daran, dass die '
              'Arbeitspartei die Verschiebungen damals als Opposition kritisierte.', 'Wikipedia, Dossier', szene_13),
    Szene(14, 'Bei dieser Kommunalwahl im Mai 2025 lag die Wahlbeteiligung bei 26 Prozent, nach 35 Prozent im Jahr '
              '2015.', 'Wikipedia', szene_14, pause_nach=1.4),
    # --- Wie es weitergeht
    Szene(15, 'Bis zur Neuwahl gibt es keine Dorfräte. Die bisherigen Mitglieder dürfen ihr Mandat nicht mehr ausüben. '
              'Die Distriktsräte arbeiten weiter, und die grundlegenden Dienste sollen ohne Unterbrechung laufen.',
          'Défi Media', szene_15),
    Szene(16, 'Wann genau wird gewählt? Wann behandelt die Nationalversammlung den Entwurf? Und gilt für die Wahl schon '
              'das neue Kommunalgesetz?', 'Dossier', szene_16, pause_nach=1.4),
    Szene(17, 'Alle Zahlen, Quellen und neue Meldungen finden Sie im Dossier auf gazet.morisyen.de.', '', szene_17,
          pause_nach=2.5),
]

TEXT_EN: dict[int, str] = {1: 'Since the end of November, Mauritius has had no village councils. The new election is to come later than '
    'planned. Why? As of early December 2026.',
 2: 'The village councils are the lowest elected level of the state. There are 130 councils with nine members each, '
    '1,170 councillors in all.',
 3: 'They are responsible for roads, drainage ditches, refuse collection, village halls and small community projects.',
 4: 'The village councils also elect the representatives on the seven district councils.',
 5: 'Parties rarely stand openly in these elections. Most candidates run on loose lists and local groups. Even so, '
    'the vote is seen as the first major test of opinion for the government since the change of power at the end of '
    '2024.',
 6: 'The last election was held in November 2020. On 22 November 2026, the term of these village councils ended.',
 7: 'Under current law, the election must be called within 60 days, that is by 20 January 2027. Voting must take '
    'place by 21 April 2027.',
 8: 'On 4 December, the Cabinet approved a bill. The deadline for calling the election is to rise from 60 to 240 '
    'days, once only and just for this election. Voting would then take place in August 2027 at the latest.',
 9: 'The government justifies this with a new local government law. If possible, the election should already be held '
    'under the new framework.',
 10: 'The plan is for local authorities to raise more revenue of their own, through property taxes on second homes, '
     'commercial and industrial property. Main residences remain exempt. There are also to be more administrative '
     'services online.',
 11: 'The bill for the new local government law is to follow only after consultations with those concerned.',
 12: "But there is criticism. According to a commentary in L'Express, opponents accuse the government of being "
     'afraid of the election and wanting to gain time. An analysis by ION News says the postponement is no more '
     'acceptable just because it is presented as an exception.',
 13: 'There have been postponements before. The elections in the five towns, last held in 2015, were put off in 2021, '
     '2022 and 2023. They finally took place in May 2025. Newspaper commentaries recall that the Labour Party '
     'criticised the postponements at the time, when it was in opposition.',
 14: 'In that municipal election in May 2025, turnout was 26 per cent, down from 35 per cent in 2015.',
 15: 'Until the new election, there are no village councils. The former members may no longer exercise their '
     'mandate. The district councils continue to work, and basic services are meant to run without interruption.',
 16: 'When exactly will the vote be held? When will the National Assembly debate the bill? And will the new local '
     'government law already apply to this election?',
 17: 'You will find all figures, sources and the latest news in our explainer at gazet.morisyen.de.'}

TEXT_FR: dict[int, str] = {1: "Depuis fin novembre, Maurice n'a plus de conseils de village. Les nouvelles élections doivent avoir lieu plus "
    'tard que prévu. Pourquoi ? Situation début décembre 2026.',
 2: "Les conseils de village sont le premier échelon élu de l'État. Il existe 130 conseils de neuf membres chacun, "
    'soit 1 170 conseillers au total.',
 3: "Ils s'occupent des routes, des drains, du ramassage des ordures, des salles communales et de petits projets "
    'communautaires.',
 4: 'Les conseils de village élisent aussi les représentants aux sept conseils de district.',
 5: 'Les partis se présentent rarement ouvertement à ces élections. Le plus souvent, ce sont des listes informelles '
    'et des groupes locaux qui sont candidats. Le scrutin est pourtant vu comme le premier grand test pour le '
    "gouvernement depuis l'alternance de fin 2024.",
 6: 'Les dernières élections ont eu lieu en novembre 2020. Le 22 novembre 2026, le mandat de ces conseils de village '
    'a pris fin.',
 7: 'Selon la loi en vigueur, les élections doivent être convoquées dans un délai de 60 jours, soit avant le 20 '
    'janvier 2027. Le scrutin doit se tenir au plus tard le 21 avril 2027.',
 8: 'Le 4 décembre, le Conseil des ministres a approuvé un projet de loi. Le délai de convocation doit passer de 60 '
    'à 240 jours, à titre exceptionnel et pour ce seul scrutin. Le vote aurait alors lieu en août 2027 au plus tard.',
 9: 'Le gouvernement invoque une nouvelle loi sur les collectivités locales. Le scrutin devrait, si possible, déjà '
    'se tenir sous ce nouveau cadre.',
 10: 'Il est prévu davantage de recettes propres pour les collectivités, grâce à des taxes foncières sur les '
     'résidences secondaires et les biens commerciaux et industriels. Les résidences principales restent exemptées. '
     'Davantage de services administratifs doivent aussi être proposés en ligne.',
 11: "Le projet de nouvelle loi sur les collectivités locales ne doit suivre qu'après des consultations avec les "
     'parties concernées.',
 12: "Mais il y a des critiques. Selon un commentaire de L'Express, des opposants reprochent au gouvernement d'avoir "
     "peur du scrutin et de vouloir gagner du temps. Une analyse de ION News estime que le report n'est pas plus "
     "acceptable parce qu'il est présenté comme une exception.",
 13: 'Des reports ont déjà eu lieu. Les élections dans les cinq villes, tenues pour la dernière fois en 2015, ont '
     "été reportées en 2021, 2022 et 2023. Elles n'ont eu lieu qu'en mai 2025. Des commentaires de presse rappellent "
     "que le Parti travailliste critiquait alors ces reports, quand il était dans l'opposition.",
 14: 'Lors de ces élections municipales de mai 2025, la participation a été de 26 pour cent, contre 35 pour cent en '
     '2015.',
 15: "D'ici aux nouvelles élections, il n'y a pas de conseils de village. Les anciens membres ne peuvent plus "
     'exercer leur mandat. Les conseils de district continuent de travailler, et les services de base doivent '
     'fonctionner sans interruption.',
 16: "Quand le vote aura-t-il lieu exactement ? Quand l'Assemblée nationale examinera-t-elle le projet de loi ? Et la nouvelle "
     "loi sur les collectivités locales s'appliquera-t-elle déjà à ce scrutin ?",
 17: 'Vous trouverez tous les chiffres, les sources et les dernières informations dans notre dossier sur '
     'gazet.morisyen.de.'}

TEXTE: dict[str, dict[int, str]] = {'en': TEXT_EN, 'fr': TEXT_FR}
# Wort-Anker je Szene (deutsches, englisches, französisches Wort); siehe lernvideos/strom.py
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('später', 'later', 'tard')],
    7: [('60', '60', '60'), ('Januar', 'January', 'janvier'), ('April', 'April', 'avril')],
    8: [('240', '240', '240'), ('einmalig', 'once', 'titre'), ('August', 'August', 'août')],
    13: [('2021,', '2021,', '2021,'), ('2022', '2022', '2022'), ('2023', '2023', '2023'), ('Mai', 'May', 'mai'),
         ('Zeitungskommentare', 'Commentaries', 'commentaires')],
    14: [('26', '26', '26'), ('35', '35', '35')],
    15: [('arbeiten', 'continue', 'continuent'), ('Dienste', 'services', 'services')],
}

UI_EN: dict[str, str] = {'Dorfratswahlen': 'Village council elections',
 'Warum wird später gewählt?': 'Why is the vote being delayed?',
 'STAND: ANFANG DEZEMBER 2026': 'AS OF EARLY DECEMBER 2026',
 'Die unterste gewählte Ebene des Staates': 'The lowest elected level of the state',
 'Dorfräte': 'Village councils',
 'Mitglieder je Rat': 'Members per council',
 'Ratsmitglieder': 'Councillors',
 'Wofür die Dorfräte zuständig sind': 'What the village councils are responsible for',
 'Straßen': 'Roads',
 'Gräben': 'Drains',
 'Müllabfuhr': 'Refuse collection',
 'Gemeindehäuser': 'Village halls',
 'Kleine Projekte': 'Small projects',
 'Die Dorfräte wählen die Distriktsräte': 'The village councils elect the district councils',
 '130 Dorfräte': '130 village councils',
 '7 Distriktsräte': '7 district councils',
 'Kaum Parteien, trotzdem politisch': 'Few parties, yet political',
 'Wer antritt': 'Who stands',
 'Parteien treten selten offen an. Meist kandidieren lose Listen und örtliche Gruppen.': 'Parties rarely stand '
                                                                                         'openly. Most candidates '
                                                                                         'run on loose lists and '
                                                                                         'local groups.',
 'Wie die Wahl gelesen wird': 'How the vote is read',
 'Als erster größerer Stimmungstest für die Regierung seit dem Machtwechsel Ende 2024.': 'As the first major test of '
                                                                                         'opinion for the government '
                                                                                         'since the change of power '
                                                                                         'at the end of 2024.',
 'Sechs Jahre nach der letzten Wahl': 'Six years after the last election',
 'November 2020': 'November 2020',
 'LETZTE DORFRATSWAHL': 'LAST VILLAGE COUNCIL ELECTION',
 '22. November 2026': '22 November 2026',
 'MANDAT ENDET': 'TERM ENDS',
 'Das geltende Gesetz': 'The current law',
 'MANDATSENDE 22.11.2026': 'TERM ENDED 22 NOV 2026',
 '60 Tage': '60 days',
 'Ausschreibung bis 20. Januar 2027': 'Election called by 20 January 2027',
 '150 Tage': '150 days',
 'Wahl bis 21. April 2027': 'Vote by 21 April 2027',
 'Der Entwurf vom 4. Dezember 2026': 'The bill of 4 December 2026',
 '240 Tage für die Ausschreibung': '240 days to call the election',
 'EINMALIG, NUR FÜR DIESE WAHL': 'ONCE ONLY, JUST FOR THIS ELECTION',
 'Wahl spätestens August 2027': 'Vote in August 2027 at the latest',
 'Die Begründung der Regierung': "The government's justification",
 'Neues Kommunalgesetz': 'New local government law',
 'Wahl nach neuem Rahmen': 'Election under the new framework',
 'NACH MÖGLICHKEIT': 'IF POSSIBLE',
 'Was die Reform bringen soll': 'What the reform is meant to bring',
 'Mehr eigene Einnahmen': 'More revenue of their own',
 'Grundsteuern auf Zweit-, Gewerbe- und Industrieimmobilien. Hauptwohnsitze bleiben befreit.': 'Property taxes on '
                                                                                               'second homes, '
                                                                                               'commercial and '
                                                                                               'industrial property. '
                                                                                               'Main residences '
                                                                                               'remain exempt.',
 'Mehr online': 'More online',
 'Mehr Verwaltungsleistungen der Kommunen im Netz.': 'More local administrative services on the internet.',
 'Zwei Gesetzentwürfe': 'Two bills',
 'Längere Frist für die Ausschreibung': 'Longer deadline for calling the election',
 'Am 4. Dezember vom Ministerrat gebilligt': 'Approved by the Cabinet on 4 December',
 'Folgt erst nach Beratungen mit den Beteiligten': 'To follow only after consultations with those concerned',
 'Regierungsgegner': 'Opponents of the government',
 'Die Regierung fürchte die Wahl und wolle Zeit gewinnen (laut einem Kommentar in L’Express).': 'The government '
                                                                                                'fears the election '
                                                                                                'and wants to gain '
                                                                                                'time (according to '
                                                                                                'a commentary in '
                                                                                                'L’Express).',
 'Analyse von ION News': 'Analysis by ION News',
 'Die Verschiebung sei nicht akzeptabler, nur weil sie als Ausnahme gilt.': 'The postponement is no more acceptable '
                                                                            'just because it is presented as an '
                                                                            'exception.',
 'Die Kritik': 'The criticism',
 'Auch in den fünf Städten wurde verschoben': 'Elections in the five towns were postponed too',
 '2015': '2015',
 '2021': '2021',
 '2022': '2022',
 '2023': '2023',
 'Mai 2025': 'May 2025',
 'LETZTE WAHL': 'LAST ELECTION',
 'VERTAGT': 'POSTPONED',
 'GEWÄHLT': 'VOTE HELD',
 'Zeitungskommentare erinnern: Die Arbeitspartei (Labour) kritisierte die Verschiebungen damals als Opposition.': 'Newspaper '
                                                                                                                  'commentaries '
                                                                                                                  'recall: '
                                                                                                                  'the '
                                                                                                                  'Labour '
                                                                                                                  'Party '
                                                                                                                  'criticised '
                                                                                                                  'the '
                                                                                                                  'postponements '
                                                                                                                  'at '
                                                                                                                  'the '
                                                                                                                  'time, '
                                                                                                                  'in '
                                                                                                                  'opposition.',
 'Wahlbeteiligung bei den Kommunalwahlen': 'Turnout in the municipal elections',
 'Bis zur Neuwahl': 'Until the new election',
 'Die bisherigen Mitglieder dürfen ihr Mandat nicht mehr ausüben': 'The former members may no longer exercise their '
                                                                   'mandate',
 'Distriktsräte': 'District councils',
 'Arbeiten weiter': 'Continue to work',
 'Grundlegende Dienste': 'Basic services',
 'Sollen ohne Unterbrechung laufen': 'Meant to run without interruption',
 'Der Termin': 'The date',
 'Wann genau wird gewählt?': 'When exactly will the vote be held?',
 'Das Parlament': 'Parliament',
 'Wann behandelt die Nationalversammlung den Entwurf?': 'When will the National Assembly debate the bill?',
 'Das Gesetz': 'The law',
 'Gilt für die Wahl schon das neue Kommunalgesetz?': 'Will the new local government law already apply?',
 'Offen bleibt': 'What remains open',
 'DOSSIER: DORFRATSWAHLEN · STAND 5.12.2026': 'EXPLAINER: VILLAGE COUNCIL ELECTIONS · AS OF 5 DEC 2026',
 'Alle Zahlen, Quellen und neue Meldungen': 'All figures, sources and the latest news',
 'ZUM DOSSIER': 'TO THE EXPLAINER',
 'Dossier': 'Explainer',
 'Wikipedia, Dossier': 'Wikipedia, explainer'}
UI_FR: dict[str, str] = {'Dorfratswahlen': 'Élections villageoises',
 'Warum wird später gewählt?': 'Pourquoi voter plus tard ?',
 'STAND: ANFANG DEZEMBER 2026': 'SITUATION DÉBUT DÉCEMBRE 2026',
 'Die unterste gewählte Ebene des Staates': "Le premier échelon élu de l'État",
 'Dorfräte': 'Conseils de village',
 'Mitglieder je Rat': 'Membres par conseil',
 'Ratsmitglieder': 'Conseillers',
 'Wofür die Dorfräte zuständig sind': 'Ce dont les conseils de village sont chargés',
 'Straßen': 'Routes',
 'Gräben': 'Drains',
 'Müllabfuhr': 'Ordures',
 'Gemeindehäuser': 'Salles communales',
 'Kleine Projekte': 'Petits projets',
 'Die Dorfräte wählen die Distriktsräte': 'Les conseils de village élisent les conseils de district',
 '130 Dorfräte': '130 conseils de village',
 '7 Distriktsräte': '7 conseils de district',
 'Kaum Parteien, trotzdem politisch': 'Peu de partis, mais un scrutin politique',
 'Wer antritt': 'Qui se présente',
 'Parteien treten selten offen an. Meist kandidieren lose Listen und örtliche Gruppen.': 'Les partis se présentent '
                                                                                         'rarement ouvertement. Le '
                                                                                         'plus souvent, des listes '
                                                                                         'informelles et des groupes '
                                                                                         'locaux.',
 'Wie die Wahl gelesen wird': 'Comment le scrutin est lu',
 'Als erster größerer Stimmungstest für die Regierung seit dem Machtwechsel Ende 2024.': 'Comme le premier grand '
                                                                                         'test pour le gouvernement '
                                                                                         "depuis l'alternance de fin "
                                                                                         '2024.',
 'Sechs Jahre nach der letzten Wahl': 'Six ans après les dernières élections',
 'November 2020': 'Novembre 2020',
 'LETZTE DORFRATSWAHL': 'DERNIÈRES ÉLECTIONS VILLAGEOISES',
 '22. November 2026': '22 novembre 2026',
 'MANDAT ENDET': 'FIN DU MANDAT',
 'Das geltende Gesetz': 'La loi en vigueur',
 'MANDATSENDE 22.11.2026': 'FIN DU MANDAT 22.11.2026',
 '60 Tage': '60 jours',
 'Ausschreibung bis 20. Januar 2027': 'Convocation avant le 20 janvier 2027',
 '150 Tage': '150 jours',
 'Wahl bis 21. April 2027': 'Scrutin au plus tard le 21 avril 2027',
 'Der Entwurf vom 4. Dezember 2026': 'Le projet de loi du 4 décembre 2026',
 '240 Tage für die Ausschreibung': '240 jours pour la convocation',
 'EINMALIG, NUR FÜR DIESE WAHL': 'À TITRE EXCEPTIONNEL, POUR CE SEUL SCRUTIN',
 'Wahl spätestens August 2027': 'Scrutin en août 2027 au plus tard',
 'Die Begründung der Regierung': 'La justification du gouvernement',
 'Neues Kommunalgesetz': 'Nouvelle loi sur les collectivités',
 'Wahl nach neuem Rahmen': 'Scrutin sous le nouveau cadre',
 'NACH MÖGLICHKEIT': 'SI POSSIBLE',
 'Was die Reform bringen soll': 'Ce que la réforme doit apporter',
 'Mehr eigene Einnahmen': 'Plus de recettes propres',
 'Grundsteuern auf Zweit-, Gewerbe- und Industrieimmobilien. Hauptwohnsitze bleiben befreit.': 'Taxes foncières sur '
                                                                                               'les résidences '
                                                                                               'secondaires et les '
                                                                                               'biens commerciaux et '
                                                                                               'industriels. Les '
                                                                                               'résidences '
                                                                                               'principales restent '
                                                                                               'exemptées.',
 'Mehr online': 'Plus de services en ligne',
 'Mehr Verwaltungsleistungen der Kommunen im Netz.': 'Davantage de services administratifs locaux en ligne.',
 'Zwei Gesetzentwürfe': 'Deux projets de loi',
 'Längere Frist für die Ausschreibung': 'Délai de convocation plus long',
 'Am 4. Dezember vom Ministerrat gebilligt': 'Approuvé par le Conseil des ministres le 4 décembre',
 'Folgt erst nach Beratungen mit den Beteiligten': "Ne suivra qu'après des consultations",
 'Regierungsgegner': 'Opposants au gouvernement',
 'Die Regierung fürchte die Wahl und wolle Zeit gewinnen (laut einem Kommentar in L’Express).': 'Le gouvernement '
                                                                                                'craindrait le '
                                                                                                'scrutin et voudrait '
                                                                                                'gagner du temps '
                                                                                                '(selon un '
                                                                                                'commentaire de '
                                                                                                'L’Express).',
 'Analyse von ION News': 'Analyse de ION News',
 'Die Verschiebung sei nicht akzeptabler, nur weil sie als Ausnahme gilt.': 'Le report ne serait pas plus acceptable '
                                                                            "parce qu'il est présenté comme une "
                                                                            'exception.',
 'Die Kritik': 'Les critiques',
 'Auch in den fünf Städten wurde verschoben': 'Des reports aussi dans les cinq villes',
 '2015': '2015',
 '2021': '2021',
 '2022': '2022',
 '2023': '2023',
 'Mai 2025': 'Mai 2025',
 'LETZTE WAHL': 'DERNIER SCRUTIN',
 'VERTAGT': 'REPORTÉ',
 'GEWÄHLT': 'SCRUTIN TENU',
 'Zeitungskommentare erinnern: Die Arbeitspartei (Labour) kritisierte die Verschiebungen damals als Opposition.': 'Des '
                                                                                                                  'commentaires '
                                                                                                                  'de '
                                                                                                                  'presse '
                                                                                                                  'le '
                                                                                                                  'rappellent '
                                                                                                                  ': '
                                                                                                                  'le '
                                                                                                                  'Parti '
                                                                                                                  'travailliste '
                                                                                                                  'critiquait '
                                                                                                                  'alors '
                                                                                                                  'ces '
                                                                                                                  'reports, '
                                                                                                                  'dans '
                                                                                                                  "l'opposition.",
 'Wahlbeteiligung bei den Kommunalwahlen': 'Participation aux élections municipales',
 'Bis zur Neuwahl': "D'ici aux nouvelles élections",
 'Die bisherigen Mitglieder dürfen ihr Mandat nicht mehr ausüben': 'Les anciens membres ne peuvent plus exercer leur '
                                                                   'mandat',
 'Distriktsräte': 'Conseils de district',
 'Arbeiten weiter': 'Continuent de travailler',
 'Grundlegende Dienste': 'Services de base',
 'Sollen ohne Unterbrechung laufen': 'Doivent fonctionner sans interruption',
 'Der Termin': 'La date',
 'Wann genau wird gewählt?': 'Quand exactement votera-t-on ?',
 'Das Parlament': 'Le Parlement',
 'Wann behandelt die Nationalversammlung den Entwurf?': "Quand l'Assemblée nationale examinera-t-elle le projet ?",
 'Das Gesetz': 'La loi',
 'Gilt für die Wahl schon das neue Kommunalgesetz?': "La nouvelle loi s'appliquera-t-elle déjà ?",
 'Offen bleibt': 'Ce qui reste ouvert',
 'DOSSIER: DORFRATSWAHLEN · STAND 5.12.2026': 'DOSSIER : ÉLECTIONS VILLAGEOISES · SITUATION AU 5.12.2026',
 'Alle Zahlen, Quellen und neue Meldungen': 'Tous les chiffres, les sources et les dernières informations',
 'ZUM DOSSIER': 'VERS LE DOSSIER',
 'Dossier': 'Dossier',
 'Wikipedia, Dossier': 'Wikipedia, dossier'}
UI: dict[str, dict[str, str]] = {'en': UI_EN, 'fr': UI_FR}

QUELLEN = [
    ('Défi Media – Frist soll von 60 auf 240 Tage steigen (4.12.2026)',
     'https://defimedia.info/elections-villageoises-le-gouvernement-veut-porter-de-60-240-jours-le-delai-demission-des-writs'),
    ('Défi Media – Dorfräte aufgelöst, Wahl binnen 150 Tagen (22.11.2026)',
     'https://defimedia.info/conseils-de-village-dissous-les-elections-doivent-se-tenir-dans-un-delai-de-150-jours'),
    ('ION News – Verschiebung bis spätestens August 2027 (5.12.2026)',
     'https://ionnews.mu/elections-villageoises-un-report-jusquen-aout-2027-au-plus-tard-envisage-apres-la-reforme-locale/'),
    ('ION News – Analyse (5.12.2026)',
     'https://ionnews.mu/elections-villageoises-repoussees-la-desillusion-du-terrain-en-cause/'),
    ("L'Express/allAfrica – Kommentar (19.11.2026)", 'https://fr.allafrica.com/stories/202611190578.html'),
    ("L'Express/allAfrica – Interview mit dem Kommunalminister (15.11.2026)",
     'https://fr.allafrica.com/stories/202611160572.html'),
    ('Wikipedia – 2025 Mauritian municipal elections',
     'https://en.wikipedia.org/wiki/2025_Mauritian_municipal_elections'),
    ('Wikipedia – Elections in Mauritius', 'https://en.wikipedia.org/wiki/Elections_in_Mauritius'),
    ('Wahlkommission – Ergebnisse der Dorfratswahlen 2020', 'https://electoral.govmu.org/Pages/VCE2020/Result.aspx'),
]


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Vorschaubild-Grafik: Wahlurne mit rotem Pause-Zeichen (Wahl verschoben)."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    c.set_source_rgb(*lv.NAVY)
    c.paint()
    x = breite - 250
    urne(c, x, 360, 330, 1.0, zettel=0)
    c.set_source_rgba(*ROT, 1.0)
    for dx in (-44, 14):
        runde_box(c, x + dx, 170, 30, 120, 10)
        c.fill()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Dorfratswahlen:', 'Warum später', 'gewählt wird'],
           'zahl': '240', 'zahl_text': 'statt 60 Tage Frist', 'stand': 'STAND: DEZ. 2026', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Village councils:', 'why the vote', 'is delayed'],
           'zahl': '240', 'zahl_text': 'days instead of 60', 'stand': 'AS OF DEC 2026', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Villageoises :', 'pourquoi voter', 'plus tard'],
           'zahl': '240', 'zahl_text': 'jours au lieu de 60', 'stand': 'SITUATION : DÉC. 2026', 'foto': ''},
}

YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Warum werden die Dorfratswahlen auf Mauritius verschoben? (Dez. 2026) | Gazet Morisyen erklärt',
        'text': ('Seit dem 22. November 2026 gibt es auf Mauritius keine Dorfräte mehr. Am 4. Dezember billigte der '
                 'Ministerrat einen Gesetzentwurf, der die Frist für die Wahlausschreibung von 60 auf 240 Tage '
                 'verlängert; gewählt würde dann spätestens im August 2027. Wir erklären, was Dorfräte tun, welche '
                 'Fristen gelten, wie die Regierung die Verschiebung begründet und was Kritiker sagen.\n\n'
                 'Stand: 5. Dezember 2026. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Dorfratswahlen', 'Dorfräte', 'Kommunalwahl', 'Kommunalreform', 'Wahlen',
                 'Erklärvideo', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Why are village council elections in Mauritius delayed? (Dec 2026) | Gazet Morisyen explains',
        'text': ('Since 22 November 2026, Mauritius has had no village councils. On 4 December the Cabinet approved a '
                 'bill extending the deadline for calling the election from 60 to 240 days; voting would then take '
                 'place in August 2027 at the latest. We explain what village councils do, which deadlines apply, how '
                 'the government justifies the delay and what critics say.\n\n'
                 'As of 5 December 2026. All figures, sources and latest news in our explainer:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'village council elections', 'village councils', 'local government', 'elections',
                 'explainer', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Maurice : pourquoi les élections villageoises sont reportées (déc. 2026) | Gazet Morisyen explique',
        'text': ("Depuis le 22 novembre 2026, Maurice n'a plus de conseils de village. Le 4 décembre, le Conseil des "
                 'ministres a approuvé un projet de loi qui porte de 60 à 240 jours le délai de convocation ; le '
                 'scrutin aurait alors lieu en août 2027 au plus tard. Nous expliquons le rôle des conseils de '
                 'village, les délais, la justification du gouvernement et les critiques.\n\n'
                 'Situation au 5 décembre 2026. Chiffres, sources et dernières informations dans notre dossier :\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'élections villageoises', 'conseils de village', 'collectivités locales', 'élections',
                 'vidéo explicative', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
