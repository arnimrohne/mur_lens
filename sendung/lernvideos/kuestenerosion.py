"""
Lernvideo „Verschwindet Mauritius' Traumküste?“ (Dossier Küstenerosion): Szenen, Texte je Sprache und
YouTube-Metadaten. Gebaut mit dem Baukasten lernvideo.py.

Stand der Arbeit: Sprechertexte (Deutsch). Die Grafik-Animationen folgen nach der Freigabe des Tons;
bis dahin zeigt jede Szene eine Platzhalter-Grafik.
"""

from __future__ import annotations

import datetime as dt

from PIL import Image

import math

import cairo

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import (B, H, HELL, L, ROT, Szene, WASSER, WEISS, leinwand, phase, runde_box, text, ueberschrift, zahl_de,
                       zu_pil)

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


def strand_profil(xs: float, wasser_y: float = WASSER_Y) -> list[tuple[float, float]]:
    """Oberkante des Sandes im Querschnitt (Meer links, Land rechts); xs = Strandlinie."""
    return [(-20, 805), (xs - 560, 800), (xs - 260, 770), (xs, wasser_y + 4), (xs + 250, wasser_y - 70),
            (xs + 430, wasser_y - 125), (xs + 540, 490), (xs + 700, 478), (B + 40, 478)]


def strand(c: cairo.Context, t: float, xs: float, wasser_y: float = WASSER_Y, a: float = 1.0,
           bewuchs: float = 0.0) -> None:
    """Meer, Wellenlinie und Sand im Querschnitt."""
    c.save()
    c.set_source_rgba(*WASSER, 0.30 * a)
    c.rectangle(0, wasser_y, B, 985 - wasser_y)
    c.fill()
    c.set_line_width(4)
    c.set_source_rgba(*WASSER, 0.95 * a)
    for i in range(0, int(xs) + 40, 16):
        y = wasser_y + 5 * math.sin(i / 55 + t * 1.8)
        (c.move_to if i == 0 else c.line_to)(i, y)
    c.stroke()
    p = strand_profil(xs, wasser_y)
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

def szene_tamarin(t: float, s: Szene) -> Image.Image:
    """Szene 1: Strand von Tamarin verliert 30 m Breite."""
    rueck = phase(t, 1.0, 3.2) * 30 * M_PX  # 30 m
    xs = SHORE_X0 + rueck
    fl, c = leinwand()
    strand(c, t, xs, a=phase(t, 0, 0.6))
    p = phase(t, 4.3, 0.7)
    if p > 0:  # alte Strandlinie und Maßpfeil
        gestrichelt(c, SHORE_X0, WASSER_Y - 10, SHORE_X0, WASSER_Y - 190, p * 0.9)
        gestrichelt(c, xs, WASSER_Y - 10, xs, WASSER_Y - 190, p * 0.9)
        doppelpfeil(c, SHORE_X0 + 3, xs - 3, WASSER_Y - 160, p)
    bild = zu_pil(fl)
    schild(bild, (B / 2, 190), L('TAMARIN · BIS ENDE APRIL 2026'), 34, es.HELLBLAU, phase(t, 0.2, 0.6))
    a = phase(t, 4.4, 0.7)
    text(bild, ((SHORE_X0 + xs) / 2, WASSER_Y - 290), L('30 m Breite'), es.titel_schrift(70), (255, 120, 128), 'ma', a)
    text(bild, ((SHORE_X0 + xs) / 2, WASSER_Y - 205), L('auf 150 m Länge'), es.mono(28, True), es.HELLBLAU, 'ma',
         phase(t, 5.4, 0.7))
    a2 = phase(t, s.satz_start(1), 0.7)
    text(bild, (B / 2, 860), L('Kein Einzelfall'), es.titel_schrift(96), DUNKEL, 'ma', a2)
    return bild


def szene_frage(t: float, s: Szene) -> Image.Image:
    """Szene 2: Inselumriss, Küste färbt sich rot, 32 und 37 km."""
    fl, c = leinwand()
    x0, y0, h = 170, 300, 470
    auf = phase(t, 0.3, 0.8)
    punkt = lv.insel_pfad(c, x0, y0, h)
    c.set_source_rgba(1, 1, 1, 0.13 * auf)
    c.fill_preserve()
    laenge = pfad_laenge(c)
    c.set_source_rgba(*HELL, 0.5 * auf)
    c.set_line_width(3)
    c.stroke_preserve()
    rot = phase(t, s.satz_start(1), 3.5)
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
        p = phase(t, s.satz_start(1) + 1.0 + i * 1.6, 0.9)
        y = 420 + i * 190
        c.set_source_rgba(*ROT, 0.95 if p > 0 else 0)
        runde_box(c, bx, y, bmax * km / 37 * p + 0.01, 74, 10)
        c.fill()
    bild = zu_pil(fl)
    ueberschrift(bild, L("Verschwindet Mauritius' Traumküste?"), t - 0.3, 140)
    for i, (name, quelle) in enumerate((('über 32 km', "L'Express"), ('über 37 km', 'Defimedia · NDC 3.0'))):
        p = phase(t, s.satz_start(1) + 1.4 + i * 1.6, 0.6)
        y = 420 + i * 190
        text(bild, (bx, y - 52), L(name), es.titel_schrift(46), es.WEISS, 'la', p)
        text(bild, (bx, y + 90), L(quelle), es.mono(24, True), es.HELLBLAU, 'la', p)
    text(bild, (x0 + 330, y0 + h + 50), L('von Erosion betroffene Küste'), es.mono(26, True), es.HELLBLAU, 'ma',
         phase(t, s.satz_start(1) + 0.5, 0.6))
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
    strand(c, t, xs, a=phase(t, 0, 0.6))
    a = phase(t, 1.2, 0.8)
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
         phase(t, 0.2, 0.7))
    text(bild, (xs + 330, 320), L('Sandvorrat'), es.titel_schrift(50), es.WEISS, 'ma', a)
    text(bild, (B / 2, 880), L('immer in Bewegung'), es.titel_schrift(64), DUNKEL, 'ma', phase(t, 5.5, 0.7))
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


def szene_kraefte(t: float, s: Szene) -> Image.Image:
    """Szene 4: Dünung, Gezeiten, Zyklone, Strömungen, dann Waage im Gleichgewicht."""
    fl, c = leinwand()
    namen = ('Dünung', 'Gezeiten', 'Zyklone', 'Strömungen')
    arten = ('duenung', 'gezeiten', 'zyklon', 'stroemung')
    t0 = s.satz_start(0)
    for i, art in enumerate(arten):
        p = phase(t, t0 + 0.2 + i * 1.5, 0.6)
        symbol_kraft(c, art, 330 + i * 420, 400, p, t)
    # Waage
    p2 = phase(t, s.satz_start(1), 0.8)
    if p2 > 0:
        kipp = math.sin(t * 2.2) * 0.22 * max(0.0, 1 - phase(t, s.satz_start(1) + 1.5, 2.5))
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
             phase(t, t0 + 0.2 + i * 1.5, 0.6))
    if p2 > 0:
        text(bild, (B / 2 - 330, 930), L('Sand weg'), es.mono(30, True), es.HELLBLAU, 'ma', p2)
        text(bild, (B / 2 + 330, 930), L('Sand zurück'), es.mono(30, True), es.HELLBLAU, 'ma', p2)
        text(bild, (B / 2, 190), L('Im Gleichgewicht bleibt der Strand'), es.titel_schrift(62), es.WEISS, 'ma', p2)
    return bild


def szene_meer(t: float, s: Szene) -> Image.Image:
    """Szene 5: Der Meeresspiegel steigt, 4 bis 6 mm im Jahr; Port-Louis 4,7 mm."""
    steig = phase(t, 1.0, 5.5) * 62  # stark übertrieben dargestellt
    fl, c = leinwand()
    strand(c, t, SHORE_X0 - 100 + steig * 5, WASSER_Y - steig)
    p = phase(t, 1.2, 0.8)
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
    text(bild, (B / 2, 190), L('Das Meer steigt'), es.titel_schrift(72), es.WEISS, 'ma', phase(t, 0.2, 0.7))
    text(bild, (560, 300), L('4 bis 6 mm pro Jahr'), es.titel_schrift(62), (255, 120, 128), 'ma', phase(t, 1.6, 0.7))
    text(bild, (560, 385), L('seit etwa 30 Jahren'), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, 2.2, 0.7))
    a2 = phase(t, s.satz_start(1), 0.7)
    text(bild, (1400, 290), L('Port-Louis 1987–2020'), es.mono(30, True), es.HELLBLAU, 'ma', a2)
    text(bild, (1400, 335), f'{zahl_de(4.7, 1)} mm/{L("Jahr")}', es.titel_schrift(80), es.WEISS, 'ma', a2)
    text(bild, (B / 2, 905), L('Darstellung stark übertrieben'), es.mono(26, True), DUNKEL,
         'ma', phase(t, 2.0, 0.7))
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
          'Defimedia', szene_platzhalter, pause_nach=1.4),
    # --- Riffe und natürlicher Schutz
    Szene(7, 'Korallenriffe sind die natürlichen Wellenbrecher der Insel. Sie bremsen die Wellen, bevor sie den '
             'Strand erreichen.', 'Defimedia', szene_platzhalter),
    Szene(8, 'Werden Riffe durch Korallenbleiche geschädigt, kommt mehr Energie an die Küste. In Flic-en-Flac '
             'gelten die Riffe als degradiert.', "L'Express", szene_platzhalter),
    Szene(9, 'Dünen und Küstenpflanzen halten den Sand fest.', 'Defimedia', szene_platzhalter),
    Szene(10, 'Auch Mangroven gehören zum natürlichen Küstenschutz. Der Bericht von L\'Express nennt die '
              'Zerstörung von Mangroven und Dünen ausdrücklich als eine Ursache der Erosion.', "L'Express",
          szene_platzhalter),
    Szene(11, 'Auch Seegraswiesen im flachen Wasser helfen: Sie tragen dazu bei, sandige Strände zu schützen, '
              'indem sie die Küstenerosion begrenzen.', "L'Express (5.7.2026)", szene_platzhalter),
    Szene(12, 'In Roches-Noires läuft seit Juli 2025 ein Versuch mit Seegras, getestet werden drei Techniken. Die '
              'Leitung hat die Organisation Reef Conservation, die EU zahlt, Hotelgruppen sind Partner. Nach etwa '
              'zehn Monaten heißt es, die ersten Ergebnisse seien ermutigend.', "L'Express (5.7.2026)",
          szene_platzhalter, pause_nach=1.4),
    # --- Menschliche Eingriffe
    Szene(13, 'Der Mensch greift ein: Gebäude direkt am Ufer oder auf Dünen, entfernte Pflanzen, Fahrzeuge auf dem '
              'Sand.', "L'Express, Defimedia", szene_platzhalter),
    Szene(14, 'Mauern und Steinschüttungen stören den Sandtransport entlang der Küste. Der Schutz an einer Stelle '
              'kann das Problem zum nächsten Abschnitt verlagern.', 'Defimedia', szene_platzhalter),
    Szene(15, 'In Tamarin wurde im Dezember 2025 ohne Genehmigung ein Kanal an der Flussmündung gegraben, sagt der '
              'Umweltminister. Die Strömung verlagerte sich, der Strand brach ein.', "L'Express",
          szene_platzhalter, pause_nach=1.4),
    # --- Die Studie MauRisCot
    Szene(16, 'Wie groß ist das Risiko? Das zeigt die Studie MauRisCot. Das französische Geologische Institut BRGM '
              'hat sie mit Mauritius erstellt, die Entwicklungsagentur AFD zahlte eine Million Euro.',
          'AFD, Defimedia', szene_platzhalter),
    Szene(17, 'Sie rechnet die Risiken für heute, für 2050 und für 2100 durch. Der Bericht erschien im November '
              '2025.', 'AFD', szene_platzhalter),
    Szene(18, 'Schon 2050 könnten über 4.000 bebaute Einheiten betroffen sein, 2100 rund 19.000. Etwa die Hälfte '
              'sind Wohnungen, der Rest meist Hotels. Eine Einheit ist nicht dasselbe wie ein Gebäude.',
          'Defimedia (MauRisCot)', szene_platzhalter),
    Szene(19, 'Bis 2100 könnte sich die Küste in Flic-en-Flac um 75 bis 120 Meter zurückziehen.',
          'Defimedia (MauRisCot)', szene_platzhalter, pause_nach=1.4),
    # --- Beteiligte und Interessen
    Szene(20, 'Wer ist beteiligt? Das Ministerium, Hotels und Eigentümer, Bürgerinitiativen, Anwohner und die '
              'Wissenschaft. Jede Seite hat eigene Interessen.', 'Dossier', szene_platzhalter),
    Szene(21, 'Umweltminister Rajesh Bhagwan sagt: Das Laisser-faire ist keine Option mehr. Er schlägt eine '
              'zentrale Koordinierungsstelle und einen nationalen Verhaltenskodex für Strände vor.', "L'Express",
          szene_platzhalter),
    Szene(22, 'Hotels und Eigentümer wollen Strand und Gebäude erhalten und setzen oft auf Schutzbauten. '
              'MauRisCot empfiehlt, solche Bauten bei Neubauten zu prüfen und Anlagen, wo möglich, '
              'zurückzuverlegen.', 'Defimedia (MauRisCot)', szene_platzhalter),
    Szene(23, 'Initiativen wie AKNL fordern einen strategischen Rückzug. Nur etwa 15 Prozent der Küste sind '
              'offiziell öffentliche Strände. In Bel Ombre verlangt ein Kollektiv 67.000 Quadratmeter Staatsland '
              'als öffentlichen Strand.', "Defimedia, L'Express", szene_platzhalter),
    Szene(24, 'Auch Anwohner wollen schnell handeln. In Tamarin stoppte die Polizei im April Schutzarbeiten eines '
              'Aktivisten, weil sie nicht genehmigt waren.', "L'Express", szene_platzhalter, pause_nach=1.4),
    # --- Rettung und offene Fragen
    Szene(25, 'Was lässt sich tun? Steinschüttungen, Sandsäcke, Gabionen, Mauern, Sandaufspülung und bepflanzte '
              'Dünen.', 'Defimedia', szene_platzhalter),
    Szene(26, 'Die Bilanz ist gemischt: In Flic-en-Flac gewann der Strand von 2009 bis 2018 durch Aufspülung rund '
              '6.571 Quadratmeter. In Mont-Choisy ging er trotz Eingriffen weiter zurück.', 'Defimedia',
          szene_platzhalter),
    Szene(27, 'Das Schutzprogramm der Regierung umfasst 33 Standorte auf 31 Kilometern und soll etwa fünf Milliarden '
              'Rupien kosten. Im Haushalt 2026/27 stehen vier Milliarden Rupien für 11,5 Kilometer an 17 Standorten '
              'bereit.', "L'Express, Defimedia", szene_platzhalter),
    Szene(28, 'MauRisCot empfiehlt, die Pufferzone von heute 30 auf bis zu 100 Meter ab der Hochwasserlinie '
              'auszuweiten. Heute reiche sie nicht aus.', 'Defimedia (MauRisCot)', szene_platzhalter),
    Szene(29, 'Offen bleibt vieles: Sind es 32 oder 37 Kilometer? Wie weit zieht sich die Küste zurück? Und ist das '
              'Schutzprogramm finanziert?', 'Dossier', szene_platzhalter, pause_nach=1.4),
    Szene(30, 'Die Frage ist also nicht nur, ob Strände verschwinden, sondern wer was dagegen unternimmt: schützen '
              'oder zurückweichen. Mehr Hintergründe, alle Quellen und die neuesten Meldungen finden Sie auf '
              'gazet.morisyen.de. Und unsere täglichen Nachrichten aus Mauritius gibt es hier auf unserem Kanal. '
              'Bis bald!', '', szene_platzhalter),
]

TEXTE: dict[str, dict[int, str]] = {'en': {}, 'fr': {}}  # folgen nach der Freigabe der deutschen Tonspur
UI: dict[str, dict[str, str]] = {'en': {}, 'fr': {}}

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

VORSCHAU_FOTO = None  # folgt mit den Vorschaubildern
VORSCHAU: dict = {}
FOTO_SEITE = 'https://commons.wikimedia.org/wiki/File:Flic-en-Flac_beach,_March_2020_(4).jpg'
YOUTUBE: dict = {}  # folgt mit dem Upload
