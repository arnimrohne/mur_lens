"""
Short „Thaipoosam Cavadee: das Fest der Tamilen auf Mauritius“ (Dossier Feiertage, Teil 3 der Feiertags-Shorts).
Hochformat, bis 90 s. Grundlage ist der Eintrag „thaipoosam-cavadee“ im Dossier Feiertage (Stand 27.12.2026).
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image, ImageDraw

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import GRAU, HELL, L, ROT, Szene, T, WEISS, leinwand, phase, runde_box, text, zu_pil
from lernvideos.feiertag_neujahr import blatt_text, figur, gebaeude, kalenderblatt, schloss

STAMM = 'lernvideo-feiertag-thaipoosam'
STAND_DATUM = dt.date(2026, 12, 27)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/feiertage#feiertag-thaipoosam-cavadee'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe


def platzhalter(t: float, s: Szene) -> Image.Image:
    """Vorläufiges Bild, bis die Szene gezeichnet ist (der Ton wird vorher freigegeben)."""
    fl, _ = leinwand()
    bild = zu_pil(fl)
    text(bild, (MITTE, 900), f'Szene {s.nr}', es.titel_schrift(96), anker='ma')
    return bild


# Gruppenfarbe „hinduistisch“ wie auf der Dossier-Seite (helle Variante für dunklen Grund)
AKZENT_PIL = (245, 200, 74)
AKZENT = tuple(k / 255 for k in AKZENT_PIL)
HOLZ = (0.62, 0.42, 0.24)
BLATT = (0.36, 0.72, 0.45)
BLUMEN = [(1.0, 0.55, 0.2), (1.0, 0.85, 0.3), (0.95, 0.35, 0.45), (1.0, 1.0, 1.0)]
PFAU = (0.15, 0.55, 0.75)
MILCH = (0.96, 0.95, 0.9)


def glatt(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def zentriert(bild: Image.Image, y: float, inhalt: str, f, farbe=es.WEISS, a: float = 1.0, breite: int = 900,
              zeilenabstand: float = 1.2) -> float:
    """Text umbrochen und mittig um MITTE; gibt die y-Position unter dem Text zurück."""
    z = ImageDraw.Draw(bild)
    zeilen = es.umbrechen(z, inhalt, f, breite)
    for i, zl in enumerate(zeilen):
        text(bild, (MITTE, y + i * f.size * zeilenabstand), zl, f, farbe, 'ma', a)
    return y + len(zeilen) * f.size * zeilenabstand


def krug(c: cairo.Context, x: float, y: float, gr: float, a: float) -> None:
    """Kleiner Messingkrug (Sombou), Mittelpunkt des Bauchs bei (x, y)."""
    if a <= 0:
        return
    c.set_source_rgba(0.85, 0.65, 0.25, a)
    c.arc(x, y, gr, 0, 2 * math.pi)
    c.fill()
    c.rectangle(x - gr * 0.35, y - gr * 1.35, gr * 0.7, gr * 0.5)
    c.fill()
    c.set_source_rgba(0.95, 0.4, 0.55, a)  # rosa Tuch über der Öffnung
    runde_box(c, x - gr * 0.55, y - gr * 1.6, gr * 1.1, gr * 0.35, gr * 0.15)
    c.fill()


def cavadee(c: cairo.Context, x: float, y: float, b: float, bogen: float, schmuck: float, kruege: float,
            federn: float = 0.0) -> None:
    """Cavadee: Tragestange (Grundlinie y), darüber ein Holzbogen; bogen/schmuck/kruege/federn je 0–1."""
    if bogen <= 0:
        return
    r = b / 2
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*HOLZ, min(1.0, bogen * 2))
    c.set_line_width(b * 0.05)
    c.move_to(x - r * 1.15, y)
    c.line_to(x - r * 1.15 + 2.3 * r * min(1.0, bogen * 2), y)
    c.stroke()
    if bogen > 0.3:  # Bogen wächst von links nach rechts
        q = glatt((bogen - 0.3) / 0.7)
        c.set_line_width(b * 0.06)
        c.arc(x, y, r, math.pi, math.pi + math.pi * q)
        c.stroke()
        c.set_line_width(b * 0.025)
        c.arc(x, y, r * 0.78, math.pi, math.pi + math.pi * q)
        c.stroke()
    if federn > 0:  # Pfauenfedern oben im Fächer
        for k in range(7):
            w = math.pi * (1.2 + 0.6 * k / 6)
            fx, fy = x + math.cos(w) * r * 1.25, y + math.sin(w) * r * 1.25
            c.set_source_rgba(*BLATT, federn)
            c.set_line_width(3)
            c.move_to(x + math.cos(w) * r, y + math.sin(w) * r)
            c.line_to(fx, fy)
            c.stroke()
            c.set_source_rgba(*PFAU, federn)
            c.save()
            c.translate(fx, fy)
            c.rotate(w + math.pi / 2)
            c.scale(0.65, 1)
            c.arc(0, 0, b * 0.05, 0, 2 * math.pi)
            c.restore()
            c.fill()
            c.set_source_rgba(*AKZENT, federn)
            c.arc(fx, fy, b * 0.017, 0, 2 * math.pi)
            c.fill()
    n = 15
    for k in range(n):  # Blätter und Blumen entlang des Bogens
        sichtbar = glatt(schmuck * 1.6 - k / n * 0.6)
        if sichtbar <= 0:
            continue
        w = math.pi + math.pi * k / (n - 1)
        bx, by = x + math.cos(w) * r * 0.89, y + math.sin(w) * r * 0.89
        c.set_source_rgba(*BLATT, sichtbar)
        c.save()
        c.translate(bx, by)
        c.rotate(w)
        c.scale(1.6, 0.7)
        c.arc(0, 0, b * 0.032, 0, 2 * math.pi)
        c.restore()
        c.fill()
        c.set_source_rgba(*BLUMEN[k % 4], sichtbar)
        c.arc(bx, by, b * 0.026, 0, 2 * math.pi)
        c.fill()
    for dx in (-1, 1):  # zwei Krüge an Schnüren
        if kruege > 0:
            kx = x + dx * r * 0.95
            c.set_source_rgba(1, 1, 1, 0.7 * kruege)
            c.set_line_width(2)
            c.move_to(kx, y)
            c.line_to(kx, y + b * 0.12 * kruege)
            c.stroke()
            krug(c, kx, y + b * 0.18, b * 0.06, kruege)


def vel(c: cairo.Context, x: float, y_unten: float, h: float, p: float, a: float = 1.0) -> None:
    """Murugans Lanze Vel: Schaft wächst von unten, oben eine blattförmige Spitze."""
    if p <= 0 or a <= 0:
        return
    schaft = glatt(p / 0.6) * h * 0.72
    c.set_source_rgba(*AKZENT, a)
    c.set_line_width(h * 0.035)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y_unten)
    c.line_to(x, y_unten - schaft)
    c.stroke()
    spitze = glatt((p - 0.5) / 0.5)
    if spitze > 0:
        yb = y_unten - h * 0.72
        hs, bs = h * 0.28 * spitze, h * 0.11 * spitze
        c.move_to(x, yb - hs)
        c.curve_to(x + bs, yb - hs * 0.55, x + bs, yb - hs * 0.15, x, yb)
        c.curve_to(x - bs, yb - hs * 0.15, x - bs, yb - hs * 0.55, x, yb - hs)
        c.close_path()
        c.fill()
        c.set_source_rgba(1, 1, 1, 0.6 * a * spitze)
        c.arc(x, yb - hs * 0.4, h * 0.018, 0, 2 * math.pi)
        c.fill()


def strahlen(c: cairo.Context, x: float, y: float, r: float, p: float) -> None:
    if p <= 0:
        return
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(6)
    for k in range(16):
        w = k / 16 * 2 * math.pi
        c.set_source_rgba(*AKZENT, 0.55 * p)
        c.move_to(x + math.cos(w) * r * 0.55, y + math.sin(w) * r * 0.55)
        c.line_to(x + math.cos(w) * r * (0.55 + 0.45 * p), y + math.sin(w) * r * (0.55 + 0.45 * p))
        c.stroke()


def szene_titel(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    cavadee(c, MITTE, 720, 520, phase(t, 0.0, 1.4), phase(t, 0.8, 1.6), phase(t, 1.6, 0.6),
            federn=phase(t, 1.2, 0.8))
    c.set_source_rgba(*AKZENT, phase(t, T(s, 3.36), 0.6))
    runde_box(c, MITTE - 60, 1325, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    a = phase(t, 0, 0.4)
    text(bild, (MITTE, 940 + 30 * (1 - a)), 'Thaipoosam', es.titel_schrift(130), anker='ma', deckkraft=a)
    text(bild, (MITTE, 1090 + 30 * (1 - a)), 'Cavadee', es.titel_schrift(110), es.HELLBLAU, 'ma', a)
    text(bild, (MITTE, 1245), L('Das Fest der Tamilen').upper(), es.mono(36, True), AKZENT_PIL, 'ma',
         phase(t, T(s, 3.36), 0.6))  # „Tamilen“
    return bild


def szene_murugan(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    sieg = phase(t, T(s, 1.26), 0.9)  # „Sieg“
    strahlen(c, MITTE, 560, 340, sieg)
    vel(c, MITTE, 1000, 640, phase(t, 0.3, 1.4))
    bild = zu_pil(fl)
    text(bild, (MITTE, 1060), L('Murugan'), es.titel_schrift(110), anker='ma', deckkraft=phase(t, T(s, 1.76), 0.5))
    text(bild, (MITTE, 1210), L('Sieg über den Dämon Surapadman'), es.titel_schrift(52), es.HELLBLAU, 'ma',
         phase(t, T(s, 3.38), 0.5))  # „Dämon“
    text(bild, (MITTE + 30, 925), L('Lanze „Vel“').upper(), es.mono(28, True), AKZENT_PIL, 'la',
         phase(t, 1.6, 0.5))
    return bild


def mond(c: cairo.Context, x: float, y: float, r: float, voll: float, a: float) -> None:
    """Mond: voll = 0 (schmale Sichel) … 1 (Vollmond)."""
    if a <= 0:
        return
    c.set_source_rgba(1, 1, 1, 0.12 * a)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()
    c.save()
    c.arc(x, y, r, 0, 2 * math.pi)
    c.clip()
    c.set_source_rgba(0.98, 0.95, 0.82, a)
    c.arc(x, y, r, -math.pi / 2, math.pi / 2)  # rechte Hälfte hell
    c.fill()
    k = 1 - 2 * voll  # Terminator als Ellipse
    c.save()
    c.translate(x, y)
    c.scale(abs(k) + 1e-3, 1)
    c.arc(0, 0, r, 0, 2 * math.pi)
    c.restore()
    if k > 0:
        c.set_source_rgba(0.05, 0.12, 0.25, a)
    else:
        c.set_source_rgba(0.98, 0.95, 0.82, a)
    c.fill()
    c.restore()


def szene_vollmond(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    for k in range(4):  # Phasen laufen zum Vollmond
        mond(c, MITTE - 330 + k * 165, 420, 52, 0.15 + k * 0.22, phase(t, 0.2 + k * 0.2, 0.4))
    voll = phase(t, T(s, 1.34), 0.8)  # „Vollmond“
    if voll > 0:
        schein = cairo.RadialGradient(MITTE, 800, 0, MITTE, 800, 330)
        schein.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.3 * voll)
        schein.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
        c.set_source(schein)
        c.arc(MITTE, 800, 330, 0, 2 * math.pi)
        c.fill()
    mond(c, MITTE, 800, 190, 1.0, voll)
    thai = phase(t, T(s, 2.84), 0.6)  # „Monat Thai“
    y = 1180
    c.set_source_rgba(1, 1, 1, 0.12 * thai)
    runde_box(c, MITTE - 400, y, 800, 90, 20)
    c.fill()
    c.set_source_rgba(*AKZENT, thai)
    runde_box(c, MITTE - 110, y, 220, 90, 20)
    c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 1050), L('Vollmond').upper(), es.mono(36, True), es.HELLBLAU, 'ma', voll)
    text(bild, (MITTE - 260, y + 45), L('Januar'), es.titel_schrift(40), anker='mm', deckkraft=thai)
    text(bild, (MITTE + 260, y + 45), L('Februar'), es.titel_schrift(40), anker='mm', deckkraft=thai)
    text(bild, (MITTE, y + 45), 'Thai', es.titel_schrift(46), es.NAVY, 'mm', thai)
    text(bild, (MITTE, y + 130), L('tamilischer Monat').upper(), es.mono(28, True), AKZENT_PIL, 'ma',
         phase(t, T(s, 3.32), 0.5))
    return bild


def tempel(c: cairo.Context, x: float, y: float, b: float, a: float) -> None:
    """Tempelturm (Gopuram) in Stufen, Grundlinie bei y."""
    if a <= 0:
        return
    farben = [(0.85, 0.55, 0.35), (0.92, 0.7, 0.4), (0.95, 0.8, 0.5), (0.98, 0.88, 0.62), (1.0, 0.94, 0.75)]
    h = b * 0.22
    for k in range(5):
        w = b * (1 - k * 0.15)
        c.set_source_rgba(*farben[k], a)
        c.rectangle(x - w / 2, y - (k + 1) * h, w, h * 0.92)
        c.fill()
    c.set_source_rgba(*AKZENT, a)
    runde_box(c, x - b * 0.2, y - 5 * h - b * 0.1, b * 0.4, b * 0.1, b * 0.05)
    c.fill()
    c.set_source_rgba(0.35, 0.2, 0.12, a)
    c.arc(x, y - h * 0.6, b * 0.1, math.pi, 2 * math.pi)
    c.rectangle(x - b * 0.1, y - h * 0.6, b * 0.2, h * 0.6)
    c.fill()


def fahne(c: cairo.Context, x: float, y_fuss: float, h: float, p: float, t: float, a: float) -> None:
    """Fahnenmast; die Fahne steigt mit p von unten nach oben und weht."""
    if a <= 0:
        return
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(6)
    c.move_to(x, y_fuss)
    c.line_to(x, y_fuss - h)
    c.stroke()
    fy = y_fuss - 90 - (h - 160) * glatt(p)
    c.set_source_rgba(*AKZENT, a)
    c.move_to(x, fy)
    for k in range(0, 11):
        u = k / 10
        c.line_to(x + 150 * u, fy + 8 * math.sin(u * 6 + t * 5))
    for k in range(10, -1, -1):
        u = k / 10
        c.line_to(x + 150 * u, fy + 80 + 8 * math.sin(u * 6 + t * 5))
    c.close_path()
    c.fill()


def symbol(c: cairo.Context, art: str, x: float, y: float, a: float) -> None:
    """Fasten (leerer Teller), Gebet (Öllampe), Schlafen am Boden (Matte); Mittelpunkt (x, y)."""
    if a <= 0:
        return
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(6)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if art == 'teller':
        c.arc(x, y, 62, 0, 2 * math.pi)
        c.stroke()
        c.arc(x, y, 40, 0, 2 * math.pi)
        c.stroke()
    elif art == 'lampe':
        c.move_to(x - 60, y + 10)
        c.curve_to(x - 50, y + 55, x + 50, y + 55, x + 60, y + 10)
        c.close_path()
        c.stroke()
        c.set_source_rgba(*AKZENT, a)
        c.move_to(x, y - 60)
        c.curve_to(x + 22, y - 25, x + 14, y, x, y + 2)
        c.curve_to(x - 14, y, x - 22, y - 25, x, y - 60)
        c.fill()
    else:
        runde_box(c, x - 75, y + 10, 150, 34, 8)
        c.stroke()
        for k in range(3):
            c.move_to(x - 55 + k * 50, y + 14)
            c.line_to(x - 55 + k * 50, y + 40)
            c.stroke()
        c.set_source_rgba(*HELL, a)
        for k, (dx, dy, g) in enumerate(((20, -30, 22), (48, -58, 28), (82, -92, 34))):
            text_z = 'z'
            c.select_font_face('Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            c.set_font_size(g)
            c.move_to(x + dx, y + dy)
            c.show_text(text_z)


def szene_fahne(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    weg = 1 - 0.35 * phase(t, T(s, 4.16), 0.6)  # Tempel tritt zurück, „Die Gläubigen …“
    tempel(c, MITTE - 90, 1000, 380, phase(t, 0.2, 0.6) * weg)
    fahne(c, MITTE + 200, 1000, 520, phase(t, T(s, 2.4), 1.2), t, phase(t, T(s, 1.84), 0.5) * weg)  # „Fahne“
    for k, (art, wort) in enumerate((('teller', 4.70), ('lampe', 5.22), ('matte', 5.76))):  # „fasten, beten, schlafen“
        symbol(c, art, MITTE - 300 + k * 300, 1230, phase(t, T(s, wort), 0.4))
    bild = zu_pil(fl)
    z = phase(t, T(s, 0.5), 0.5)  # „Zehn Tage vorher“
    text(bild, (MITTE, 300), L('10 Tage vorher'), es.titel_schrift(80), AKZENT_PIL, 'ma', z)
    text(bild, (MITTE, 410), L('Fahne am Tempel (Kodi Ettram)'), es.text_schrift(40), es.HELLBLAU, 'ma',
         phase(t, T(s, 2.4), 0.5))
    for k, (name, wort) in enumerate((('fasten', 4.70), ('beten', 5.22), ('am Boden schlafen', 5.76))):
        text(bild, (MITTE - 300 + k * 300, 1330), L(name).upper(), es.mono(26, True), es.WEISS, 'ma',
             phase(t, T(s, wort), 0.4))
    return bild


def herz(c: cairo.Context, x: float, y: float, gr: float, a: float) -> None:
    if a <= 0:
        return
    c.set_source_rgba(*ROT, a)
    c.move_to(x, y + gr)
    c.curve_to(x - gr * 1.6, y - gr * 0.1, x - gr * 0.7, y - gr * 1.2, x, y - gr * 0.45)
    c.curve_to(x + gr * 0.7, y - gr * 1.2, x + gr * 1.6, y - gr * 0.1, x, y + gr)
    c.fill()


def szene_tragen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    cavadee(c, MITTE, 820, 620, phase(t, T(s, 1.36), 1.2), phase(t, T(s, 2.54), 1.4), phase(t, T(s, 4.08), 0.6),
            federn=phase(t, T(s, 3.12), 0.8))  # „Kavadi“, „geschmückten“, „Bogen“, „Bambus“
    hilfe = phase(t, T(s, 6.0), 0.5)  # „Hilfe“
    herz(c, MITTE, 1190, 52, hilfe)
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Der Cavadee'), es.titel_schrift(80), anker='ma', deckkraft=phase(t, T(s, 1.36), 0.5))
    text(bild, (MITTE, 900), L('Bogen aus Holz und Bambus').upper(), es.mono(30, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 3.64), 0.5))  # „Holz“
    text(bild, (MITTE, 1270), L('Bitte um Hilfe').upper(), es.mono(32, True), AKZENT_PIL, 'ma', hilfe)
    text(bild, (MITTE, 1320), L('oft für kranke Angehörige'), es.text_schrift(42), es.WEISS, 'ma',
         phase(t, T(s, 7.12), 0.5))  # „kranke“
    return bild


WASSER = (0.3, 0.6, 0.9)


def pilger(c: cairo.Context, x: float, y: float, gr: float, a: float) -> None:
    """Pilger mit kleinem Cavadee-Bogen über den Schultern."""
    if a <= 0:
        return
    figur(c, x, y, gr, AKZENT, a)
    c.set_source_rgba(*HOLZ, a)
    c.set_line_width(gr * 0.14)
    c.arc(x, y - gr * 0.05, gr * 0.8, math.pi * 1.05, math.pi * 1.95)
    c.stroke()
    for k in range(5):
        w = math.pi * (1.1 + 0.2 * k)
        c.set_source_rgba(*BLUMEN[k % 4], a)
        c.arc(x + math.cos(w) * gr * 0.8, y - gr * 0.05 + math.sin(w) * gr * 0.8, gr * 0.1, 0, 2 * math.pi)
        c.fill()


def fluss(c: cairo.Context, x: float, y: float, b: float, h: float, t: float, a: float) -> None:
    if a <= 0:
        return
    c.set_source_rgba(*WASSER, 0.35 * a)
    runde_box(c, x, y, b, h, 30)
    c.fill()
    c.set_source_rgba(*WASSER, a)
    c.set_line_width(5)
    for k in range(5):
        yy = y + 40 + k * (h - 80) / 4
        c.move_to(x + 20, yy)
        for j in range(1, 21):
            u = j / 20
            c.line_to(x + 20 + (b - 40) * u, yy + 7 * math.sin(u * 9 + t * 3 + k))
        c.stroke()


def szene_prozession(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    fluss(c, MITTE - 440, 760, 150, 380, t, phase(t, T(s, 2.04), 0.5))  # „Fluss“
    tempel(c, MITTE + 330, 1060, 220, phase(t, 0.2, 0.5))
    weg = phase(t, T(s, 2.58), 0.5)  # „ziehen“
    c.set_source_rgba(1, 1, 1, 0.25 * weg)
    runde_box(c, MITTE - 280, 1050, 500, 16, 8)
    c.fill()
    for k in range(9):  # Menschen am Wegrand
        figur(c, MITTE - 250 + k * 56, 1180, 22, GRAU, 0.8 * phase(t, T(s, 2.58) + 0.4 + k * 0.05, 0.4))
    for k in range(4):  # Pilger vom Fluss zum Tempel
        p = glatt(phase(t, T(s, 2.58) + k * 0.45, 3.0))
        if p > 0:
            pilger(c, MITTE - 250 + p * (430 - k * 105), 1000, 36, min(1.0, p * 6))
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Am Festtag'), es.titel_schrift(80), anker='ma', deckkraft=phase(t, T(s, 0.78), 0.5))
    text(bild, (MITTE - 365, 1235), L('Bad im Fluss').upper(), es.mono(24, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 2.04), 0.5))
    text(bild, (MITTE + 330, 1090), L('Tempel').upper(), es.mono(24, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 5.0), 0.5))  # „Tempel“
    text(bild, (MITTE, 430), L('barfuß'), es.titel_schrift(56), AKZENT_PIL, 'ma', phase(t, T(s, 2.86), 0.5))
    text(bild, (MITTE, 520), L('oft schweigend'), es.text_schrift(44), es.WEISS, 'ma', phase(t, T(s, 4.06), 0.5))
    return bild


def szene_milch(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    weg = 1 - phase(t, T(s, 4.4), 0.5)  # „Am Tempel“
    for k, dx in enumerate((-200, 0, 200)):
        vel(c, MITTE + dx, 1000, 380, phase(t, T(s, 2.68) + k * 0.15, 0.8), weg)  # „kleinen Lanzen“
    st = phase(t, T(s, 4.6), 0.6)  # „Tempel“
    if st > 0:
        c.set_source_rgba(*HELL, 0.35 * st)
        runde_box(c, MITTE - 150, 1150, 300, 50, 12)
        c.fill()
        figur(c, MITTE, 1025, 140, (0.85, 0.65, 0.25), st)
    kipp = phase(t, T(s, 5.18), 0.6)  # „Milch“
    kx, ky, kg, w = MITTE - 200, 650, 46, 1.3 * glatt(kipp)
    c.save()
    c.translate(kx, ky)
    c.rotate(w)
    krug(c, 0, 0, kg, st)
    c.restore()
    fluss_p = phase(t, T(s, 5.62), 0.9)  # „über“
    if fluss_p > 0:
        mx, my = kx + 1.5 * kg * math.sin(w), ky - 1.5 * kg * math.cos(w)
        zx, zy = MITTE, 885
        c.set_source_rgba(*MILCH, 0.95 * st)
        c.set_line_width(14)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        n = 30
        for j in range(int(n * fluss_p) + 1):
            u = j / n
            x = (1 - u) ** 2 * mx + 2 * (1 - u) * u * (zx - 40) + u * u * zx
            y = (1 - u) ** 2 * my + 2 * (1 - u) * u * (my - 60) + u * u * zy
            if j == 0:
                c.move_to(x, y)
            else:
                c.line_to(x, y)
        c.stroke()
        ueber = phase(t, T(s, 6.34), 0.8)  # Milch läuft über die Statue („Statue“)
        if ueber > 0:
            c.set_source_rgba(*MILCH, 0.85 * ueber * st)
            c.arc(MITTE, 945, 50, math.pi, 2 * math.pi)
            c.fill()
            for dx in (-70, -25, 25, 70):
                runde_box(c, MITTE + dx - 7, 1000, 14, 120 * ueber, 7)
                c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Manche durchstechen'), es.titel_schrift(64), anker='ma',
         deckkraft=phase(t, T(s, 1.04), 0.5) * weg)
    text(bild, (MITTE, 395), L('Zunge und Körper mit kleinen Lanzen'), es.text_schrift(44), es.HELLBLAU, 'ma',
         phase(t, T(s, 1.6), 0.5) * weg)  # „Zunge“
    text(bild, (MITTE, 300), L('Am Tempel'), es.titel_schrift(80), anker='ma', deckkraft=st)
    text(bild, (MITTE, 1260), L('Milch über Murugans Statue'), es.text_schrift(46), es.WEISS, 'ma',
         phase(t, T(s, 6.34), 0.5))  # „Statue“
    return bild


def szene_montagne(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    tempel(c, MITTE, 1060, 460, phase(t, 0.0, 0.6))
    start = T(s, 1.2)  # „Prozession“
    an = phase(t, start, 0.6)
    if an > 0:
        for i in range(36):
            seite = -1 if i % 2 else 1
            p = ((t - start) * 0.32 + i / 36) % 1.0
            x0, y0 = MITTE + seite * 540, 1150
            x1, y1 = MITTE + seite * 30, 1045
            x = (1 - p) ** 2 * x0 + 2 * (1 - p) * p * (MITTE + seite * 300) + p * p * x1
            y = (1 - p) ** 2 * y0 + 2 * (1 - p) * p * 1050 + p * p * y1
            c.set_source_rgba(*(AKZENT if i % 3 else WEISS), an * min(1.0, (1 - p) * 5))
            c.arc(x, y, 11, 0, 2 * math.pi)
            c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Die größte Prozession'), es.titel_schrift(64), anker='ma',
         deckkraft=phase(t, T(s, 0.78), 0.5))
    text(bild, (MITTE, 1210), 'Kovil Montagne', es.titel_schrift(76), AKZENT_PIL, 'ma', phase(t, T(s, 2.06), 0.5))
    return bild


def schiff(c: cairo.Context, x: float, y: float, gr: float, a: float) -> None:
    if a <= 0:
        return
    c.set_source_rgba(*WEISS, a)
    c.move_to(x - gr, y)
    c.line_to(x + gr, y)
    c.line_to(x + gr * 0.7, y + gr * 0.4)
    c.line_to(x - gr * 0.7, y + gr * 0.4)
    c.close_path()
    c.fill()
    c.set_line_width(4)
    c.move_to(x, y)
    c.line_to(x, y - gr * 1.2)
    c.stroke()
    c.set_source_rgba(*HELL, a)
    c.move_to(x + 4, y - gr * 1.15)
    c.line_to(x + gr * 0.75, y - gr * 0.2)
    c.line_to(x + 4, y - gr * 0.2)
    c.close_path()
    c.fill()


INDIEN = [(0, 0), (60, -20), (120, 10), (170, 70), (130, 150), (95, 240), (70, 300), (40, 230), (10, 140), (-20, 60)]


def szene_geschichte(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    ix, iy = MITTE - 380, 440
    karte = phase(t, 0.0, 0.6)
    c.set_source_rgba(*GRAU, 0.6 * karte)
    c.move_to(ix + INDIEN[0][0], iy + INDIEN[0][1])
    for x, y in INDIEN[1:]:
        c.line_to(ix + x, iy + y)
    c.close_path()
    c.fill()
    madras = phase(t, T(s, 8.4), 0.5)  # „Region Madras“
    c.set_source_rgba(*AKZENT, madras)
    c.arc(ix + 120, iy + 175, 16, 0, 2 * math.pi)
    c.fill()
    mx, my = MITTE + 300, 760
    c.set_source_rgba(*BLATT, karte)
    c.arc(mx, my, 24, 0, 2 * math.pi)
    c.fill()
    fahrt = glatt(phase(t, T(s, 1.02), T(s, 3.42) - T(s, 1.02)))  # „Tamilen“ … „Vertragsarbeiter“
    sx0, sy0 = ix + 130, iy + 300
    c.set_source_rgba(1, 1, 1, 0.5 * karte)
    c.set_line_width(3)
    c.set_dash([10, 10])
    c.move_to(sx0, sy0)
    c.curve_to(sx0 + 150, sy0 + 150, mx - 200, my + 20, mx - 40, my)
    c.stroke()
    c.set_dash([])
    u = fahrt
    bx = (1 - u) ** 3 * sx0 + 3 * (1 - u) ** 2 * u * (sx0 + 150) + 3 * (1 - u) * u * u * (mx - 200) + u ** 3 * (mx - 40)
    by = (1 - u) ** 3 * sy0 + 3 * (1 - u) ** 2 * u * (sy0 + 150) + 3 * (1 - u) * u * u * (my + 20) + u ** 3 * my
    schiff(c, bx, by - 10, 34, phase(t, T(s, 1.02), 0.4))
    viertel = phase(t, T(s, 5.28), 0.5)  # „Ein Viertel“
    px, py, r = MITTE, 1120, 150
    if viertel > 0:
        c.set_source_rgba(*GRAU, 0.5 * viertel)
        c.arc(px, py, r, 0, 2 * math.pi)
        c.fill()
        q = glatt(phase(t, T(s, 5.46), 0.8))
        if q > 0:
            c.set_source_rgba(*AKZENT, viertel)
            c.move_to(px, py)
            c.arc(px, py, r, -math.pi / 2, -math.pi / 2 + math.pi / 2 * q)
            c.close_path()
            c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 280), L('ab 1835'), es.titel_schrift(96), AKZENT_PIL, 'ma', phase(t, T(s, 2.04), 0.5))
    text(bild, (ix + 75, iy + 330), L('Indien').upper(), es.mono(24, True), es.HELLBLAU, 'ma', karte)
    text(bild, (mx, my + 40), L('Mauritius').upper(), es.mono(24, True), es.HELLBLAU, 'ma', karte)
    text(bild, (MITTE, 860), L('als Vertragsarbeiter'), es.titel_schrift(52), anker='ma',
         deckkraft=phase(t, T(s, 3.42), 0.5))
    text(bild, (px + 85, py - 75), '¼', es.titel_schrift(64), es.NAVY, 'mm', phase(t, T(s, 5.46) + 0.5, 0.4))
    text(bild, (MITTE, 1300), L('aus der Region Madras'), es.titel_schrift(52), AKZENT_PIL, 'ma', madras)
    text(bild, (MITTE, 1375), L('aller indischen Vertragsarbeiter').upper(), es.mono(26, True), es.WEISS, 'ma',
         phase(t, T(s, 6.06), 0.5))  # „indischen“
    return bild


def szene_zahl(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    zaehl = glatt(phase(t, T(s, 2.6), T(s, 3.82) - T(s, 2.6)))  # „64“ … „Menschen“
    x0, y0, z = MITTE - 4 * 80, 620, 80
    for i in range(64):
        a = glatt(zaehl * 1.3 - i / 64 * 0.3)
        figur(c, x0 + (i % 8) * z + z / 2, y0 + (i // 8) * z + z / 2, 30, AKZENT, a)
    bild = zu_pil(fl)
    text(bild, (MITTE, 250), L('Volkszählung 2022').upper(), es.mono(32, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 0.5), 0.5))
    if zaehl > 0:
        text(bild, (MITTE, 310), lv.zahl_de(round(64 * zaehl) * 1000, 0), es.titel_schrift(150), AKZENT_PIL, 'ma',
             phase(t, T(s, 2.6), 0.3))
    zentriert(bild, 500, L('Religion: „Tamil“ oder „Tamil Hindu“'), es.text_schrift(42), es.WEISS,
              phase(t, T(s, 4.18), 0.5), breite=880)  # „Tamil“
    text(bild, (MITTE, 1300), L('1 Figur = 1.000 Menschen').upper(), es.mono(26, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 3.82), 0.5))
    return bild


WORT_GEBAEUDE = (1.56, 2.28, 2.74)  # „Behörden“, „Schulen“, „Bankfilialen“


def szene_geschlossen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    arten = (('amt', 'Behörden'), ('schule', 'Schulen'), ('bank', 'Bankfilialen'))
    xs = (MITTE - 290, MITTE, MITTE + 290)
    for i, (art, _) in enumerate(arten):
        gebaeude(c, art, xs[i], 680, phase(t, T(s, WORT_GEBAEUDE[i]), 0.5))
        schloss(c, xs[i] + 80, 500, phase(t, T(s, 3.64) + i * 0.2, 0.4))  # „geschlossen“
    zwei = phase(t, T(s, 5.12), 0.6)  # „Wer arbeiten muss …“
    for k in range(6):
        for j, x in enumerate((MITTE - 90, MITTE + 90)):
            h = phase(t, T(s, 6.26) + j * 0.5 + k * 0.06, 0.25)  # „bekommt“
            if h > 0:
                for fuellen in (True, False):
                    c.save()
                    c.translate(x, 1220 - k * 34)
                    c.scale(1, 0.32)
                    c.arc(0, 0, 72, 0, 2 * math.pi)
                    c.restore()
                    if fuellen:
                        c.set_source_rgba(*AKZENT, h * zwei)
                        c.fill()
                    else:
                        c.set_source_rgba(0.55, 0.4, 0.1, h * zwei)
                        c.set_line_width(2)
                        c.stroke()
    bild = zu_pil(fl)
    text(bild, (MITTE, 330), L('Am Feiertag geschlossen'), es.titel_schrift(56), anker='ma',
         deckkraft=phase(t, T(s, 0.8), 0.5))  # „Feiertag“
    for i, (_, name) in enumerate(arten):
        text(bild, (xs[i], 720), L(name), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, T(s, WORT_GEBAEUDE[i]), 0.5))
    text(bild, (MITTE, 860), L('Arbeit am Feiertag'), es.titel_schrift(56), anker='ma', deckkraft=zwei)
    text(bild, (MITTE + 210, 1040), '2×', es.titel_schrift(110), AKZENT_PIL, 'la', phase(t, T(s, 7.32), 0.5))
    text(bild, (MITTE, 1290), L('mindestens doppelter Lohn'), es.text_schrift(48), es.WEISS, 'ma',
         phase(t, T(s, 7.32), 0.5))  # „doppelten“
    return bild


def szene_termin(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    weg = 1 - phase(t, T(s, 6.83), 0.6)  # Schlusskarte, „Alle Feiertage …“
    x, y, b, h = MITTE - 230, 560, 460, 520
    a = phase(t, T(s, 1.02), 0.5) * weg  # „2027“
    kalenderblatt(c, x, y, b, h, a, kreis=phase(t, T(s, 4.54), 0.8))  # „22.“
    schluss = phase(t, T(s, 6.83), 0.7)
    if schluss > 0:
        c.set_source_rgba(*AKZENT, schluss)
        runde_box(c, MITTE - 60, 1180, 120, 10, 5)
        c.fill()
    bild = zu_pil(fl)
    if a > 0:
        blatt_text(bild, x, y, b, h, '22', L('Januar'), a)
    text(bild, (MITTE, 300), L('Thaipoosam Cavadee 2027'), es.titel_schrift(60), anker='ma', deckkraft=a)
    text(bild, (MITTE, 1140), L('Freitag'), es.titel_schrift(72), AKZENT_PIL, 'ma',
         phase(t, T(s, 3.5), 0.5) * weg)  # „Freitag“
    if schluss > 0:  # Schlusskarte: Logo, Adresse, Dossier mit Stand
        logo = es.logo_weiss(220, round(schluss, 2))
        bild.paste(logo, (MITTE - 110, 560), logo)
        text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=schluss)
        text(bild, (MITTE, 980), L('Dossier Feiertage auf Mauritius'), es.text_schrift(44), es.HELLBLAU, 'ma',
             schluss)
        text(bild, (MITTE, 1060), L('Stand: 27.12.2026').upper(), es.mono(28, True), AKZENT_PIL, 'ma', schluss)
    return bild


SZENEN = [
    Szene(1, 'Thaipoosam Cavadee, das wichtigste Fest der Tamilen auf Mauritius.', '', szene_titel),
    Szene(2, 'Es feiert den Sieg des Gottes Murugan über den Dämon Surapadman.', 'Dossier Feiertage', szene_murugan),
    Szene(3, 'Gefeiert wird am Vollmond im tamilischen Monat Thai.', 'Dossier Feiertage', szene_vollmond,
          pause_nach=1.2),
    Szene(4, 'Zehn Tage vorher wird am Tempel eine Fahne gehisst. Die Gläubigen fasten, beten und schlafen auf dem '
             'Boden.', 'Le Mauricien', szene_fahne),
    Szene(5, 'Sie tragen den Cavadee, einen geschmückten Bogen aus Holz und Bambus, und bitten Murugan um Hilfe, '
             'oft für kranke Angehörige.', 'Le Mauricien', szene_tragen),
    Szene(6, 'Am Festtag baden sie im Fluss und ziehen barfuß, oft schweigend, zum Tempel.', 'Defimedia', szene_prozession),
    Szene(7, 'Manche durchstechen Zunge und Körper mit kleinen Lanzen. Am Tempel wird Milch über Murugans Statue '
             'gegossen.', 'Le Mauricien', szene_milch),
    Szene(8, 'Die größte Prozession führt zum Kovil Montagne.', 'Dossier Feiertage', szene_montagne),
    Szene(9, 'Die meisten Tamilen kamen nach 1835 als Vertragsarbeiter. Ein Viertel aller indischen '
             'Vertragsarbeiter kam aus der Region Madras.', 'Dossier Feiertage', szene_geschichte),
    Szene(10, '2022 gaben rund 64.000 Menschen Tamil oder Tamil Hindu als Religion an.',
          'Statistics Mauritius, Volkszählung 2022', szene_zahl),
    Szene(11, 'Am Feiertag haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, bekommt '
              'mindestens den doppelten Lohn.', "Workers' Rights Act 2019", szene_geschlossen, pause_nach=1.2),
    Szene(12, 'Im Jahr 2027 fällt das Fest auf Freitag, den 22. Januar. Alle Feiertage finden Sie im Dossier auf '
              'gazet.morisyen.de.', 'Büro des Premierministers', szene_termin, pause_nach=1.4),
]

# Sprecherstimme Deutsch wie beim Neujahr-Short: ElevenLabs „Helmut – Clear and Confident“; EN/FR Piper.
ELEVENLABS = {'de': 'Cqbq4nsuUe1we6J45miU'}
ELEVENLABS_EINSTELLUNGEN = {'speed': 1.10}  # ausnahmsweise schneller als bei Neujahr (1,06), damit es bei rund 90 s bleibt
# Helmut spricht „Cavadee“ sonst wie „Kawadé“; auf Mauritius sagt man „Kawadi“ (Kavadi)
ELEVENLABS_SPRECHEN = {'de': {'Cavadee': 'Kawadi', '64.000': 'vierundsechzigtausend',  # Zahl las er falsch
                              '2027': 'Zweitausendsiebenundzwanzig'}}  # Jahreszahl sonst verschluckt

TEXTE = {
    'en': {
        1: 'Thaipoosam Cavadee, the most important festival of the Tamils in Mauritius.',
        2: 'It celebrates the victory of the god Murugan over the demon Surapadman.',
        3: 'It is celebrated at the full moon of the Tamil month of Thai.',
        4: 'Ten days before, the temple raises a flag. The devotees fast, pray and sleep on the floor.',
        5: 'They carry the cavadee, a decorated arch of wood and bamboo, and ask Murugan for help, often for sick '
           'relatives.',
        6: 'On the day of the festival, they bathe in the river and walk barefoot, often in silence, to the temple.',
        7: 'Some pierce their tongue and body with small lances. At the temple, milk is poured over the statue of '
           'Murugan.',
        8: 'The largest procession goes to Kovil Montagne.',
        9: 'Most Tamils came after 1835 as indentured labourers. A quarter of all Indian indentured labourers came '
           'from the Madras region.',
        10: 'In 2022, around 64,000 people gave Tamil or Tamil Hindu as their religion.',
        11: 'On the public holiday, government offices, schools and bank branches are closed. Anyone who has to work '
            'gets at least double pay.',
        12: 'In 2027, the festival falls on Friday, 22 January. You can find all public holidays in the explainer at '
            'gazet.morisyen.de.',
    },
    'fr': {
        1: 'Thaipoosam Cavadee, la fête la plus importante des Tamouls à Maurice.',
        2: 'Elle célèbre la victoire du dieu Muruga sur le démon Surapadman.',
        3: 'On la fête à la pleine lune du mois tamoul de Thai.',
        4: 'Dix jours avant, au temple, on hisse un drapeau. Les fidèles jeûnent, prient et dorment par terre.',
        5: "Ils portent le cavadee, une arche décorée en bois et en bambou, et demandent l'aide de Muruga, souvent "
           'pour des proches malades.',
        6: "Le jour de la fête, ils se baignent à la rivière et marchent pieds nus, souvent en silence, jusqu'au "
           'temple.',
        7: 'Certains se percent la langue et le corps avec de petites lances. Au temple, on verse du lait sur la '
           'statue de Muruga.',
        8: 'La plus grande procession se rend au Kovil Montagne.',
        9: 'La plupart des Tamouls sont arrivés après 1835 comme travailleurs engagés. Un quart de tous les engagés '
           'indiens venaient de la région de Madras.',
        10: 'En 2022, environ 64 000 personnes ont indiqué Tamil ou Tamil Hindu comme religion.',
        11: 'Ce jour férié, les administrations, les écoles et les agences bancaires sont fermées. Qui doit '
            'travailler est payé au moins le double.',
        12: 'En 2027, la fête tombe le vendredi 22 janvier. Tous les jours fériés sont dans le dossier sur '
            'gazet.morisyen.de.',
    },
}

# Wort-Anker je Szene (deutsch, englisch, französisch) in Wortfolge; bilden die deutschen Einsatzzeiten ab (lernvideo.T)
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('Tamilen', 'Tamils', 'Tamouls')],
    2: [('Sieg', 'victory', 'victoire'), ('Dämon', 'demon', 'démon')],
    3: [('Vollmond', 'full', 'lune'), ('Monat', 'month', '')],
    4: [('Tempel', 'temple', 'temple'), ('Fahne', 'flag', 'drapeau'), ('Fasten', 'fast', 'jeunes'),  # Erkennung schreibt „jeunes“
        ('beten', 'pray', 'prient'), ('schlafen', 'sleep', 'dorment')],
    5: [('geschmückten', 'decorated', ''), ('Bogen', 'arch', 'arche'), ('Holz', 'wood', 'bois'),
        ('Bambus', 'bamboo', 'bambou'), ('Hilfe', 'help', 'aide'), ('kranke', 'sick', 'malades')],
    6: [('Fluss', 'river', 'rivière'), ('barfuß', 'barefoot', 'pieds'), ('schweigend', 'silence', 'silence'),
        ('Tempel', 'temple', 'temple')],
    7: [('durchstechen', 'pierce', 'percent'), ('Zunge', 'tongue', 'langue'), ('kleinen', 'small', 'petites'),
        ('Tempel', 'temple', 'temple'), ('Milch', 'milk', 'lait'), ('über', 'over', 'sur'),
        ('Statue', 'statue', 'statue')],
    8: [('Prozession', 'procession', 'procession')],
    9: [('Tamilen', 'Tamils', 'Tamouls'), ('1835', '1835', '1835'), ('Vertragsarbeiter', 'labourers', 'engagés'),
        ('Viertel', 'quarter', 'quart'), ('indischen', 'Indian', 'indiens'), ('Region', 'Madras', 'région')],
    10: [('Menschen', 'people', 'personnes'), ('Religion', 'religion', 'religion')],
    11: [('Behörden', 'offices', 'administrations'), ('Schulen', 'schools', 'écoles'),
         ('Bankfilialen', 'bank', 'agences'), ('geschlossen', 'closed', 'fermées'), ('bekommt', 'gets', 'payer'),  # Erkennung schreibt „payer“
         ('doppelten', 'double', 'double')],
    12: [('2027', '2027', '2027'), ('Freitag', 'Friday', 'vendredi'), ('Alle', 'all', 'Tous')],
}

UI: dict[str, dict[str, str]] = {
    'en': {
        'Das Fest der Tamilen': 'The festival of the Tamils', 'Sieg über den Dämon Surapadman':
        'Victory over the demon Surapadman', 'Lanze „Vel“': 'Lance "Vel"', 'Vollmond': 'Full moon',
        'Januar': 'January', 'Februar': 'February', 'tamilischer Monat': 'Tamil month',
        '10 Tage vorher': '10 days before', 'Fahne am Tempel (Kodi Ettram)': 'Flag at the temple (Kodi Ettram)',
        'fasten': 'fast', 'beten': 'pray', 'am Boden schlafen': 'sleep on the floor', 'Der Cavadee': 'The cavadee',
        'Bogen aus Holz und Bambus': 'Arch of wood and bamboo', 'Bitte um Hilfe': 'Asking for help',
        'oft für kranke Angehörige': 'often for sick relatives', 'Am Festtag': 'On the day', 'Bad im Fluss':
        'Bath in the river', 'Tempel': 'Temple', 'barfuß': 'barefoot', 'oft schweigend': 'often in silence',
        'Manche durchstechen': 'Some pierce', 'Zunge und Körper mit kleinen Lanzen':
        'tongue and body with small lances', 'Am Tempel': 'At the temple', 'Milch über Murugans Statue':
        "Milk over Murugan's statue", 'Die größte Prozession': 'The largest procession', 'ab 1835': 'from 1835',
        'Indien': 'India', 'als Vertragsarbeiter': 'as indentured labourers', 'aus der Region Madras':
        'from the Madras region', 'aller indischen Vertragsarbeiter': 'of all Indian indentured labourers',
        'Volkszählung 2022': 'Census 2022', 'Religion: „Tamil“ oder „Tamil Hindu“':
        'Religion: "Tamil" or "Tamil Hindu"', '1 Figur = 1.000 Menschen': '1 figure = 1,000 people',
        'Am Feiertag geschlossen': 'Closed on the holiday', 'Behörden': 'Government offices', 'Schulen': 'Schools',
        'Bankfilialen': 'Bank branches', 'Arbeit am Feiertag': 'Working on the holiday',
        'mindestens doppelter Lohn': 'at least double pay', 'Thaipoosam Cavadee 2027': 'Thaipoosam Cavadee 2027',
        'Freitag': 'Friday', 'Dossier Feiertage auf Mauritius': 'Explainer: public holidays in Mauritius',
        'Stand: 27.12.2026': 'As of 27 Dec 2026', 'Dossier Feiertage': 'Explainer: public holidays',
        'Büro des Premierministers': "Prime Minister's Office",
        'Statistics Mauritius, Volkszählung 2022': 'Statistics Mauritius, Census 2022',
    },
    'fr': {
        'Das Fest der Tamilen': 'La fête des Tamouls', 'Sieg über den Dämon Surapadman':
        'Victoire sur le démon Surapadman', 'Lanze „Vel“': 'Lance « Vel »', 'Vollmond': 'Pleine lune',
        'Januar': 'Janvier', 'Februar': 'Février', 'tamilischer Monat': 'mois tamoul',
        '10 Tage vorher': '10 jours avant', 'Fahne am Tempel (Kodi Ettram)': 'Drapeau au temple (Kodi Ettram)',
        'fasten': 'jeûner', 'beten': 'prier', 'am Boden schlafen': 'dormir par terre', 'Der Cavadee': 'Le cavadee',
        'Bogen aus Holz und Bambus': 'Arche en bois et bambou', 'Bitte um Hilfe': "Demander de l'aide",
        'oft für kranke Angehörige': 'souvent pour des proches malades', 'Am Festtag': 'Le jour de la fête',
        'Bad im Fluss': 'Bain à la rivière', 'Tempel': 'Temple', 'barfuß': 'pieds nus',
        'oft schweigend': 'souvent en silence', 'Manche durchstechen': 'Certains se percent',
        'Zunge und Körper mit kleinen Lanzen': 'la langue et le corps avec de petites lances',
        'Am Tempel': 'Au temple', 'Milch über Murugans Statue': 'Du lait sur la statue de Muruga',
        'Die größte Prozession': 'La plus grande procession', 'ab 1835': 'dès 1835', 'Indien': 'Inde',
        'als Vertragsarbeiter': 'comme travailleurs engagés', 'aus der Region Madras': 'de la région de Madras',
        'aller indischen Vertragsarbeiter': 'de tous les engagés indiens', 'Volkszählung 2022':
        'Recensement 2022', 'Religion: „Tamil“ oder „Tamil Hindu“': 'Religion : « Tamil » ou « Tamil Hindu »',
        '1 Figur = 1.000 Menschen': '1 figure = 1 000 personnes', 'Am Feiertag geschlossen':
        'Fermé le jour férié', 'Behörden': 'Administrations', 'Schulen': 'Écoles', 'Bankfilialen':
        'Agences bancaires', 'Arbeit am Feiertag': 'Travail un jour férié',
        'mindestens doppelter Lohn': 'au moins le double du salaire',
        'Thaipoosam Cavadee 2027': 'Thaipoosam Cavadee 2027', 'Freitag': 'Vendredi',
        'Dossier Feiertage auf Mauritius': 'Dossier : les jours fériés à Maurice',
        'Stand: 27.12.2026': 'Situation au 27/12/2026', 'Dossier Feiertage': 'Dossier jours fériés',
        'Büro des Premierministers': 'Bureau du Premier ministre',
        'Statistics Mauritius, Volkszählung 2022': 'Statistics Mauritius, recensement 2022',
        'Murugan': 'Muruga', 'Mauritius': 'Maurice',
    },
}

QUELLEN = [
    ('Le Mauricien – Thaipoosam Cavadee : ferveur et dévotion pour Muruga (11.2.2025)',
     'https://www.lemauricien.com/actualites/societe/religion-et-fete-thaipoosam-cavadee-ferveur-et-devotion-pour-muruga/665352/'),
    ('Le Mauricien – Thaipoosam Cavadee : le temps des prières et de la dévotion (31.1.2026)',
     'https://www.lemauricien.com/actualites/societe/religion-thaipoosam-cavadee-le-temps-des-prieres-et-de-la-devotion/698149/'),
    ('Defimedia – Thaipoosam Cavadee : quand la foi marche pieds nus vers Muruga (1.2.2026)',
     'https://defimedia.info/thaipoosam-cavadee-quand-la-foi-marche-pieds-nus-vers-muruga'),
    ('Statistics Mauritius – 2022 Housing and Population Census, Vol. II',
     'https://statsmauritius.govmu.org/Documents/Census_and_Surveys/Census2022/HPC_TR_Vol2_Demography_Yr22.pdf'),
    ("Workers' Rights Act 2019 (consolidated, 9 August 2025)",
     "https://labour.govmu.org/Documents/Legislations/THE%20WORKERS%20RIGHTS%20Act%202019/"
     "A%20Consolidated%20Version%20of%20the%20Workers'%20Rights%20Act%202019%20as%20at%209%20August%202025.pdf"),
    ("Prime Minister's Office – Public Holidays 2027", 'https://pmo.govmu.org/Communique/Public_Holidays_2027.pdf'),
]

VORSCHAU_FOTO = None  # gezeichnet, siehe vorschau_grafik()
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Thaipoosam', 'Cavadee'], 'zahl': '22.1.2027',
           'zahl_text': 'das Fest der Tamilen', 'stand': 'FEIERTAGE AUF MAURITIUS', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Thaipoosam', 'Cavadee'], 'zahl': '22 Jan 2027',
           'zahl_text': 'the Tamil festival', 'stand': 'PUBLIC HOLIDAYS IN MAURITIUS', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Thaipoosam', 'Cavadee'], 'zahl': '22/01/2027',
           'zahl_text': 'la fête des Tamouls', 'stand': 'JOURS FÉRIÉS À MAURICE', 'foto': ''},
}


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: geschmückter Cavadee unter dem Vollmond."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    verlauf = cairo.LinearGradient(0, 0, 0, hoehe)
    verlauf.add_color_stop_rgb(0, *lv.hex_rgb(es.NAVY))
    verlauf.add_color_stop_rgb(1, *lv.hex_rgb(es.NAVY_TIEF))
    c.set_source(verlauf)
    c.paint()
    m = min(breite, hoehe) / 720
    c.scale(m, m)
    mx, my = breite / m / 2, hoehe / m / 2
    schein = cairo.RadialGradient(mx, my - 40, 0, mx, my - 40, 300)
    schein.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.25)
    schein.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
    c.set_source(schein)
    c.arc(mx, my - 40, 300, 0, 2 * math.pi)
    c.fill()
    mond(c, mx, my - 40, 120, 1.0, 1.0)
    cavadee(c, mx, my + 120, 480, 1.0, 1.0, 1.0, federn=1.0)
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


_SERIE = {'de': 'Feiertage auf Mauritius', 'en': 'Public holidays in Mauritius', 'fr': 'Les jours fériés à Maurice'}
YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Thaipoosam Cavadee: das Fest der Tamilen auf Mauritius #Shorts | Gazet Morisyen erklärt',
        'text': ('Thaipoosam Cavadee, das wichtigste Fest der Tamilen auf Mauritius: zehn Tage Fasten, der '
                 'geschmückte Cavadee, die Prozession barfuß vom Fluss zum Tempel und die Milch für Murugan. '
                 'Dazu Geschichte, Zahlen und was am Feiertag gilt.\n\n'
                 f'Reihe „{_SERIE["de"]}“. Alle Feiertage, Termine und Quellen im Dossier (Stand: 27.12.2026):\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (ElevenLabs, Stimme „Helmut“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Thaipoosam', 'Cavadee', 'Thaipusam', 'Tamilen', 'Feiertage', 'Shorts',
                 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Thaipoosam Cavadee: the Tamil festival in Mauritius #Shorts | Gazet Morisyen explains',
        'text': ('Thaipoosam Cavadee, the most important festival of the Tamils in Mauritius: ten days of fasting, '
                 'the decorated cavadee, the barefoot procession from the river to the temple and the milk for '
                 'Murugan. Plus history, figures and what applies on the public holiday.\n\n'
                 f'Series "{_SERIE["en"]}". All public holidays, dates and sources in our explainer '
                 f'(as of 27 December 2026):\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'Thaipoosam', 'Cavadee', 'Thaipusam', 'Tamil', 'public holidays', 'Shorts',
                 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Thaipoosam Cavadee : la fête des Tamouls à Maurice #Shorts | Gazet Morisyen explique',
        'text': ('Thaipoosam Cavadee, la fête la plus importante des Tamouls à Maurice : dix jours de jeûne, le '
                 'cavadee décoré, la procession pieds nus de la rivière au temple et le lait pour Muruga. Avec '
                 "l'histoire, les chiffres et ce qui s'applique ce jour férié."
                 f'\n\nSérie « {_SERIE["fr"]} ». Tous les jours fériés, dates et sources dans notre dossier '
                 f'(situation au 27 décembre 2026) :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'Thaipoosam', 'Cavadee', 'Thaipusam', 'Tamouls', 'jours fériés', 'Shorts',
                 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
