"""
Short „Abschaffung der Sklaverei: der 1. Februar auf Mauritius“ (Dossier Feiertage, Teil 5 der Feiertags-Shorts).
Hochformat, rund 90 s. Grundlage ist der Eintrag „abschaffung-sklaverei“ im Dossier Feiertage (Stand 30.12.2026).
Gestaltung bewusst ruhig: Karten, Zahlen, Berg, Kränze; keine Ketten oder Gewaltbilder.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import GRAU, HELL, L, Szene, T, WEISS, leinwand, phase, runde_box, text, zu_pil
from lernvideos.feiertag_fruehlingsfest import GOLD, GOLD_PIL, szene_geschlossen
from lernvideos.feiertag_neujahr import blatt_text, figur, kalenderblatt
from lernvideos.feiertag_thaipoosam import glatt, zentriert

STAMM = 'lernvideo-feiertag-sklaverei'
STAND_DATUM = dt.date(2026, 12, 30)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/feiertage#feiertag-abschaffung-sklaverei'
HOCHFORMAT = True
MITTE = 520


def platzhalter(t: float, s: Szene) -> Image.Image:
    fl, _ = leinwand()
    bild = zu_pil(fl)
    text(bild, (MITTE, 900), f'Szene {s.nr}', es.titel_schrift(96), anker='ma')
    return bild

# Gruppenfarbe „national“ wie auf der Dossier-Seite
AKZENT_PIL = (255, 107, 114)
AKZENT = tuple(k / 255 for k in AKZENT_PIL)
GRUEN = (0.0, 0.65, 0.32)
FLAGGE = [(0.92, 0.16, 0.22), (0.1, 0.24, 0.63), (1.0, 0.84, 0.0), (0.0, 0.65, 0.32)]  # Rot, Blau, Gelb, Grün


def passend(inhalt: str, groesse: int, breite: int):
    """Titelschrift, verkleinert bis der Text in die Breite passt (EN/FR sind länger)."""
    f = es.titel_schrift(groesse)
    while f.getlength(inhalt) > breite and groesse > 24:
        groesse -= 2
        f = es.titel_schrift(groesse)
    return f


def szene_titel(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x, y, b, h = MITTE - 170, 330, 340, 380
    a = phase(t, T(s, 0.8), 0.6)  # „1. Februar“
    kalenderblatt(c, x, y, b, h, a)
    c.set_source_rgba(*AKZENT, phase(t, T(s, 4.52), 0.6))
    runde_box(c, MITTE - 60, 1320, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    if a > 0:
        blatt_text(bild, x, y, b, h, '1', L('Februar'), a)
    zentriert(bild, 830, L('Abschaffung der Sklaverei'), es.titel_schrift(92), es.WEISS, phase(t, T(s, 3.84), 0.6),
              breite=900)  # „Sklaverei“
    text(bild, (MITTE, 1090), '1835', es.titel_schrift(170), AKZENT_PIL, 'ma', phase(t, T(s, 4.52), 0.6))
    return bild


AUSSCHNITT = (30.0, -28.0, 62.0, -8.0)
KARTE_H = 640
KARTE_X = MITTE - 0.5 * (AUSSCHNITT[2] - AUSSCHNITT[0]) * math.cos(math.radians(18)) * KARTE_H / 20
KARTE_Y = 420
MAURITIUS = (57.55, -20.25)
MADAGASKAR = (49.4, -18.15)
OSTAFRIKA = (40.7, -15.0)


def route(c: cairo.Context, p0, p1, wolbung: float, p: float, a: float) -> None:
    """Gestrichelte Route von p0 nach p1, bis Anteil p gezeichnet, mit Pfeilkopf."""
    if p <= 0 or a <= 0:
        return
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - wolbung
    pts = []
    for i in range(61):
        u = i / 60 * p
        pts.append(((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * mx + u * u * p1[0],
                    (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * my + u * u * p1[1]))
    c.set_source_rgba(*AKZENT, a)
    c.set_line_width(5)
    c.set_dash([14, 10])
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.stroke()
    c.set_dash([])
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    w = math.atan2(yb - ya, xb - xa)
    c.move_to(xb + 16 * math.cos(w), yb + 16 * math.sin(w))
    c.line_to(xb + 16 * math.cos(w + 2.5), yb + 16 * math.sin(w + 2.5))
    c.line_to(xb + 16 * math.cos(w - 2.5), yb + 16 * math.sin(w - 2.5))
    c.close_path()
    c.fill()


def zuckerrohr(c: cairo.Context, x: float, y: float, h: float, a: float) -> None:
    """Drei Zuckerrohrhalme, Grundlinie bei y."""
    if a <= 0:
        return
    for k, dx in enumerate((-22, 0, 22)):
        hh = h * (0.85 + 0.15 * k % 2)
        c.set_source_rgba(0.55, 0.78, 0.35, a)
        c.set_line_width(7)
        c.move_to(x + dx, y)
        c.line_to(x + dx, y - hh)
        c.stroke()
        c.set_source_rgba(0.35, 0.6, 0.25, a)
        for j in range(1, 4):
            c.rectangle(x + dx - 5, y - hh * j / 4, 10, 3)
            c.fill()
        c.set_line_width(4)
        c.set_source_rgba(0.45, 0.72, 0.3, a)
        c.move_to(x + dx, y - hh)
        c.curve_to(x + dx + 20, y - hh - 10, x + dx + 35, y - hh + 10, x + dx + 40, y - hh + 25)
        c.stroke()


def szene_herkunft(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    punkt = lv.regionalkarte(c, AUSSCHNITT, KARTE_X, KARTE_Y, KARTE_H, phase(t, 0.0, 0.6))
    m, mg, oa = punkt(*MAURITIUS), punkt(*MADAGASKAR), punkt(*OSTAFRIKA)
    route(c, mg, m, 70, glatt(phase(t, T(s, 3.84), 1.0)), 1.0)  # „Madagaskar“
    route(c, oa, m, 160, glatt(phase(t, T(s, 4.78), 1.2)), 1.0)  # „Ostafrika“
    c.set_source_rgba(*AKZENT, phase(t, 0.3, 0.5))
    c.arc(*m, 12, 0, 2 * math.pi)
    c.fill()
    zuckerrohr(c, MITTE, 1260, 120, phase(t, T(s, 6.32), 0.6))  # „Plantagen“
    bild = zu_pil(fl)
    zentriert(bild, 280, L('Vor allem unter französischer Herrschaft'), es.titel_schrift(56), es.WEISS,
              phase(t, T(s, 1.42), 0.5), breite=880)  # „französischer“
    text(bild, (m[0], m[1] + 26), L('Mauritius').upper(), es.mono(26, True), es.HELLBLAU, 'ma', phase(t, 0.3, 0.5))
    text(bild, (mg[0] - 10, mg[1] + 60), L('Madagaskar').upper(), es.mono(26, True), es.WEISS, 'ma',
         phase(t, T(s, 3.84), 0.5))
    text(bild, (oa[0] - 20, oa[1] - 60), L('Ostafrika').upper(), es.mono(26, True), es.WEISS, 'ma',
         phase(t, T(s, 4.78), 0.5))
    text(bild, (MITTE, 1290), L('Arbeit auf den Plantagen'), es.text_schrift(44), es.WEISS, 'ma',
         phase(t, T(s, 6.32), 0.5))
    return bild


def szene_zahl(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    z = glatt(phase(t, T(s, 2.0), 1.6))  # „66.000“
    n = round(66 * z)
    for i in range(66):
        r, sp = divmod(i, 11)
        x, y = MITTE - 400 + sp * 80, 860 + r * 70
        c.set_source_rgba(*(AKZENT if i < n else (1, 1, 1)), 0.9 if i < n else 0.12 * phase(t, 0.3, 0.6))
        c.arc(x, y, 22, 0, 2 * math.pi)
        c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 330), L('Bei der Abschaffung 1835'), es.titel_schrift(60), anker='ma',
         deckkraft=phase(t, T(s, 0.86), 0.5))  # „Abschaffung“
    text(bild, (MITTE, 520), L('rund') + ' ' + lv.zahl_de(round(66000 * z / 1000) * 1000, 0), es.titel_schrift(130),
         AKZENT_PIL, 'ma', phase(t, T(s, 2.0), 0.4))
    text(bild, (MITTE, 1320), L('Versklavte').upper(), es.mono(34, True), es.HELLBLAU, 'ma', phase(t, T(s, 3.62), 0.5))
    text(bild, (MITTE, 1380), L('ein Punkt = 1.000 Menschen'), es.text_schrift(34), es.WEISS, 'ma',
         phase(t, T(s, 3.62), 0.5))
    return bild


def muenzen(c: cairo.Context, x: float, y: float, n: int, h: float, a: float) -> None:
    for k in range(n):
        p = phase(h, k * 0.08, 0.2)
        if p <= 0:
            continue
        for fuellen in (True, False):
            c.save()
            c.translate(x, y - k * 30)
            c.scale(1, 0.32)
            c.arc(0, 0, 80, 0, 2 * math.pi)
            c.restore()
            if fuellen:
                c.set_source_rgba(*GOLD, p * a)
                c.fill()
            else:
                c.set_source_rgba(0.55, 0.4, 0.1, p * a)
                c.set_line_width(2)
                c.stroke()


def szene_entschaedigung(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    lx, rx = MITTE - 220, MITTE + 220
    muenzen(c, lx, 1050, 12, t - T(s, 3.08), phase(t, T(s, 3.08), 0.3))  # „2,1“
    c.set_source_rgba(1, 1, 1, 0.25 * phase(t, T(s, 7.34), 0.5))  # leerer Platz
    c.set_line_width(4)
    c.set_dash([10, 8])
    c.save()
    c.translate(rx, 1050)
    c.scale(1, 0.32)
    c.arc(0, 0, 80, 0, 2 * math.pi)
    c.restore()
    c.stroke()
    c.set_dash([])
    bild = zu_pil(fl)
    zentriert(bild, 300, L('Entschädigung von Großbritannien'), es.titel_schrift(58), es.WEISS,
              phase(t, T(s, 1.94), 0.5), breite=880)  # „Großbritannien“
    text(bild, (lx, 520), L('Besitzer').upper(), es.mono(32, True), es.HELLBLAU, 'ma', phase(t, T(s, 0.82), 0.5))
    text(bild, (lx, 1120), L('2,1 Mio. Pfund'), passend(L('2,1 Mio. Pfund'), 60, 400), GOLD_PIL, 'ma', phase(t, T(s, 4.26), 0.5))
    text(bild, (rx, 520), L('Versklavte').upper(), es.mono(32, True), es.HELLBLAU, 'ma', phase(t, T(s, 7.34), 0.5))
    text(bild, (rx, 1120), '0', es.titel_schrift(110), AKZENT_PIL, 'ma', phase(t, T(s, 8.48), 0.4))  # „nichts“
    return bild


def szene_lehrzeit(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, x1, y = MITTE - 380, MITTE + 380, 820
    a = phase(t, 0.2, 0.5)
    c.set_source_rgba(1, 1, 1, 0.3 * a)
    c.set_line_width(6)
    c.move_to(x0 - 40, y)
    c.line_to(x1 + 40, y)
    c.stroke()
    fuell = glatt(phase(t, T(s, 3.28), 1.4))  # „1839“
    c.set_source_rgba(*AKZENT, 0.85)
    runde_box(c, x0, y - 22, (x1 - x0) * fuell, 44, 22)
    c.fill()
    for x, start in ((x0, 0.5), (x1, T(s, 3.28))):
        c.set_source_rgba(*WEISS, phase(t, start, 0.4))
        c.arc(x, y, 18, 0, 2 * math.pi)
        c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 320), L('Frei, aber nicht sofort'), es.titel_schrift(70), anker='ma',
         deckkraft=phase(t, T(s, 0.5), 0.5))
    text(bild, (x0, y + 50), '1835', es.titel_schrift(60), es.WEISS, 'ma', a)
    text(bild, (x1, y + 50), '1839', es.titel_schrift(60), es.WEISS, 'ma', phase(t, T(s, 3.28), 0.4))
    text(bild, (MITTE, y - 120), L('„Lehrzeit“'), es.titel_schrift(64), AKZENT_PIL, 'ma',
         phase(t, T(s, 6.74), 0.5))  # „Lehrlinge“
    text(bild, (MITTE, y + 170), L('Arbeit ohne Lohn für die früheren Herren'), es.text_schrift(42), es.WEISS, 'ma',
         phase(t, T(s, 7.48), 0.5))  # „unbezahlt“
    return bild


def berg(c: cairo.Context, a: float) -> list[tuple[float, float]]:
    """Le Morne Brabant als ruhige Silhouette über dem Meer; gibt Wegpunkte hinauf zurück."""
    if a > 0:
        c.set_source_rgba(0.2, 0.45, 0.7, 0.35 * a)  # Meer
        c.rectangle(MITTE - 540, 1100, 1080, 140)
        c.fill()
        c.set_source_rgba(0.28, 0.38, 0.33, a)
        c.move_to(MITTE - 520, 1100)
        c.curve_to(MITTE - 420, 1080, MITTE - 330, 1020, MITTE - 250, 900)
        c.line_to(MITTE - 170, 640)
        c.curve_to(MITTE - 120, 600, MITTE + 60, 590, MITTE + 150, 620)
        c.line_to(MITTE + 240, 700)
        c.curve_to(MITTE + 260, 820, MITTE + 300, 960, MITTE + 420, 1060)
        c.line_to(MITTE + 520, 1100)
        c.close_path()
        c.fill()
        c.set_source_rgba(0.38, 0.52, 0.42, a)  # Wald am Fuß
        c.move_to(MITTE - 520, 1100)
        c.curve_to(MITTE - 300, 1030, MITTE + 200, 1040, MITTE + 520, 1100)
        c.close_path()
        c.fill()
    return [(MITTE - 380, 1070), (MITTE - 280, 960), (MITTE - 220, 840), (MITTE - 170, 720), (MITTE - 100, 625)]


def szene_le_morne(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    weg = berg(c, phase(t, 0.1, 0.6))
    p = glatt(phase(t, T(s, 1.72), 1.6))  # „flohen“
    for k in range(3):
        u = max(0.0, min(1.0, p * 1.3 - k * 0.15))
        if u <= 0:
            continue
        i = min(len(weg) - 2, int(u * (len(weg) - 1)))
        f = u * (len(weg) - 1) - i
        x = weg[i][0] + (weg[i + 1][0] - weg[i][0]) * f + k * 24
        y = weg[i][1] + (weg[i + 1][1] - weg[i][1]) * f
        figur(c, x, y - 30, 26, (0.9, 0.9, 0.9), phase(t, T(s, 1.14), 0.4))  # „Sklaven“
    unesco = phase(t, T(s, 5.22), 0.6)  # „UNESCO“
    if unesco > 0:
        c.set_source_rgba(*GOLD, unesco)
        c.set_line_width(5)
        runde_box(c, MITTE - 390, 1270, 780, 120, 20)
        c.stroke()
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Zuflucht auf dem Berg'), es.titel_schrift(66), anker='ma',
         deckkraft=phase(t, T(s, 1.72), 0.5))
    text(bild, (MITTE, 470), 'Le Morne Brabant', es.titel_schrift(60), AKZENT_PIL, 'ma', phase(t, T(s, 2.78), 0.5))
    text(bild, (MITTE, 1300), L('UNESCO-Welterbe seit 2008'), passend(L('UNESCO-Welterbe seit 2008'), 50, 720), GOLD_PIL,
         'ma', unesco)
    return bild


def szene_nachfahren(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    hervor = phase(t, T(s, 2.46), 0.6)  # „Viertel“
    for i in range(20):
        r, sp = divmod(i, 5)
        x, y = MITTE - 320 + sp * 160, 560 + r * 190
        an = phase(t, T(s, 0.92) + i * 0.015, 0.3)  # „Kreolen“
        figur(c, x, y, 52, AKZENT if sp == 0 and hervor > 0.5 else (0.75, 0.8, 0.9), an)
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Kreolen'), es.titel_schrift(80), anker='ma', deckkraft=phase(t, T(s, 0.92), 0.5))
    text(bild, (MITTE, 1320), L('rund ein Viertel der Bevölkerung'), es.text_schrift(46), AKZENT_PIL, 'ma',
         phase(t, T(s, 2.98), 0.5))  # „Bevölkerung“
    text(bild, (MITTE, 1390), L('Nachfahren der Versklavten').upper(), es.mono(30, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 4.64), 0.5))  # „Nachfahren“
    return bild


def szene_kommission(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, T(s, 0.5), 0.5)  # „2011“
    x, y, b, h = MITTE - 330, 470, 660, 600
    if a > 0:
        c.set_source_rgba(0.95, 0.95, 0.92, a)
        runde_box(c, x, y, b, h, 16)
        c.fill()
        c.set_source_rgba(0.7, 0.72, 0.75, a)
        for k in range(6):
            c.rectangle(x + 50, y + 170 + k * 40, b - 100 - (k % 3) * 40, 12)
            c.fill()
    haken = phase(t, T(s, 4.78), 0.6)  # „offizielle“
    if haken > 0:
        c.set_source_rgba(*GRUEN, haken)
        c.set_line_width(14)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x + 70, y + 520)
        c.line_to(x + 70 + 30 * min(1, haken * 2), y + 520 + 30 * min(1, haken * 2))
        if haken > 0.5:
            c.line_to(x + 100 + 50 * (haken - 0.5) * 2, y + 550 - 55 * (haken - 0.5) * 2)
        c.stroke()
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Wahrheitskommission'), es.titel_schrift(70), anker='ma',
         deckkraft=phase(t, T(s, 2.3), 0.5))  # „Wahrheitskommission“
    text(bild, (MITTE, y + 50), L('Bericht 2011'), es.titel_schrift(56), (20, 30, 60), 'ma', a)
    text(bild, (MITTE, y + 400), L('290 Empfehlungen'), es.text_schrift(38), (60, 70, 90), 'ma',
         phase(t, T(s, 3.34), 0.5))  # „unter anderem“
    text(bild, (x + 160, y + 530), L('offizielle Entschuldigung'), es.titel_schrift(36), (20, 30, 60), 'lm',
         phase(t, T(s, 5.54), 0.5))  # „Entschuldigung“
    return bild


def kranz(c: cairo.Context, x: float, y: float, r: float, a: float) -> None:
    if a <= 0:
        return
    for k in range(28):
        w = k / 28 * 2 * math.pi
        c.save()
        c.translate(x + math.cos(w) * r, y + math.sin(w) * r)
        c.rotate(w + 0.6)
        c.scale(1, 0.45)
        c.arc(0, 0, r * 0.22, 0, 2 * math.pi)
        c.restore()
        c.set_source_rgba(0.2 + 0.1 * (k % 2), 0.55, 0.3, a)
        c.fill()
    for k in range(9):
        w = k / 9 * 2 * math.pi + 0.2
        c.set_source_rgba(1, 1, 1, a)
        c.arc(x + math.cos(w) * r, y + math.sin(w) * r, r * 0.09, 0, 2 * math.pi)
        c.fill()
    for i, farbe in enumerate(FLAGGE):  # Schleife in den Landesfarben
        c.set_source_rgba(*farbe, a)
        c.move_to(x - 40 + i * 20, y + r * 0.9)
        c.line_to(x - 30 + i * 20, y + r * 0.9)
        c.line_to(x - 60 + i * 30, y + r * 1.7)
        c.line_to(x - 75 + i * 30, y + r * 1.7)
        c.close_path()
        c.fill()


KARTE_X0, KARTE_Y0, KARTE_H2 = MITTE - 140, 920, 340
LE_MORNE = (57.32, -20.45)


def szene_gedenken(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    kranz(c, MITTE, 560, 150, phase(t, T(s, 1.56), 0.6))  # „Kränze“
    ka = phase(t, T(s, 3.66), 0.6)  # „In Le Morne …“
    if ka > 0:
        punkt = lv.insel_pfad(c, KARTE_X0, KARTE_Y0, KARTE_H2)
        c.set_source_rgba(1, 1, 1, 0.12 * ka)
        c.fill_preserve()
        c.set_source_rgba(*HELL, 0.7 * ka)
        c.set_line_width(3)
        c.stroke()
        x, y = punkt(*LE_MORNE)
        c.set_source_rgba(*AKZENT, ka)
        c.arc(x, y, 14, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgba(*AKZENT, 0.35 * ka * (1 - (t * 0.8) % 1))
        c.arc(x, y, 18 + 26 * ((t * 0.8) % 1), 0, 2 * math.pi)
        c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Gedenken'), es.titel_schrift(80), anker='ma', deckkraft=phase(t, T(s, 0.8), 0.5))
    text(bild, (MITTE, 850), L('Kranzniederlegungen').upper(), es.mono(30, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 2.1), 0.5))  # „niedergelegt“
    if ka > 0:
        x, y = lv.insel_pfad(cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 1, 1)), KARTE_X0, KARTE_Y0,
                             KARTE_H2)(*LE_MORNE)
        text(bild, (x - 30, y), 'Le Morne', es.titel_schrift(40), AKZENT_PIL, 'rm', ka)
    text(bild, (MITTE, 1300), L('Feier am Strand von Le Morne'), es.text_schrift(44), es.WEISS, 'ma',
         phase(t, T(s, 5.1), 0.5))  # „Feier“
    return bild


def szene_termin(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    blatt_weg = 1 - phase(t, T(s, 6.9), 0.3)  # „Alle Feiertage …“
    schluss = phase(t, T(s, 6.9) + 0.3, 0.6)
    x, y, b, h = MITTE - 230, 520, 460, 520
    a = phase(t, T(s, 1.02), 0.5) * blatt_weg  # „2027“
    kalenderblatt(c, x, y, b, h, a, kreis=phase(t, T(s, 5.1), 0.8))  # „1.“
    if schluss > 0:
        c.set_source_rgba(*AKZENT, schluss)
        runde_box(c, MITTE - 60, 1180, 120, 10, 5)
        c.fill()
    bild = zu_pil(fl)
    if a > 0:
        blatt_text(bild, x, y, b, h, '1', L('Februar'), a)
    text(bild, (MITTE, 330), L('Gedenktag 2027'), es.titel_schrift(70), anker='ma',
         deckkraft=phase(t, T(s, 1.02), 0.5) * blatt_weg)
    text(bild, (MITTE, 1110), L('Montag'), es.titel_schrift(76), AKZENT_PIL, 'ma',
         phase(t, T(s, 4.08), 0.5) * blatt_weg)  # „Montag“
    if schluss > 0:
        logo = es.logo_weiss(220, round(schluss, 2))
        bild.paste(logo, (MITTE - 110, 560), logo)
        text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=schluss)
        text(bild, (MITTE, 980), L('Dossier Feiertage auf Mauritius'), es.text_schrift(44), es.HELLBLAU, 'ma',
             schluss)
        text(bild, (MITTE, 1060), L('Stand: 30.12.2026').upper(), es.mono(28, True), AKZENT_PIL, 'ma', schluss)
    return bild


SZENEN = [
    Szene(1, 'Am 1. Februar erinnert Mauritius an das Ende der Sklaverei 1835.', '', szene_titel),
    Szene(2, 'Vor allem unter französischer Herrschaft wurden Menschen aus Madagaskar und Ostafrika auf die '
             'Plantagen der Insel verschleppt.', 'Dossier Feiertage', szene_herkunft),
    Szene(3, 'Bei der Abschaffung gab es rund 66.000 Versklavte.', 'Le Mauricien', szene_zahl),
    Szene(4, 'Ihre Besitzer bekamen von Großbritannien rund 2,1 Millionen Pfund Entschädigung. Die Versklavten '
             'bekamen nichts.', 'Le Mauricien', szene_entschaedigung),
    Szene(5, 'Frei waren sie nicht sofort. Bis 1839 mussten sie als sogenannte Lehrlinge unbezahlt weiterarbeiten.',
          'Le Mauricien', szene_lehrzeit),
    Szene(6, 'Entlaufene Sklaven flohen auf den Berg Le Morne. Der Berg ist heute UNESCO-Welterbe.', 'Defimedia',
          szene_le_morne),
    Szene(7, 'Viele Kreolen, rund ein Viertel der Bevölkerung, sind ihre Nachfahren.', 'Dossier Feiertage',
          szene_nachfahren),
    Szene(8, '2011 empfahl eine Wahrheitskommission unter anderem eine offizielle Entschuldigung.', 'Defimedia',
          szene_kommission),
    Szene(9, 'Zum Gedenken werden Kränze niedergelegt. In Le Morne folgt eine Feier am Strand.', "L'Express",
          szene_gedenken, pause_nach=1.2),
    Szene(10, 'Am Feiertag haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, bekommt '
              'mindestens den doppelten Lohn.', "Workers' Rights Act 2019", szene_geschlossen, pause_nach=1.2),
    Szene(11, 'Im Jahr 2027 fällt der Gedenktag auf Montag, den 1. Februar. Alle Feiertage finden Sie im Dossier auf '
              'gazet.morisyen.de.', 'Büro des Premierministers', szene_termin, pause_nach=1.4),
]

ELEVENLABS_SPRECHEN = {'de': {'2027': 'Zweitausendsiebenundzwanzig', '1835': 'achtzehnhundertfünfunddreißig',
                              '1839': 'achtzehnhundertneununddreißig', '2011': 'zweitausendelf',
                              '66.000': 'sechsundsechzigtausend', '2,1': 'zwei Komma eins', 'Le Morne': 'Lö Morn'}}

TEXTE = {
    'en': {
        1: 'On 1 February, Mauritius remembers the end of slavery in 1835.',
        2: 'Mainly under French rule, people from Madagascar and East Africa were taken to the plantations of the '
           'island.',
        3: 'At abolition, there were around 66,000 enslaved people.',
        4: 'The owners received compensation of around 2.1 million pounds from Britain. The enslaved received '
           'nothing.',
        5: 'They were not free at once. Until 1839, they had to keep working unpaid as so-called apprentices.',
        6: 'Escaped slaves fled to Le Morne, a mountain in the south-west. It is now a UNESCO World Heritage Site.',
        7: 'Many Creoles, around a quarter of the population, are their descendants.',
        8: 'In 2011, a truth commission recommended, among other things, an official apology.',
        9: 'Wreaths are laid in remembrance. At Le Morne, a ceremony follows on the beach.',
        10: 'On the public holiday, government offices, schools and bank branches are closed. Anyone who has to work '
            'gets at least double pay.',
        11: 'In 2027, the day of remembrance falls on Monday, 1 February. You can find all public holidays in the '
            'explainer at gazet.morisyen.de.',
    },
    'fr': {
        1: "Le 1er février, Maurice commémore la fin de l'esclavage en 1835.",
        2: "Surtout sous la domination française, des hommes et des femmes de Madagascar et d'Afrique de l'Est ont "
           "été amenés de force dans les plantations de l'île.",
        3: "À l'abolition, on comptait environ 66 000 esclaves.",
        4: "Leurs propriétaires ont reçu de la Grande-Bretagne environ 2,1 millions de livres d'indemnisation. Les "
           'esclaves, eux, n\'ont rien reçu.',
        5: "Ils ne furent pas libres tout de suite. Jusqu'en 1839, ils durent continuer à travailler sans salaire "
           'comme « apprentis ».',
        6: "Des esclaves en fuite se réfugiaient sur la montagne du Morne. Elle est aujourd'hui inscrite au "
           "patrimoine mondial de l'UNESCO.",
        7: 'Beaucoup de Créoles, environ un quart de la population, sont leurs descendants.',
        8: 'En 2011, une commission vérité a recommandé, entre autres, des excuses officielles.',
        9: 'En mémoire, on dépose des gerbes. Au Morne, une cérémonie suit sur la plage.',
        10: 'Ce jour férié, les administrations, les écoles et les agences bancaires sont fermées. Qui doit travailler '
            'est payé au moins le double.',
        11: 'En 2027, la commémoration tombe le lundi 1er février. Tous les jours fériés sont dans le dossier sur '
            'gazet.morisyen.de.',
    },
}

ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('Februar', 'February', 'février'), ('Sklaverei', 'slavery', 'esclavage')],
    2: [('französischer', 'French', 'française'), ('Madagaskar', 'Madagascar', 'Madagascar'),
        ('Ostafrika', 'East', 'Afrique'), ('Plantagen', 'plantations', 'plantations')],
    3: [('Abschaffung', 'abolition', 'abolition'), ('Versklavte.', 'enslaved', 'esclaves')],
    4: [('Besitzer', 'owners', 'propriétaires'), ('Millionen', 'million', 'millions'),
        ('Entschädigung.', '', 'indemnisation'), ('nichts.', 'nothing', 'rien')],
    5: [('1839', '1839', '1839'), ('Lehrlinge', 'apprentices', 'apprentis'), ('unbezahlt', '', '')],
    6: [('Sklaven', 'slaves', 'esclaves'), ('flohen', 'fled', ''), ('UNESCO', 'UNESCO', 'UNESCO')],
    7: [('Kreolen,', 'Creoles', 'Créoles'), ('Viertel', 'quarter', 'quart'), ('Bevölkerung,', 'population', 'population'),
        ('Nachfahren.', 'descendants', 'descendants')],
    8: [('Wahrheitskommission', 'commission', 'commission'), ('offizielle', 'official', 'excuses')],
    9: [('Gedenken', '', 'mémoire'), ('niedergelegt.', 'laid', 'dépose'), ('Feier', 'ceremony', 'cérémonie')],
    10: [('Behörden', 'offices', 'administrations'), ('Schulen', 'schools', 'écoles'), ('Bankfilialen', 'bank', 'agences'),
         ('geschlossen', 'closed', 'fermées'), ('bekommt', 'gets', 'payer'), ('doppelten', 'double', 'double')],
    11: [('2027', '2027', '2027'), ('Montag,', 'Monday', 'lundi'), ('Alle', 'all', '')],
}

UI: dict[str, dict[str, str]] = {
    'en': {
        'Februar': 'February', 'Abschaffung der Sklaverei': 'Abolition of Slavery',
        'Vor allem unter französischer Herrschaft': 'Mainly under French rule', 'Mauritius': 'Mauritius',
        'Madagaskar': 'Madagascar', 'Ostafrika': 'East Africa', 'Arbeit auf den Plantagen': 'Work on the plantations',
        'Bei der Abschaffung 1835': 'At abolition in 1835', 'rund': 'around', 'Versklavte': 'Enslaved',
        'ein Punkt = 1.000 Menschen': 'one dot = 1,000 people',
        'Entschädigung von Großbritannien': 'Compensation from Britain', 'Besitzer': 'Owners',
        '2,1 Mio. Pfund': '2.1 million pounds', 'Frei, aber nicht sofort': 'Free, but not at once',
        '„Lehrzeit“': '“Apprenticeship”', 'Arbeit ohne Lohn für die früheren Herren': 'Unpaid work for the former masters',
        'Zuflucht auf dem Berg': 'Refuge on the mountain', 'UNESCO-Welterbe seit 2008': 'UNESCO World Heritage since 2008',
        'Kreolen': 'Creoles', 'rund ein Viertel der Bevölkerung': 'around a quarter of the population',
        'Nachfahren der Versklavten': 'Descendants of the enslaved', 'Wahrheitskommission': 'Truth commission',
        'Bericht 2011': 'Report 2011', '290 Empfehlungen': '290 recommendations',
        'offizielle Entschuldigung': 'official apology', 'Gedenken': 'Remembrance',
        'Kranzniederlegungen': 'Wreath-laying', 'Feier am Strand von Le Morne': 'Ceremony on the beach at Le Morne',
        'Am Feiertag geschlossen': 'Closed on the holiday', 'Behörden': 'Government offices', 'Schulen': 'Schools',
        'Bankfilialen': 'Bank branches', 'Arbeit am Feiertag': 'Working on the holiday',
        'mindestens doppelter Lohn': 'at least double pay', 'Gedenktag 2027': 'Day of remembrance 2027',
        'Montag': 'Monday', 'Dossier Feiertage auf Mauritius': 'Explainer: public holidays in Mauritius',
        'Stand: 30.12.2026': 'As of 30 Dec 2026', 'Dossier Feiertage': 'Explainer: public holidays',
        'Büro des Premierministers': "Prime Minister's Office",
    },
    'fr': {
        'Februar': 'février', 'Abschaffung der Sklaverei': "Abolition de l'esclavage",
        'Vor allem unter französischer Herrschaft': 'Surtout sous la domination française', 'Mauritius': 'Maurice',
        'Madagaskar': 'Madagascar', 'Ostafrika': "Afrique de l'Est", 'Arbeit auf den Plantagen': 'Travail dans les plantations',
        'Bei der Abschaffung 1835': "À l'abolition, en 1835", 'rund': 'environ', 'Versklavte': 'Esclaves',
        'ein Punkt = 1.000 Menschen': 'un point = 1 000 personnes',
        'Entschädigung von Großbritannien': 'Indemnisation par la Grande-Bretagne', 'Besitzer': 'Propriétaires',
        '2,1 Mio. Pfund': '2,1 millions de livres', 'Frei, aber nicht sofort': 'Libres, mais pas tout de suite',
        '„Lehrzeit“': '« Apprentissage »', 'Arbeit ohne Lohn für die früheren Herren': 'Travail sans salaire pour les anciens maîtres',
        'Zuflucht auf dem Berg': 'Refuge sur la montagne', 'UNESCO-Welterbe seit 2008': "Patrimoine mondial de l'UNESCO depuis 2008",
        'Kreolen': 'Créoles', 'rund ein Viertel der Bevölkerung': 'environ un quart de la population',
        'Nachfahren der Versklavten': 'Descendants des esclaves', 'Wahrheitskommission': 'Commission Justice et Vérité',
        'Bericht 2011': 'Rapport 2011', '290 Empfehlungen': '290 recommandations',
        'offizielle Entschuldigung': 'excuses officielles', 'Gedenken': 'Commémoration',
        'Kranzniederlegungen': 'Dépôts de gerbes', 'Feier am Strand von Le Morne': 'Cérémonie sur la plage du Morne',
        'Am Feiertag geschlossen': 'Fermé le jour férié', 'Behörden': 'Administrations', 'Schulen': 'Écoles',
        'Bankfilialen': 'Agences bancaires', 'Arbeit am Feiertag': 'Travail un jour férié',
        'mindestens doppelter Lohn': 'au moins le double du salaire', 'Gedenktag 2027': 'Commémoration 2027',
        'Montag': 'Lundi', 'Dossier Feiertage auf Mauritius': 'Dossier : les jours fériés à Maurice',
        'Stand: 30.12.2026': 'Situation au 30/12/2026', 'Dossier Feiertage': 'Dossier jours fériés',
        'Büro des Premierministers': 'Bureau du Premier ministre',
    },
}

QUELLEN = [
    ('Le Mauricien – S. Tamby, abolition et compensation (29.1.2021)', 'https://www.lemauricien.com/?p=401056'),
    ('Le Mauricien – Rakont mwa 1er février 1835 (1.2.2021)',
     'https://www.lemauricien.com/actualites/magazine/rakont-mwa-1er-fevrier-1835-labolition-de-lesclavage/401302/'),
    ('Le Mauricien – Ces foutus esclaves (26.10.2020)', 'https://www.lemauricien.com/week-end/ces-foutus-esclaves/383518/'),
    ('Defimedia – Le Morne, UNESCO World Heritage Site (7.2.2016)', 'https://defimedia.info/le-morne-unesco-world-heritage-site'),
    ('Defimedia – Rapport de la Commission Justice et Vérité (1.2.2016)',
     'https://defimedia.info/rapport-de-la-commission-justice-et-verite-la-difficile-mise-en-oeuvre-des-recommandations'),
    ("L'Express – Commémoration au Morne (2.2.2026)", 'https://fr.allafrica.com/stories/202602020749.html'),
    ("Workers' Rights Act 2019 (consolidated, 9 August 2025)",
     "https://labour.govmu.org/Documents/Legislations/THE%20WORKERS%20RIGHTS%20Act%202019/"
     "A%20Consolidated%20Version%20of%20the%20Workers'%20Rights%20Act%202019%20as%20at%209%20August%202025.pdf"),
    ("Prime Minister's Office – Public Holidays 2027", 'https://pmo.govmu.org/Communique/Public_Holidays_2027.pdf'),
]

VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Abschaffung', 'der Sklaverei'], 'zahl': '1.2.2027',
           'zahl_text': 'Gedenken an das Ende 1835', 'stand': 'FEIERTAGE AUF MAURITIUS', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Abolition', 'of Slavery'], 'zahl': '1 Feb 2027',
           'zahl_text': 'remembering the end in 1835', 'stand': 'PUBLIC HOLIDAYS IN MAURITIUS', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Abolition', "de l'esclavage"], 'zahl': '01/02/2027',
           'zahl_text': 'la fin de 1835 en mémoire', 'stand': 'JOURS FÉRIÉS À MAURICE', 'foto': ''},
}


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: Kranz vor der Silhouette des Le Morne."""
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
    c.save()
    c.translate(mx, my + 60)
    c.scale(0.62, 0.62)
    c.translate(-MITTE, -1000)
    berg(c, 1.0)
    c.restore()
    kranz(c, mx, my + 150, 105, 1.0)
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


_SERIE = {'de': 'Feiertage auf Mauritius', 'en': 'Public holidays in Mauritius', 'fr': 'Les jours fériés à Maurice'}
YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Abschaffung der Sklaverei: der 1. Februar auf Mauritius #Shorts | Gazet Morisyen erklärt',
        'text': ('Am 1. Februar erinnert Mauritius an das Ende der Sklaverei 1835: woher die Versklavten kamen, '
                 'wie viele es waren, wer entschädigt wurde, die Lehrzeit bis 1839, Le Morne, die '
                 'Wahrheitskommission und wie heute gedacht wird.\n\n'
                 f'Reihe „{_SERIE["de"]}“. Alle Feiertage, Termine und Quellen im Dossier (Stand: 30.12.2026):\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen', 'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (ElevenLabs, Stimme „Helmut“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Abschaffung der Sklaverei', 'Sklaverei', 'Le Morne', 'Kreolen', 'Geschichte',
                 'Feiertage', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Abolition of Slavery: 1 February in Mauritius #Shorts | Gazet Morisyen explains',
        'text': ('On 1 February, Mauritius remembers the end of slavery in 1835: where the enslaved came from, how '
                 'many there were, who was compensated, the apprenticeship until 1839, Le Morne, the truth '
                 'commission and how the day is marked today.\n\n'
                 f'Series "{_SERIE["en"]}". All public holidays, dates and sources in our explainer '
                 f'(as of 30 December 2026):\n{DOSSIER_URL}'),
        'quellen': 'Sources', 'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'Abolition of Slavery', 'slavery', 'Le Morne', 'Creoles', 'history',
                 'public holidays', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': "Abolition de l'esclavage : le 1er février à Maurice #Shorts | Gazet Morisyen explique",
        'text': ("Le 1er février, Maurice commémore la fin de l'esclavage en 1835 : d'où venaient les esclaves, "
                 "combien ils étaient, qui fut indemnisé, l'apprentissage jusqu'en 1839, Le Morne, la Commission "
                 "Justice et Vérité et la commémoration aujourd'hui."
                 f'\n\nSérie « {_SERIE["fr"]} ». Tous les jours fériés, dates et sources dans notre dossier '
                 f'(situation au 30 décembre 2026) :\n{DOSSIER_URL}'),
        'quellen': 'Sources', 'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', "Abolition de l'esclavage", 'esclavage', 'Le Morne', 'Créoles', 'histoire',
                 'jours fériés', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
