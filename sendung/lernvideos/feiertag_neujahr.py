"""
Short „Neujahr auf Mauritius: ein Fest für alle“ (Dossier Feiertage, Teil 2 der Feiertags-Shorts).
Hochformat, bis 90 s. Grundlage ist allein der Eintrag „neujahr“ im Dossier Feiertage (Stand 25.12.2026).
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt
import math
import random

import cairo
from PIL import Image, ImageDraw

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import GRAU, HELL, L, ROT, Szene, T, WEISS, leinwand, phase, runde_box, sonne, text, zu_pil

STAMM = 'lernvideo-feiertag-neujahr'
STAND_DATUM = dt.date(2026, 12, 25)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/feiertage#feiertag-neujahr'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe

# Gruppenfarben wie auf der Dossier-Seite (helle Varianten für dunklen Grund); Neujahr ist „national“ (rot)
GRUPPEN = {'national': (255, 107, 114), 'hinduistisch': (245, 200, 74), 'christlich': (127, 166, 255),
           'muslimisch': (95, 207, 140), 'chinesisch': (53, 201, 165)}
AKZENT_PIL = GRUPPEN['national']
AKZENT = tuple(k / 255 for k in AKZENT_PIL)
GOLD = (1.0, 0.78, 0.25)
FUNKEN = [tuple(k / 255 for k in f) for f in GRUPPEN.values()] + [GOLD]


def zentriert(bild: Image.Image, y: float, inhalt: str, f, farbe=es.WEISS, a: float = 1.0, breite: int = 900,
              zeilenabstand: float = 1.2) -> float:
    """Text umbrochen und mittig um MITTE; gibt die y-Position unter dem Text zurück."""
    z = ImageDraw.Draw(bild)
    zeilen = es.umbrechen(z, inhalt, f, breite)
    for i, zl in enumerate(zeilen):
        text(bild, (MITTE, y + i * f.size * zeilenabstand), zl, f, farbe, 'ma', a)
    return y + len(zeilen) * f.size * zeilenabstand


def feuerwerk(c: cairo.Context, x: float, y: float, r: float, p: float, farbe, strahlen: int = 16,
              start_y: float | None = None, dreh: float = 0.0) -> None:
    """Rakete steigt von start_y auf (p 0–0,3) und zerplatzt bei (x, y) zu einem Funkenkranz (p 0,3–1)."""
    if p <= 0:
        return
    if start_y is not None and p < 0.3:  # Aufstieg mit Schweif
        q = lv_glatt(p / 0.3)
        yy = start_y + (y - start_y) * q
        schweif = cairo.LinearGradient(x, yy, x, yy + 140)
        schweif.add_color_stop_rgba(0, *GOLD, 0.9)
        schweif.add_color_stop_rgba(1, *GOLD, 0)
        c.set_source(schweif)
        c.set_line_width(5)
        c.move_to(x, yy)
        c.line_to(x, yy + 140)
        c.stroke()
        return
    q = (p - 0.3) / 0.7 if start_y is not None else p
    aus = lv_glatt(q * 1.15)  # Ausdehnung
    a = 1.0 - lv_glatt((q - 0.55) / 0.45)  # verglühen
    if a <= 0:
        return
    schein = cairo.RadialGradient(x, y, 0, x, y, r * aus)
    schein.add_color_stop_rgba(0, *farbe, 0.25 * a)
    schein.add_color_stop_rgba(1, *farbe, 0)
    c.set_source(schein)
    c.arc(x, y, r * aus * 1.1, 0, 2 * math.pi)
    c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(strahlen):
        w = dreh + k / strahlen * 2 * math.pi
        innen, aussen = r * aus * 0.45, r * aus
        c.set_source_rgba(*farbe, a)
        c.set_line_width(max(3.0, r * 0.05))
        c.move_to(x + math.cos(w) * innen, y + math.sin(w) * innen + 18 * q * q)
        c.line_to(x + math.cos(w) * aussen, y + math.sin(w) * aussen + 30 * q * q)
        c.stroke()
        c.set_source_rgba(1, 1, 1, a)
        c.arc(x + math.cos(w) * aussen, y + math.sin(w) * aussen + 30 * q * q, max(2.5, r * 0.04), 0, 2 * math.pi)
        c.fill()


def salve(t: float, start: float, versatz: float, takt: float, dauer: float) -> float:
    """Fortschritt 0–1 eines Feuerwerks, das ab start (einem Wort) mit Versatz im Takt wiederkehrt."""
    if t < start + versatz:
        return 0.0
    return min(1.0, ((t - start - versatz) % takt) / dauer)


def lv_glatt(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def szene_titel(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    for x, y, r, start, f, n in ((MITTE - 230, 470, 230, -0.55, 2, 18), (MITTE + 220, 400, 260, -0.2, 0, 20),
                                 (MITTE + 10, 640, 170, 0.5, 1, 14), (MITTE - 280, 700, 150, 1.3, 4, 14),
                                 (MITTE + 270, 690, 180, T(s, 2.08) - 0.6, 5, 16), (MITTE - 60, 380, 210, 3.0, 3, 18)):
        feuerwerk(c, x, y, r, phase(t, start, 2.6), FUNKEN[f], strahlen=n, start_y=min(880, y + 420), dreh=x * 0.01)
    c.set_source_rgba(*AKZENT, phase(t, T(s, 2.08), 0.6))
    runde_box(c, MITTE - 60, 1355, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    a = phase(t, 0, 0.4)
    text(bild, (MITTE, 940 + 30 * (1 - a)), L('Neujahr'), es.titel_schrift(150), anker='ma', deckkraft=a)
    text(bild, (MITTE, 1125 + 30 * (1 - a)), L('auf Mauritius'), es.titel_schrift(88), es.HELLBLAU, 'ma', a)
    text(bild, (MITTE, 1270), L('Ein Fest für alle').upper(), es.mono(36, True), AKZENT_PIL, 'ma',
         phase(t, T(s, 2.08), 0.6))  # „ein Fest für alle“
    return bild


def kalenderblatt(c: cairo.Context, x: float, y: float, b: float, h: float, a: float, kreis: float = 0.0) -> None:
    """Abreißkalender-Blatt: Kopf in Akzentfarbe, weiße Fläche; Text setzt blatt_text()."""
    if a <= 0:
        return
    c.set_source_rgba(1, 1, 1, 0.95 * a)
    runde_box(c, x, y, b, h, 22)
    c.fill()
    c.save()
    runde_box(c, x, y, b, h, 22)
    c.clip()
    c.set_source_rgba(*ROT, a)
    c.rectangle(x, y, b, h * 0.26)
    c.fill()
    c.restore()
    c.set_source_rgba(*es_navy(), 0.85 * a)  # Ringe oben
    for dx in (0.3, 0.7):
        c.arc(x + b * dx, y + 8, 12, 0, 2 * math.pi)
        c.fill()
    if kreis > 0:
        c.set_source_rgba(*GOLD, a)
        c.set_line_width(9)
        c.arc(x + b / 2, y + h * 0.62, b * 0.42, -math.pi / 2, -math.pi / 2 + 2 * math.pi * kreis)
        c.stroke()


def es_navy() -> tuple[float, float, float]:
    return tuple(k / 255 for k in es.NAVY)  # type: ignore[return-value]


def blatt_text(bild: Image.Image, x: float, y: float, b: float, h: float, tag: str, monat: str, a: float,
               gross: int = 210) -> None:
    text(bild, (x + b / 2, y + h * 0.13), monat.upper(), es.mono(int(b * 0.11), True), es.WEISS, 'mm', a)
    text(bild, (x + b / 2, y + h * 0.62), tag, es.titel_schrift(gross), es.NAVY, 'mm', a)


def szene_kalender(t: float, s: Szene) -> Image.Image:
    """31. Dezember reißt ab, darunter der 1. Januar; die Jahreszahl rollt von 2026 auf 2027."""
    fl, c = leinwand()
    x, y, b, h = MITTE - 230, 640, 460, 520
    a = phase(t, 0, 0.5)
    ab = phase(t, T(s, 3.86), 0.9)  # „Am 1. Januar“
    kalenderblatt(c, x, y, b, h, a * phase(t, T(s, 3.77), 0.4))  # 1. Januar liegt darunter
    c.save()  # 31. Dezember klappt nach unten weg
    c.translate(x + b, y)
    c.rotate(0.5 * ab)
    c.translate(0, 700 * ab * ab)
    kalenderblatt(c, -b, 0, b, h, a * (1 - ab))
    c.restore()
    bild = zu_pil(fl)
    if phase(t, T(s, 3.77), 0.4) > 0:
        blatt_text(bild, x, y, b, h, '1', L('Januar'), a * phase(t, T(s, 3.77), 0.4))
    if ab < 0.35:  # Text des abreißenden Blatts (nur solange es noch fast gerade hängt)
        blatt_text(bild, x, y + 700 * ab * ab, b, h, '31', L('Dezember'), a * (1 - ab / 0.35))
    rollen = phase(t, T(s, 4.04), 0.8)  # Jahreszahl
    f = es.titel_schrift(110)
    for jahr, dy, sicht in (('2026', -120 * rollen, 1 - rollen), ('2027', 120 * (1 - rollen), rollen)):
        text(bild, (MITTE, 330 + dy), jahr, f, AKZENT_PIL if jahr == '2027' else es.WEISS, 'ma', sicht * a)
    text(bild, (MITTE, 1260), L('Gregorianischer Kalender').upper(), es.mono(34, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 1.58), 0.6))
    return bild


def szene_zwei_tage(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    b, h, abstand = 330, 380, 60
    x1 = MITTE - b - abstand / 2
    x2 = MITTE + abstand / 2
    y = 700
    a1 = phase(t, T(s, 3.64), 0.5)  # „1.“
    a2 = phase(t, T(s, 4.40), 0.5)  # „2.“
    kalenderblatt(c, x1, y, b, h, a1, kreis=phase(t, T(s, 3.64) + 0.3, 0.7))
    kalenderblatt(c, x2, y, b, h, a2, kreis=phase(t, T(s, 4.40) + 0.3, 0.7))
    bild = zu_pil(fl)
    blatt_text(bild, x1, y, b, h, '1', L('Januar'), a1, 170)
    blatt_text(bild, x2, y, b, h, '2', L('Januar'), a2, 170)
    z = phase(t, T(s, 2.10), 0.6)  # „zwei Feiertage“
    text(bild, (MITTE, 330), '2', es.titel_schrift(220), AKZENT_PIL, 'ma', z)
    text(bild, (MITTE, 570), L('Feiertage'), es.titel_schrift(80), anker='ma', deckkraft=z)
    return bild


RASTER_X0, RASTER_Y0, RASTER_ZELLE = MITTE - 5 * 84, 560, 84
_ZUFALL = random.Random(2027)
RASTER_FARBEN = [list(GRUPPEN.values())[_ZUFALL.randrange(5)] for _ in range(100)]


def figur(c: cairo.Context, x: float, y: float, gr: float, farbe, a: float) -> None:
    """Personen-Piktogramm, Mittelpunkt (x, y), Höhe etwa 2 × gr."""
    c.set_source_rgba(*farbe, a)
    c.arc(x, y - gr * 0.55, gr * 0.32, 0, 2 * math.pi)
    c.fill()
    runde_box(c, x - gr * 0.42, y - gr * 0.12, gr * 0.84, gr * 0.9, gr * 0.3)
    c.fill()


def szene_alle(t: float, s: Szene) -> Image.Image:
    """100 Figuren; bei „alle Gemeinschaften“ leuchten alle in den fünf Gruppenfarben auf, bei „gemeinsam“ pulsiert es."""
    fl, c = leinwand()
    an = phase(t, T(s, 2.78), 1.0)  # „alle Gemeinschaften“
    puls = phase(t, T(s, 4.42), 0.3) * (1 - phase(t, T(s, 4.42) + 0.3, 0.6))  # „gemeinsam“
    for i in range(100):
        x = RASTER_X0 + (i % 10) * RASTER_ZELLE + RASTER_ZELLE / 2
        y = RASTER_Y0 + (i // 10) * RASTER_ZELLE + RASTER_ZELLE / 2
        welle = lv_glatt(an * 1.4 - ((i % 10) + (i // 10)) / 18 * 0.4)
        farbe = tuple(k / 255 for k in RASTER_FARBEN[i])
        figur(c, x, y, 34 * (1 + 0.12 * puls), GRAU, 0.45 * (1 - welle))
        figur(c, x, y, 34 * (1 + 0.12 * puls), farbe, welle)
    bild = zu_pil(fl)
    text(bild, (MITTE, 290), L('Ein Fest für alle'), es.titel_schrift(84), anker='ma', deckkraft=phase(t, 0, 0.6))
    zentriert(bild, 420, L('Alle Gemeinschaften der Insel feiern gemeinsam'), es.text_schrift(40), es.HELLBLAU,
              phase(t, T(s, 2.78), 0.6), breite=820)
    unten = RASTER_Y0 + 10 * RASTER_ZELLE + 40
    for k, (gruppe, farbe) in enumerate(GRUPPEN.items()):  # Legende der Gruppenfarben
        text(bild, (MITTE - 400 + k * 200, unten), L(gruppe.capitalize()), es.mono(22, True), farbe, 'ma', an)
    return bild


def szene_suedsommer(t: float, s: Szene) -> Image.Image:
    """Globus mit Äquator; die Südhalbkugel wird warm, die Sonne steigt (Motiv aus dem Weihnachts-Short)."""
    fl, c = leinwand()
    gx, gy, r = MITTE, 860, 330
    a = phase(t, 0, 0.5)
    c.set_source_rgba(1, 1, 1, 0.07 * a)
    c.arc(gx, gy, r, 0, 2 * math.pi)
    c.fill()
    w = phase(t, T(s, 1.26), 1.0)  # „fällt in den Südsommer“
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
    for k in (-60, -30, 30, 60):
        y = gy - r * math.sin(math.radians(k))
        halb = r * math.cos(math.radians(k))
        c.move_to(gx - halb, y)
        c.line_to(gx + halb, y)
        c.stroke()
    for k in (0.35, 0.7):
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
    c.set_source_rgba(*HELL, a)
    c.set_line_width(5)
    c.move_to(gx - r - 30, gy)
    c.line_to(gx + r + 30, gy)
    c.stroke()
    mx, my = gx, gy + r * math.sin(math.radians(20.2))  # Mauritius, 20° Süd
    p = phase(t, 0.2, 0.5)
    c.set_source_rgba(*ROT, p)
    c.arc(mx, my, 16 + 6 * (1 - p), 0, 2 * math.pi)
    c.fill()
    hoch = phase(t, T(s, 1.9), 1.4)  # „Südsommer“
    sonne(c, gx + 230, 1290 - 760 * hoch, hoch, dreh=t * 0.2)
    bild = zu_pil(fl)
    text(bild, (gx - r + 60, gy - 46), L('Äquator'), es.mono(28, True), es.HELLBLAU, 'la', a)
    text(bild, (mx + 30, my - 20), L('Mauritius'), es.titel_schrift(42), anker='la', deckkraft=p)
    zentriert(bild, 1300, L('Jahreswechsel im Südsommer'), es.titel_schrift(64), a=phase(t, T(s, 0.76), 0.6))
    return bild


def platzhalter(t: float, s: Szene) -> Image.Image:
    """Vorläufiges Bild, bis die Szene gezeichnet ist (der Ton wird vorher freigegeben)."""
    fl, _ = leinwand()
    bild = zu_pil(fl)
    text(bild, (MITTE, 900), f'Szene {s.nr}', es.titel_schrift(96), anker='ma')
    return bild


GOLD_PIL = (255, 199, 64)
STERNE = [(random.Random(k).uniform(60, 1000), random.Random(k + 99).uniform(150, 1500)) for k in range(70)]


def nacht(c: cairo.Context, a: float) -> None:
    """Nachthimmel: dunkler schleiern und Sterne funkeln lassen."""
    if a <= 0:
        return
    c.set_source_rgba(0.01, 0.03, 0.08, 0.55 * a)
    c.paint()
    for k, (x, y) in enumerate(STERNE):
        c.set_source_rgba(1, 1, 1, a * (0.35 + 0.3 * math.sin(k * 1.7)))
        c.arc(x, y, 1.6 + (k % 3) * 0.7, 0, 2 * math.pi)
        c.fill()


def haus(c: cairo.Context, x: float, y: float, b: float, licht: float, a: float) -> None:
    """Haus-Silhouette, Grundlinie bei y; Fenster leuchten mit licht (0–1)."""
    c.set_source_rgba(0.16, 0.24, 0.38, a)
    c.move_to(x - b / 2, y)
    c.line_to(x - b / 2, y - b * 0.55)
    c.line_to(x, y - b * 0.95)
    c.line_to(x + b / 2, y - b * 0.55)
    c.line_to(x + b / 2, y)
    c.close_path()
    c.fill()
    for fx, fy in ((-0.25, -0.38), (0.25, -0.38), (-0.25, -0.15), (0.25, -0.15)):
        c.set_source_rgba(*GOLD, a * (0.15 + 0.85 * licht))
        c.rectangle(x + fx * b - b * 0.08, y + fy * b - b * 0.08, b * 0.16, b * 0.14)
        c.fill()
    c.set_source_rgba(0.08, 0.12, 0.2, a)
    c.rectangle(x - b * 0.07, y - b * 0.22, b * 0.14, b * 0.22)
    c.fill()


def uhr(c: cairo.Context, x: float, y: float, r: float, p: float, a: float) -> None:
    """Uhr kurz vor Mitternacht; bei p = 1 stehen beide Zeiger auf 12."""
    c.set_source_rgba(1, 1, 1, 0.1 * a)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(6)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.stroke()
    for k in range(12):
        w = k / 12 * 2 * math.pi
        c.move_to(x + math.sin(w) * r * 0.82, y - math.cos(w) * r * 0.82)
        c.line_to(x + math.sin(w) * r * 0.92, y - math.cos(w) * r * 0.92)
        c.stroke()
    minute = -0.6 * (1 - p)  # Bogenmaß vor 12
    stunde = minute / 12
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, laenge, breite in ((stunde, 0.5, 9), (minute, 0.78, 6)):
        c.set_line_width(breite)
        c.move_to(x, y)
        c.line_to(x + math.sin(w) * r * laenge, y - math.cos(w) * r * laenge)
        c.stroke()


def szene_familien(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    nacht(c, phase(t, 0, 0.6))
    uhr(c, MITTE, 470, 150, phase(t, T(s, 0.5), T(s, 2.28) - T(s, 0.5)), phase(t, 0, 0.5))  # bis „Silvesternacht“
    licht = phase(t, T(s, 0.88), 0.8)  # „Familien“
    for k, (x, b) in enumerate(((MITTE - 270, 200), (MITTE, 260), (MITTE + 270, 210))):
        haus(c, x, 1180, b, phase(t, T(s, 0.88) + k * 0.25, 0.6), phase(t, 0.2, 0.5))
    c.set_source_rgba(0.12, 0.18, 0.3, phase(t, 0.2, 0.5))
    c.rectangle(0, 1180, lv.B, 16)
    c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 1260), L('Silvesternacht').upper(), es.mono(36, True), AKZENT_PIL, 'ma',
         phase(t, T(s, 2.28), 0.5))
    zentriert(bild, 1330, L('Viele Familien feiern zusammen'), es.titel_schrift(60), a=licht * phase(t, T(s, 2.92), 0.5))
    return bild


# Orte (lon, lat): Port-Louis und Grand-Baie aus lib/zeitung/orte.json, Albion (Westküste) und die Citadelle nach Karte
PORT_LOUIS, GRAND_BAIE, ALBION, CITADELLE = (57.5012, -20.1609), (57.5807, -20.0130), (57.405, -20.212), (57.509, -20.161)
KARTE_X0, KARTE_Y0, KARTE_H = MITTE - 215, 300, 540
# Küstenorte für Feuerwerk und Hotels (grob entlang der Küste, nur zur Illustration)
KUESTE = [(57.38, -20.40), (57.33, -20.47), (57.42, -20.22), (57.56, -20.02), (57.65, -19.99), (57.79, -20.18),
          (57.78, -20.30), (57.70, -20.42), (57.53, -20.51), (57.45, -20.45), (57.50, -20.16), (57.60, -20.28)]


def insel(c: cairo.Context, a: float, dunkel: float = 0.0):
    """Umriss von Mauritius (inseln.json); gibt die Umrechnung lon/lat → Bildpunkt zurück."""
    punkt = lv.insel_pfad(c, KARTE_X0, KARTE_Y0, KARTE_H)
    c.set_source_rgba(1, 1, 1, (0.12 - 0.05 * dunkel) * a)
    c.fill_preserve()
    c.set_source_rgba(*HELL, (0.7 - 0.3 * dunkel) * a)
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


def zelt(c: cairo.Context, x: float, y: float, gr: float, p: float, farbe) -> None:
    """Zelt klappt von unten auf (p 0–1), Grundlinie bei y."""
    if p <= 0:
        return
    h = gr * lv_glatt(p)
    c.set_source_rgba(*farbe, min(1.0, p * 2))
    c.move_to(x - gr * 0.7, y)
    c.line_to(x, y - h)
    c.line_to(x + gr * 0.7, y)
    c.close_path()
    c.fill()
    c.set_source_rgba(0.05, 0.1, 0.2, 0.6 * min(1.0, p * 2))
    c.move_to(x - gr * 0.12, y)
    c.line_to(x, y - h * 0.6)
    c.line_to(x + gr * 0.12, y)
    c.close_path()
    c.fill()


def szene_strand(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    punkt = insel(c, phase(t, 0, 0.5))
    ort(c, punkt, ALBION, t, T(s, 2.52))  # „Albion“
    sand = phase(t, T(s, 1.36), 0.6)  # „Strand“
    c.set_source_rgba(0.22, 0.5, 0.75, 0.55 * sand)  # Meer
    c.rectangle(0, 960, lv.B, 140)
    c.fill()
    c.set_source_rgba(0.93, 0.82, 0.6, 0.9 * sand)  # Sand
    c.move_to(0, 1090)
    for k in range(0, lv.B + 1, 60):
        c.line_to(k, 1090 + 10 * math.sin(k / 90 + t))
    c.line_to(lv.B, 1290)
    c.line_to(0, 1290)
    c.close_path()
    c.fill()
    farben = [tuple(v / 255 for v in f) for f in GRUPPEN.values()]
    for k in range(7):
        x = 130 + k * 125
        zelt(c, x, 1250 - (k % 2) * 40, 90 - (k % 3) * 10, phase(t, T(s, 4.74) + k * 0.18, 0.5), farben[k % 5])
    bild = zu_pil(fl)
    if phase(t, T(s, 2.52), 0.5) > 0:
        x, y = punkt(*ALBION)
        text(bild, (x - 30, y - 22), 'Albion', es.titel_schrift(42), anker='ra', deckkraft=phase(t, T(s, 2.52), 0.5))
    text(bild, (MITTE, 1320), L('Zelte am Strand, ab 30. Dezember'), es.titel_schrift(52), anker='ma',
         deckkraft=phase(t, T(s, 5.54), 0.5))  # „30. Dezember“
    return bild


def szene_feuerwerk(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    nacht(c, phase(t, 0, 0.6))
    punkt = insel(c, 1.0, dunkel=phase(t, 0, 0.6))
    for k, lonlat in enumerate(KUESTE):  # „überall auf der Insel Feuerwerk“
        x, y = punkt(*lonlat)
        feuerwerk(c, x, y, 70 + (k % 3) * 15, salve(t, T(s, 0.8), k * 0.22, 2.3, 2.0), FUNKEN[k % 6],
                  strahlen=12, dreh=k)
    hotels = phase(t, T(s, 5.12), 0.5)  # „Hotels“
    hotel_orte = [(80, 1060), (300, 1100), (520, 1060), (740, 1100), (960, 1060)]
    for k, (x, y) in enumerate(hotel_orte):
        c.set_source_rgba(0.85, 0.9, 1, hotels)
        runde_box(c, x - 50, y - 110, 100, 110, 8)
        c.fill()
        for r in range(3):
            for f in range(3):
                c.set_source_rgba(*GOLD, hotels * 0.9)
                c.rectangle(x - 36 + f * 26, y - 96 + r * 30, 18, 18)
                c.fill()
        feuerwerk(c, x, y - 230, 90, phase(t, T(s, 5.12) + 0.3 + k * 0.2, 2.2), FUNKEN[(k + 2) % 6], strahlen=12)
    bild = zu_pil(fl)
    text(bild, (MITTE, 1180), L('Um Mitternacht').upper(), es.mono(36, True), AKZENT_PIL, 'ma',
         phase(t, T(s, 0.8), 0.5))
    zentriert(bild, 1250, L('Feuerwerk auf der ganzen Insel'), es.titel_schrift(58), a=phase(t, T(s, 3.08), 0.5))
    return bild


def boot(c: cairo.Context, x: float, y: float, a: float) -> None:
    c.set_source_rgba(*WEISS, a)
    c.move_to(x - 70, y)
    c.line_to(x + 70, y)
    c.line_to(x + 50, y + 30)
    c.line_to(x - 50, y + 30)
    c.close_path()
    c.fill()
    c.set_line_width(5)
    c.move_to(x - 10, y)
    c.line_to(x - 10, y - 80)
    c.stroke()
    c.move_to(x - 4, y - 76)
    c.line_to(x + 40, y - 10)
    c.line_to(x - 4, y - 10)
    c.close_path()
    c.fill()


def szene_grand_baie(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    nacht(c, 1.0)
    punkt = insel(c, 1.0, dunkel=1.0)
    ort(c, punkt, GRAND_BAIE, t, T(s, 0.8))  # „Grand-Baie“
    a = phase(t, T(s, 1.46), 0.6)
    c.set_source_rgba(0.15, 0.35, 0.6, 0.6 * a)  # Bucht
    c.save()
    c.translate(MITTE, 1180)
    c.scale(1.0, 0.32)
    c.arc(0, 0, 440, 0, 2 * math.pi)
    c.restore()
    c.fill()
    for k, x in enumerate((MITTE - 240, MITTE, MITTE + 240)):
        y = 1180 + (k % 2) * 30 + 6 * math.sin(t * 2 + k)
        boot(c, x, y, a)
        feuerwerk(c, x + 10, 880 - (k % 2) * 60, 120, phase(t, T(s, 2.88) - 0.7 + k * 0.25, 2.0), FUNKEN[k * 2 % 6],
                  start_y=y - 90, strahlen=14)
    bild = zu_pil(fl)
    if phase(t, T(s, 0.8), 0.5) > 0:
        x, y = punkt(*GRAND_BAIE)
        text(bild, (x + 30, y - 40), 'Grand-Baie', es.titel_schrift(42), anker='la', deckkraft=phase(t, T(s, 0.8), 0.5))
    text(bild, (MITTE, 1330), L('Feuerwerk von Booten'), es.titel_schrift(58), anker='ma',
         deckkraft=phase(t, T(s, 2.88), 0.5))  # „Booten“
    return bild


def festung(c: cairo.Context, x: float, y: float, a: float) -> None:
    """Festung mit Zinnen auf einem Hügel, Grundlinie (Hügelkuppe) bei y."""
    c.set_source_rgba(0.12, 0.2, 0.33, a)  # Hügel
    c.move_to(x - 300, y + 220)
    c.curve_to(x - 160, y + 10, x + 160, y + 10, x + 300, y + 220)
    c.close_path()
    c.fill()
    c.set_source_rgba(0.75, 0.8, 0.9, a)
    c.rectangle(x - 120, y - 70, 240, 80)
    c.fill()
    for k in range(7):
        c.rectangle(x - 120 + k * 36, y - 95, 24, 26)
        c.fill()
    c.set_source_rgba(0.12, 0.2, 0.33, a)
    c.arc(x, y + 10, 26, math.pi, 2 * math.pi)
    c.fill()


def szene_citadelle(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    nacht(c, 1.0)
    a = phase(t, T(s, 0.5), 0.6)
    for k in range(14):  # Stadt unten
        h = 60 + (k * 37) % 110
        c.set_source_rgba(0.14, 0.21, 0.34, a)
        c.rectangle(40 + k * 70, 1260 - h, 58, h)
        c.fill()
        c.set_source_rgba(*GOLD, 0.6 * a)
        c.rectangle(55 + k * 70, 1250 - h + 18, 10, 10)
        c.fill()
    for k, (x, y, r) in enumerate(((180, 720, 130), (520, 600, 160), (860, 700, 140), (350, 860, 100), (700, 860, 110))):
        feuerwerk(c, x, y, r, salve(t, T(s, 3.38), k * 0.25, 1.9, 1.8), FUNKEN[k % 6], strahlen=14, dreh=k)
    festung(c, 230, 1080, phase(t, T(s, 1.0), 0.6))  # „Citadelle“
    bild = zu_pil(fl)
    text(bild, (230, 1300), 'Citadelle', es.titel_schrift(44), anker='ma', deckkraft=phase(t, T(s, 1.0), 0.5))
    text(bild, (760, 1300), L('Port-Louis'), es.titel_schrift(44), es.HELLBLAU, 'ma', phase(t, T(s, 1.8), 0.5))
    zentriert(bild, 360, L('Mehrere Feuerwerke gleichzeitig'), es.titel_schrift(58), a=phase(t, T(s, 3.38), 0.5))
    return bild


def blaulicht(c: cairo.Context, x: float, y: float, t: float, a: float) -> None:
    blink = 0.5 + 0.5 * math.sin(t * 9 + x)
    schein = cairo.RadialGradient(x, y, 0, x, y, 46)
    schein.add_color_stop_rgba(0, 0.3, 0.55, 1, 0.8 * a * blink)
    schein.add_color_stop_rgba(1, 0.3, 0.55, 1, 0)
    c.set_source(schein)
    c.arc(x, y, 46, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(0.6, 0.8, 1, a)
    runde_box(c, x - 12, y - 8, 24, 16, 5)
    c.fill()


def helm(c: cairo.Context, x: float, y: float, gr: float, a: float) -> None:
    """Feuerwehrhelm, Mittelpunkt der Krempe bei (x, y)."""
    c.set_source_rgba(*ROT, a)
    c.arc(x, y, gr, math.pi, 2 * math.pi)
    c.fill()
    runde_box(c, x - gr * 1.3, y - 4, gr * 2.6, gr * 0.28, gr * 0.1)
    c.fill()
    c.set_source_rgba(*GOLD, a)
    c.rectangle(x - gr * 0.12, y - gr * 0.95, gr * 0.24, gr * 0.9)
    c.fill()


FEUERWEHR = 250  # Feuerwehrleute zum Jahreswechsel 2025/26 (L'Express, 29.12.2025)


def szene_sicherheit(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    nacht(c, 1.0)
    weg = 1 - phase(t, T(s, 4.16), 0.6)  # Karte tritt zurück, „Die Feuerwehr …“
    punkt = insel(c, 0.4 + 0.6 * weg, dunkel=1.0)
    for k, lonlat in enumerate(KUESTE[:10]):
        x, y = punkt(*lonlat)
        blaulicht(c, x, y, t, phase(t, T(s, 0.74) + k * 0.12, 0.4) * weg)  # „Polizei“
    zahl = phase(t, T(s, 4.32), T(s, 8.1) - T(s, 4.32))  # zählt bis „250“
    h = phase(t, T(s, 4.32), 0.5)
    helm(c, MITTE - 250, 1110, 70, h)
    bild = zu_pil(fl)
    text(bild, (MITTE, 960), L('Polizei verstärkt unterwegs'), es.titel_schrift(54), anker='ma',
         deckkraft=phase(t, T(s, 1.16), 0.5) * weg)
    if h > 0:
        text(bild, (MITTE - 140, 1000), f'{round(FEUERWEHR * zahl)}{"+" if zahl >= 1 else ""}', es.titel_schrift(150),
             AKZENT_PIL, 'la', h)
        text(bild, (MITTE, 1210), L('Feuerwehrleute im Einsatz'), es.titel_schrift(52), anker='ma', deckkraft=h)
        text(bild, (MITTE, 1290), L('Jahreswechsel 2025/26').upper(), es.mono(30, True), es.HELLBLAU, 'ma',
             phase(t, T(s, 5.26), 0.5))
    return bild


def gebaeude(c: cairo.Context, art: str, x: float, y: float, a: float) -> None:
    """Amt (Säulen), Schule (Glocke), Bank (Münze); Grundlinie bei y, etwa 200 breit (wie im Weihnachts-Short)."""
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
        c.arc(x, y - 135, 14, 0, 2 * math.pi)
        c.stroke()
        c.rectangle(x - 22, y - 60, 44, 60)
        c.stroke()
    else:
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


WORT_GEBAEUDE = (2.0, 2.62, 3.48)  # „Behörden“, „Schulen“, „Bankfilialen“


def szene_geschlossen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    arten = (('amt', 'Behörden'), ('schule', 'Schulen'), ('bank', 'Bankfilialen'))
    xs = (MITTE - 290, MITTE, MITTE + 290)
    for i, (art, _) in enumerate(arten):
        gebaeude(c, art, xs[i], 680, phase(t, T(s, WORT_GEBAEUDE[i]), 0.5))
        schloss(c, xs[i] + 80, 500, phase(t, T(s, 4.44) + i * 0.2, 0.4))  # „geschlossen“
    zwei = phase(t, T(s, 5.92), 0.6)  # „Wer arbeiten muss …“
    for k in range(6):
        for j, x in enumerate((MITTE - 90, MITTE + 90)):
            h = phase(t, T(s, 6.08) + j * 0.5 + k * 0.06, 0.25)
            if h > 0:
                for fuellen in (True, False):
                    c.save()
                    c.translate(x, 1220 - k * 34)
                    c.scale(1, 0.32)
                    c.arc(0, 0, 72, 0, 2 * math.pi)
                    c.restore()
                    if fuellen:
                        c.set_source_rgba(*GOLD, h * zwei)
                        c.fill()
                    else:
                        c.set_source_rgba(0.55, 0.4, 0.1, h * zwei)
                        c.set_line_width(2)
                        c.stroke()
    bild = zu_pil(fl)
    text(bild, (MITTE, 330), L('An beiden Feiertagen geschlossen'), es.titel_schrift(56), anker='ma',
         deckkraft=phase(t, T(s, 0.8), 0.5))  # „An beiden Feiertagen“
    for i, (_, name) in enumerate(arten):
        text(bild, (xs[i], 720), L(name), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, T(s, WORT_GEBAEUDE[i]), 0.5))
    text(bild, (MITTE, 860), L('Arbeit am Feiertag'), es.titel_schrift(56), anker='ma', deckkraft=zwei)
    text(bild, (MITTE + 210, 1040), '2×', es.titel_schrift(110), GOLD_PIL, 'la', phase(t, T(s, 8.28), 0.5))  # „doppelten“
    text(bild, (MITTE, 1290), L('mindestens doppelter Lohn'), es.text_schrift(48), es.WEISS, 'ma',
         phase(t, T(s, 8.28), 0.5))
    return bild


WOCHENTAG_KURZ = ('Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So')
TERMINE = {2027: (dt.date(2027, 1, 1), dt.date(2027, 1, 2)), 2028: (dt.date(2028, 1, 1), dt.date(2028, 1, 2))}
ERSATZTAG = dt.date(2028, 1, 3)  # 2.1.2028 ist ein Sonntag: Montag frei nach der Sonntagsregel (Dossier Feiertage)


def tag_kurz(tag: dt.date) -> str:
    wt = L(WOCHENTAG_KURZ[tag.weekday()])
    if lv.SPRACHE == 'en':
        return f'{wt} {tag.day} Jan'
    return f'{wt} {tag.day}.{tag.month}.' if lv.SPRACHE == 'de' else f'{wt} {tag.day}/{tag.month}'


def szene_termin(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    weg = 1 - phase(t, T(s, 4.46), 0.6)  # Kalender weichen der Schlusskarte, „Alle Feiertage …“
    reihen = ((2027, 560, T(s, 2.08)), (2028, 860, T(s, 2.64)))
    for jahr, y, start in reihen:
        for k, x in enumerate((MITTE - 200, MITTE + 200)):
            a = phase(t, start + k * 0.2, 0.5) * weg
            if a > 0:
                c.set_source_rgba(1, 1, 1, 0.95 * a)
                runde_box(c, x - 170, y, 340, 140, 20)
                c.fill()
    ersatz = phase(t, T(s, 3.18), 0.5) * weg  # „Januar“
    if ersatz > 0:
        c.set_source_rgba(*GOLD, ersatz)
        runde_box(c, MITTE - 330, 1040, 660, 90, 20)
        c.fill()
    schluss = phase(t, T(s, 4.5), 0.7)
    if schluss > 0:
        c.set_source_rgba(*AKZENT, schluss)
        runde_box(c, MITTE - 60, 1180, 120, 10, 5)
        c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 330), L('Jedes Jahr am 1. und 2. Januar'), es.titel_schrift(56), anker='ma',
         deckkraft=phase(t, T(s, 0.5), 0.5) * weg)
    for jahr, y, start in reihen:
        text(bild, (MITTE, y - 50), str(jahr), es.mono(34, True), es.HELLBLAU, 'ma', phase(t, start, 0.5) * weg)
        for k, (x, tag) in enumerate(zip((MITTE - 200, MITTE + 200), TERMINE[jahr])):
            text(bild, (x, y + 70), tag_kurz(tag), es.titel_schrift(56), es.NAVY, 'mm',
                 phase(t, start + k * 0.2, 0.5) * weg)
    text(bild, (MITTE, 1085), f'{tag_kurz(ERSATZTAG)} {L("frei (Sonntagsregel)")}', es.titel_schrift(40), es.NAVY,
         'mm', ersatz)
    if schluss > 0:  # Schlusskarte: Logo, Adresse, Dossier mit Stand
        logo = es.logo_weiss(220, round(schluss, 2))
        bild.paste(logo, (MITTE - 110, 560), logo)
        text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=schluss)
        text(bild, (MITTE, 980), L('Dossier Feiertage auf Mauritius'), es.text_schrift(44), es.HELLBLAU, 'ma',
             schluss)
        text(bild, (MITTE, 1060), L('Stand: 25.12.2026').upper(), es.mono(28, True), AKZENT_PIL, 'ma', schluss)
    return bild


SZENEN = [
    Szene(1, 'Neujahr auf Mauritius, ein Fest für alle.', '', szene_titel),
    Szene(2, 'Neujahr folgt dem gregorianischen Kalender. Am 1. Januar beginnt das neue Jahr.',
          'Dossier Feiertage', szene_kalender),
    Szene(3, 'Mauritius gönnt sich dafür zwei Feiertage, den 1. und den 2. Januar.', 'Dossier Feiertage',
          szene_zwei_tage),
    Szene(4, 'Es ist eines der wenigen Feste, die alle Gemeinschaften der Insel gemeinsam feiern.',
          'Dossier Feiertage', szene_alle),
    Szene(5, 'Der Jahreswechsel fällt in den Südsommer.', 'Dossier Feiertage', szene_suedsommer, pause_nach=1.2),
    Szene(6, 'Viele Familien verbringen die Silvesternacht zusammen.', 'Dossier Feiertage', szene_familien),
    Szene(7, 'Viele feiern am Strand, etwa in Albion. Manche bauen ihr Zelt schon am 30. Dezember auf.',
          "L'Express", szene_strand, pause_nach=1.2),
    Szene(8, 'Um Mitternacht gibt es überall auf der Insel Feuerwerk. Viele Hotels veranstalten eigene.',
          "L'Express", szene_feuerwerk),
    Szene(9, 'In Grand-Baie wird das Feuerwerk oft von Booten abgeschossen.', "L'Express", szene_grand_baie),
    Szene(10, 'Von der Citadelle über Port-Louis sieht man mehrere Feuerwerke gleichzeitig.', "L'Express",
          szene_citadelle, pause_nach=1.2),
    Szene(11, 'Die Polizei ist in dieser Nacht verstärkt unterwegs. Die Feuerwehr hatte zum Jahreswechsel 2026 '
              'mehr als 250 Kräfte im Einsatz.', "L'Express", szene_sicherheit, pause_nach=1.2),
    Szene(12, 'An beiden Feiertagen haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, '
              'bekommt mindestens den doppelten Lohn.', "Workers' Rights Act 2019", szene_geschlossen, pause_nach=1.2),
    Szene(13, 'Neujahr ist jedes Jahr am 1. und 2. Januar. Alle Feiertage finden Sie im Dossier auf '
              'gazet.morisyen.de.', 'Büro des Premierministers', szene_termin, pause_nach=1.4),
]

# Sprecherstimme Deutsch: ElevenLabs „Helmut – Clear and Confident“ (Stimmenbibliothek, Nachrichtenstil),
# gewählt am 26.12.2026 statt Piper/Thorsten. EN/FR vorerst Piper wie bei Weihnachten.
ELEVENLABS = {'de': 'Cqbq4nsuUe1we6J45miU'}
ELEVENLABS_EINSTELLUNGEN = {'speed': 1.06}  # Helmut spricht ruhig; so bleibt das Short unter 90 s

TEXTE = {
    'en': {
        1: 'New Year in Mauritius, a festival for everyone.',
        2: 'New Year follows the Gregorian calendar. The new year begins on 1 January.',
        3: 'Mauritius has two public holidays for it, 1 and 2 January.',
        4: "It is one of the few festivals that all of the island's communities celebrate together.",
        5: 'The turn of the year falls in the southern summer.',
        6: "Many families spend New Year's Eve together.",
        7: 'Many celebrate on the beach, for example in Albion. Some pitch their tent as early as 30 December.',
        8: 'At midnight there are fireworks all over the island. Many hotels put on their own.',
        9: 'In Grand Baie, the fireworks are often launched from boats.',
        10: 'From the Citadel above Port Louis you can see several fireworks displays at once.',
        11: 'Police patrols are stepped up that night. The fire service had more than 250 firefighters on duty '
            'for the turn of the year 2026.',
        12: 'On both public holidays, government offices, schools and bank branches are closed. Anyone who has to '
            'work gets at least double pay.',
        13: 'New Year is on 1 and 2 January every year. You can find all public holidays in the explainer at '
            'gazet.morisyen.de.',
    },
    'fr': {
        1: 'Le Nouvel An à Maurice, une fête pour tous.',
        2: 'Le Nouvel An suit le calendrier grégorien. La nouvelle année commence le 1er janvier.',
        3: "Maurice s'offre pour l'occasion deux jours fériés, le 1er et le 2 janvier.",
        4: "C'est l'une des rares fêtes que toutes les communautés de l'île célèbrent ensemble.",
        5: "Le passage à la nouvelle année tombe en plein été austral.",
        6: 'Beaucoup de familles passent la nuit de la Saint-Sylvestre ensemble.',
        7: 'Beaucoup font la fête sur la plage, par exemple à Albion. Certains plantent leur tente dès le '
           '30 décembre.',
        8: "À minuit, des feux d'artifice sont tirés partout sur l'île. De nombreux hôtels organisent les leurs.",
        9: "À Grand-Baie, les feux d'artifice sont souvent tirés depuis des bateaux.",
        10: "Depuis la Citadelle, au-dessus de Port-Louis, on voit plusieurs feux d'artifice en même temps.",
        11: 'La police est renforcée cette nuit-là. Les pompiers avaient mobilisé plus de 250 agents pour le '
            'passage à 2026.',
        12: 'Les deux jours fériés, les administrations, les écoles et les agences bancaires sont fermées. Qui doit '
            'travailler est payé au moins le double.',
        13: 'Le Nouvel An tombe chaque année le 1er et le 2 janvier. Tous les jours fériés sont dans le dossier sur '
            'gazet.morisyen.de.',
    },
}

# Wort-Anker je Szene (deutsch, englisch, französisch) in Wortfolge; bilden die deutschen Einsatzzeiten ab (lernvideo.T)
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('Mauritius', 'Mauritius', 'Maurice'), ('Fest', 'festival', 'fête')],
    2: [('Kalender', 'calendar', 'calendrier'), ('1.', '1st', '1er')],
    3: [('zwei', 'two', 'deux'), ('1.', '1st', '1er'), ('2.', '2nd', '2')],
    4: [('Feste', 'festivals', 'fêtes'), ('alle', 'all', 'toutes'), ('gemeinsam', 'together', 'ensemble')],
    5: [('Jahreswechsel', 'turn', 'passage'), ('fällt', 'falls', 'tombe'), ('Südsommer', 'summer', '')],
    6: [('Familien', 'families', 'familles'), ('zusammen', 'together', 'ensemble')],
    7: [('Strand', 'beach', 'plage'), ('Albion', 'Albion', 'Albion'), ('Zelt', 'tent', 'tente'), ('30', '30', '30')],
    8: [('Mitternacht', 'midnight', 'minuit'), ('Feuerwerk', 'fireworks', 'feux'), ('Hotels', 'hotels', 'hôtels')],
    9: [('Gran', 'Grand', 'Grand'), ('Booten', 'boats', 'bateaux')],
    10: [('Citadelle', 'Citadel', 'Citadelle'), ('über', 'above', ''), ('Port', '', 'Port'),
         ('Feuerwerke', 'fireworks', 'feux')],
    11: [('Polizei', 'patrols', 'police'), ('Feuerwehr', 'fire', 'pompiers'), ('250', '250', '250')],
    12: [('Behörden', 'offices', 'administrations'), ('Schulen', 'schools', 'écoles'), ('Bankfilialen', 'bank', 'agences'),
         ('geschlossen', 'closed', 'fermées'), ('doppelten', 'double', 'double')],
    13: [('1.', '1st', '1er'), ('2.', '2nd', '2'), ('Januar', 'January', 'janvier'), ('Alle', 'all', 'Tous')],
}

UI: dict[str, dict[str, str]] = {
    'en': {
        'Neujahr': 'New Year', 'auf Mauritius': 'in Mauritius', 'Ein Fest für alle': 'A festival for everyone',
        'Januar': 'January', 'Dezember': 'December', 'Gregorianischer Kalender': 'Gregorian calendar',
        'Feiertage': 'public holidays', 'Alle Gemeinschaften der Insel feiern gemeinsam':
        "All of the island's communities celebrate together", 'National': 'National', 'Hinduistisch': 'Hindu',
        'Christlich': 'Christian', 'Muslimisch': 'Muslim', 'Chinesisch': 'Chinese', 'Äquator': 'Equator',
        'Mauritius': 'Mauritius', 'Jahreswechsel im Südsommer': 'New Year in the southern summer',
        'Silvesternacht': "New Year's Eve", 'Viele Familien feiern zusammen': 'Many families celebrate together',
        'Zelte am Strand, ab 30. Dezember': 'Tents on the beach from 30 December', 'Um Mitternacht': 'At midnight',
        'Feuerwerk auf der ganzen Insel': 'Fireworks all over the island', 'Feuerwerk von Booten':
        'Fireworks from boats', 'Mehrere Feuerwerke gleichzeitig': 'Several displays at once',
        'Polizei verstärkt unterwegs': 'More police on patrol', 'Feuerwehrleute im Einsatz': 'firefighters on duty',
        'Jahreswechsel 2025/26': 'New Year 2025/26', 'An beiden Feiertagen geschlossen': 'Closed on both holidays',
        'Behörden': 'Government offices', 'Schulen': 'Schools', 'Bankfilialen': 'Bank branches',
        'Arbeit am Feiertag': 'Working on the holiday', 'mindestens doppelter Lohn': 'at least double pay',
        'Jedes Jahr am 1. und 2. Januar': 'Every year on 1 and 2 January', 'frei (Sonntagsregel)':
        'off (Sunday rule)', 'Mo': 'Mon', 'Di': 'Tue', 'Mi': 'Wed', 'Do': 'Thu', 'Fr': 'Fri', 'Sa': 'Sat', 'So': 'Sun',
        'Dossier Feiertage auf Mauritius': 'Explainer: public holidays in Mauritius',
        'Stand: 25.12.2026': 'As of 25 Dec 2026', 'Dossier Feiertage': 'Explainer: public holidays',
        'Büro des Premierministers': "Prime Minister's Office", 'Port-Louis': 'Port Louis',
    },
    'fr': {
        'Neujahr': 'Nouvel An', 'auf Mauritius': 'à Maurice', 'Ein Fest für alle': 'Une fête pour tous',
        'Januar': 'Janvier', 'Dezember': 'Décembre', 'Gregorianischer Kalender': 'Calendrier grégorien',
        'Feiertage': 'jours fériés', 'Alle Gemeinschaften der Insel feiern gemeinsam':
        "Toutes les communautés de l'île font la fête ensemble", 'National': 'National', 'Hinduistisch': 'Hindoue',
        'Christlich': 'Chrétienne', 'Muslimisch': 'Musulmane', 'Chinesisch': 'Chinoise', 'Äquator': 'Équateur',
        'Mauritius': 'Maurice', 'Jahreswechsel im Südsommer': 'Le Nouvel An en plein été austral',
        'Silvesternacht': 'Saint-Sylvestre', 'Viele Familien feiern zusammen': 'Beaucoup de familles fêtent ensemble',
        'Zelte am Strand, ab 30. Dezember': 'Tentes sur la plage dès le 30 décembre', 'Um Mitternacht': 'À minuit',
        'Feuerwerk auf der ganzen Insel': "Feux d'artifice sur toute l'île", 'Feuerwerk von Booten':
        "Feux d'artifice depuis des bateaux", 'Mehrere Feuerwerke gleichzeitig': "Plusieurs feux d'artifice à la fois",
        'Polizei verstärkt unterwegs': 'Police renforcée', 'Feuerwehrleute im Einsatz': 'pompiers mobilisés',
        'Jahreswechsel 2025/26': 'Nouvel An 2025/26', 'An beiden Feiertagen geschlossen':
        'Fermé les deux jours fériés', 'Behörden': 'Administrations', 'Schulen': 'Écoles',
        'Bankfilialen': 'Agences bancaires', 'Arbeit am Feiertag': 'Travail un jour férié',
        'mindestens doppelter Lohn': 'au moins le double du salaire', 'Jedes Jahr am 1. und 2. Januar':
        'Chaque année les 1er et 2 janvier', 'frei (Sonntagsregel)': 'férié (règle du dimanche)',
        'Mo': 'lu', 'Di': 'ma', 'Mi': 'me', 'Do': 'je', 'Fr': 've', 'Sa': 'sa', 'So': 'di',
        'Dossier Feiertage auf Mauritius': 'Dossier : les jours fériés à Maurice',
        'Stand: 25.12.2026': 'Situation au 25/12/2026', 'Dossier Feiertage': 'Dossier jours fériés',
        'Büro des Premierministers': 'Bureau du Premier ministre',
    },
}

QUELLEN = [
    ('allAfrica / L\'Express – Feux d\'artifice (31.12.2025)', 'https://fr.allafrica.com/stories/202512310305.html'),
    ('allAfrica / L\'Express – Sécurité, pompiers (29.12.2025)', 'https://fr.allafrica.com/stories/202512290350.html'),
    ('allAfrica / L\'Express – Plage d\'Albion (01.01.2026)', 'https://fr.allafrica.com/stories/202601010113.html'),
    ("Workers' Rights Act 2019 (consolidated, 9 August 2025)",
     "https://labour.govmu.org/Documents/Legislations/THE%20WORKERS%20RIGHTS%20Act%202019/"
     "A%20Consolidated%20Version%20of%20the%20Workers'%20Rights%20Act%202019%20as%20at%209%20August%202025.pdf"),
    ("Prime Minister's Office – Public Holidays 2027", 'https://pmo.govmu.org/Communique/Public_Holidays_2027.pdf'),
]

VORSCHAU_FOTO = None  # gezeichnet, siehe vorschau_grafik()
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Neujahr', 'auf Mauritius'], 'zahl': '1.+2. Jan.',
           'zahl_text': 'ein Fest für alle', 'stand': 'FEIERTAGE AUF MAURITIUS', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['New Year', 'in Mauritius'], 'zahl': '1+2 Jan',
           'zahl_text': 'a festival for everyone', 'stand': 'PUBLIC HOLIDAYS IN MAURITIUS', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Nouvel An', 'à Maurice'], 'zahl': '1er+2 janv.',
           'zahl_text': 'une fête pour tous', 'stand': 'JOURS FÉRIÉS À MAURICE', 'foto': ''},
}


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: Nachthimmel mit Feuerwerk in den Gruppenfarben über der Insel."""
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
    for k, (x, y) in enumerate(STERNE[:40]):
        c.set_source_rgba(1, 1, 1, 0.3 + 0.3 * math.sin(k * 1.7))
        c.arc(mx - 520 + x, y * 0.45, 1.5 + (k % 3) * 0.6, 0, 2 * math.pi)
        c.fill()
    for x, y, r, f, n in ((mx - 150, 220, 150, 2, 18), (mx + 140, 170, 175, 0, 20), (mx + 10, 360, 120, 1, 14),
                          (mx - 250, 420, 95, 4, 12), (mx + 260, 400, 110, 5, 14)):
        feuerwerk(c, x, y, r, 0.62, FUNKEN[f], strahlen=n, dreh=x * 0.01)
    c.set_source_rgba(0.12, 0.18, 0.3, 1)  # Hügel/Küste unten
    c.move_to(mx - 500, 720)
    c.curve_to(mx - 250, 590, mx + 250, 600, mx + 500, 720)
    c.close_path()
    c.fill()
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


_SERIE = {'de': 'Feiertage auf Mauritius', 'en': 'Public holidays in Mauritius', 'fr': 'Les jours fériés à Maurice'}
YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Neujahr auf Mauritius: ein Fest für alle #Shorts | Gazet Morisyen erklärt',
        'text': ('Neujahr auf Mauritius: zwei Feiertage, gefeiert von allen Gemeinschaften der Insel. Strand und '
                 'Zelte in Albion, Feuerwerk von Grand-Baie bis zur Citadelle und was an den Feiertagen gilt.\n\n'
                 f'Reihe „{_SERIE["de"]}“. Alle Feiertage, Termine und Quellen im Dossier (Stand: 25.12.2026):\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (ElevenLabs, Stimme „Helmut“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Neujahr', 'Silvester', 'Feiertage', 'Feuerwerk', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'New Year in Mauritius: a festival for everyone #Shorts | Gazet Morisyen explains',
        'text': ("New Year in Mauritius: two public holidays, celebrated by all of the island's communities. Tents "
                 'on the beach at Albion, fireworks from Grand Baie to the Citadel, and what applies on the '
                 f'holidays.\n\nSeries "{_SERIE["en"]}". All public holidays, dates and sources in our explainer '
                 f'(as of 25 December 2026):\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'New Year', "New Year's Eve", 'public holidays', 'fireworks', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Le Nouvel An à Maurice : une fête pour tous #Shorts | Gazet Morisyen explique',
        'text': ("Le Nouvel An à Maurice : deux jours fériés, fêtés par toutes les communautés de l'île. Tentes sur "
                 "la plage d'Albion, feux d'artifice de Grand-Baie à la Citadelle, et ce qui s'applique ces jours-là."
                 f'\n\nSérie « {_SERIE["fr"]} ». Tous les jours fériés, dates et sources dans notre dossier '
                 f'(situation au 25 décembre 2026) :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'Nouvel An', 'Saint-Sylvestre', 'jours fériés', "feux d'artifice", 'Shorts',
                 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
