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
from lernvideo import HELL, L, ROT, Szene, T, WEISS, leinwand, phase, runde_box, text, zu_pil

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
    text(bild, (MITTE, 1060), 'Murugan', es.titel_schrift(110), anker='ma', deckkraft=phase(t, T(s, 1.76), 0.5))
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


SZENEN = [
    Szene(1, 'Thaipoosam Cavadee, das wichtigste Fest der Tamilen auf Mauritius.', '', szene_titel),
    Szene(2, 'Es feiert den Sieg des Gottes Murugan über den Dämon Surapadman.', 'Dossier Feiertage', szene_murugan),
    Szene(3, 'Gefeiert wird am Vollmond im tamilischen Monat Thai.', 'Dossier Feiertage', szene_vollmond,
          pause_nach=1.2),
    Szene(4, 'Zehn Tage vorher wird am Tempel eine Fahne gehisst. Die Gläubigen fasten, beten und schlafen auf dem '
             'Boden.', 'Le Mauricien', szene_fahne),
    Szene(5, 'Sie tragen den Cavadee, einen geschmückten Bogen aus Holz und Bambus, und bitten Murugan um Hilfe, '
             'oft für kranke Angehörige.', 'Le Mauricien', szene_tragen),
    Szene(6, 'Am Festtag baden sie im Fluss und ziehen barfuß, oft schweigend, zum Tempel.', 'Defimedia', platzhalter),
    Szene(7, 'Manche durchstechen Zunge und Körper mit kleinen Lanzen. Am Tempel wird Milch über Murugans Statue '
             'gegossen.', 'Le Mauricien', platzhalter),
    Szene(8, 'Die größte Prozession führt zum Kovil Montagne.', 'Dossier Feiertage', platzhalter),
    Szene(9, 'Die meisten Tamilen kamen nach 1835 als Vertragsarbeiter. Ein Viertel aller indischen '
             'Vertragsarbeiter kam aus der Region Madras.', 'Dossier Feiertage', platzhalter),
    Szene(10, '2022 gaben rund 64.000 Menschen Tamil oder Tamil Hindu als Religion an.',
          'Statistics Mauritius, Volkszählung 2022', platzhalter),
    Szene(11, 'Am Feiertag haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, bekommt '
              'mindestens den doppelten Lohn.', "Workers' Rights Act 2019", platzhalter, pause_nach=1.2),
    Szene(12, '2027 fällt das Fest auf Freitag, den 22. Januar. Alle Feiertage finden Sie im Dossier auf '
              'gazet.morisyen.de.', 'Büro des Premierministers', platzhalter, pause_nach=1.4),
]

# Sprecherstimme Deutsch wie beim Neujahr-Short: ElevenLabs „Helmut – Clear and Confident“; EN/FR Piper.
ELEVENLABS = {'de': 'Cqbq4nsuUe1we6J45miU'}
ELEVENLABS_EINSTELLUNGEN = {'speed': 1.10}  # ausnahmsweise schneller als bei Neujahr (1,06), damit es bei rund 90 s bleibt
# Helmut spricht „Cavadee“ sonst wie „Kawadé“; auf Mauritius sagt man „Kawadi“ (Kavadi)
ELEVENLABS_SPRECHEN = {'de': {'Cavadee': 'Kawadi', '64.000': 'vierundsechzigtausend'}}  # Zahl las er falsch
