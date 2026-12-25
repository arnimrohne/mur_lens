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
    kalenderblatt(c, x, y, b, h, a * phase(t, T(s, 3.4), 0.4))  # 1. Januar liegt darunter
    c.save()  # 31. Dezember klappt nach unten weg
    c.translate(x + b, y)
    c.rotate(0.5 * ab)
    c.translate(0, 700 * ab * ab)
    kalenderblatt(c, -b, 0, b, h, a * (1 - ab))
    c.restore()
    bild = zu_pil(fl)
    if phase(t, T(s, 3.4), 0.4) > 0:
        blatt_text(bild, x, y, b, h, '1', L('Januar'), a * phase(t, T(s, 3.4), 0.4))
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


SZENEN = [
    Szene(1, 'Neujahr auf Mauritius, ein Fest für alle.', '', szene_titel),
    Szene(2, 'Neujahr folgt dem gregorianischen Kalender. Am 1. Januar beginnt das neue Jahr.',
          'Dossier Feiertage', szene_kalender),
    Szene(3, 'Mauritius gönnt sich dafür zwei Feiertage, den 1. und den 2. Januar.', 'Dossier Feiertage',
          szene_zwei_tage),
    Szene(4, 'Es ist eines der wenigen Feste, die alle Gemeinschaften der Insel gemeinsam feiern.',
          'Dossier Feiertage', szene_alle),
    Szene(5, 'Der Jahreswechsel fällt in den Südsommer.', 'Dossier Feiertage', szene_suedsommer, pause_nach=1.2),
    Szene(6, 'Viele Familien verbringen die Silvesternacht zusammen.', 'Dossier Feiertage', platzhalter),
    Szene(7, 'Viele feiern am Strand, etwa in Albion. Manche bauen ihr Zelt schon am 30. Dezember auf.',
          "L'Express", platzhalter, pause_nach=1.2),
    Szene(8, 'Um Mitternacht gibt es überall auf der Insel Feuerwerk. Viele Hotels veranstalten eigene.',
          "L'Express", platzhalter),
    Szene(9, 'In Grand-Baie wird das Feuerwerk oft von Booten abgeschossen.', "L'Express", platzhalter),
    Szene(10, 'Von der Citadelle über Port-Louis sieht man mehrere Feuerwerke gleichzeitig.', "L'Express",
          platzhalter, pause_nach=1.2),
    Szene(11, 'Die Polizei ist in dieser Nacht verstärkt unterwegs. Die Feuerwehr hatte zum Jahreswechsel 2026 '
              'mehr als 250 Kräfte im Einsatz.', "L'Express", platzhalter, pause_nach=1.2),
    Szene(12, 'An beiden Feiertagen haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, '
              'bekommt mindestens den doppelten Lohn.', "Workers' Rights Act 2019", platzhalter, pause_nach=1.2),
    Szene(13, 'Neujahr ist jedes Jahr am 1. und 2. Januar. Alle Feiertage finden Sie im Dossier auf '
              'gazet.morisyen.de.', 'Büro des Premierministers', platzhalter, pause_nach=1.4),
]

# Sprecherstimme Deutsch: ElevenLabs „Helmut – Clear and Confident“ (Stimmenbibliothek, Nachrichtenstil),
# gewählt am 26.12.2026 statt Piper/Thorsten. EN/FR vorerst Piper wie bei Weihnachten.
ELEVENLABS = {'de': 'Cqbq4nsuUe1we6J45miU'}
ELEVENLABS_EINSTELLUNGEN = {'speed': 1.06}  # Helmut spricht ruhig; so bleibt das Short unter 90 s
