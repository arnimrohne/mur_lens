"""
Short „Chinesisches Frühlingsfest: das Neujahr der Sino-Mauritier“ (Dossier Feiertage, Teil 4 der Feiertags-Shorts).
Hochformat, rund 90 s. Grundlage ist der Eintrag „fruehlingsfest“ im Dossier Feiertage (Stand 30.12.2026).
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image, ImageFont

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import GRAU, HELL, L, ROT, Szene, T, WEISS, leinwand, phase, runde_box, text, zu_pil
from lernvideos.feiertag_neujahr import blatt_text, figur, gebaeude, kalenderblatt, schloss
from lernvideos.feiertag_thaipoosam import glatt, mond, schiff, zentriert

STAMM = 'lernvideo-feiertag-fruehlingsfest'
STAND_DATUM = dt.date(2026, 12, 30)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/feiertage#feiertag-fruehlingsfest'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe


def platzhalter(t: float, s: Szene) -> Image.Image:
    """Vorläufiges Bild, bis die Szene gezeichnet ist (der Ton wird vorher freigegeben)."""
    fl, _ = leinwand()
    bild = zu_pil(fl)
    text(bild, (MITTE, 900), f'Szene {s.nr}', es.titel_schrift(96), anker='ma')
    return bild

# Gruppenfarbe „chinesisch“ wie auf der Dossier-Seite, dazu Rot und Gold des Festes
AKZENT_PIL = (53, 201, 165)
AKZENT = tuple(k / 255 for k in AKZENT_PIL)
FROT = (0.86, 0.13, 0.15)
FROT_PIL = (220, 40, 45)
GOLD = (1.0, 0.8, 0.25)
GOLD_PIL = (255, 204, 64)
CJK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'  # Paket fonts-wqy-zenhei (auch im Workflow)


def zeichen(groesse: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(CJK, groesse)


def laterne(c: cairo.Context, x: float, y: float, gr: float, schwung: float, a: float, schnur: float = 400) -> None:
    """Rote Laterne an einer Schnur von oben, Mittelpunkt (x, y), pendelt um schwung (Radiant)."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y - gr * 2.2)
    c.rotate(schwung)
    c.set_source_rgba(*GOLD, a)
    c.set_line_width(3)
    c.move_to(0, -schnur)
    c.line_to(0, gr * 1.2)
    c.stroke()
    c.translate(0, gr * 2.2)
    c.set_source_rgba(*GOLD, a)
    c.rectangle(-gr * 0.45, -gr * 0.95, gr * 0.9, gr * 0.18)
    c.rectangle(-gr * 0.45, gr * 0.77, gr * 0.9, gr * 0.18)
    c.fill()
    c.save()
    c.scale(1.0, 0.8)
    c.arc(0, 0, gr, 0, 2 * math.pi)
    c.restore()
    c.set_source_rgba(*FROT, a)
    c.fill()
    c.set_source_rgba(0.6, 0.05, 0.08, a)
    c.set_line_width(2.5)
    for k in (-0.55, 0, 0.55):
        c.save()
        c.scale(abs(k) + 0.25 if k else 0.02, 0.8)
        c.arc(0, 0, gr, 0, 2 * math.pi)
        c.restore()
        c.stroke()
    c.set_source_rgba(*GOLD, a)
    for dx in (-8, 0, 8):
        c.move_to(dx, gr * 0.95)
        c.line_to(dx * 1.4, gr * 1.6)
        c.stroke()
    c.restore()


def raute(c: cairo.Context, x: float, y: float, gr: float, a: float) -> None:
    if a <= 0:
        return
    c.set_source_rgba(*FROT, a)
    c.move_to(x, y - gr)
    c.line_to(x + gr, y)
    c.line_to(x, y + gr)
    c.line_to(x - gr, y)
    c.close_path()
    c.fill()
    c.set_source_rgba(*GOLD, a)
    c.set_line_width(5)
    c.move_to(x, y - gr * 0.88)
    c.line_to(x + gr * 0.88, y)
    c.line_to(x, y + gr * 0.88)
    c.line_to(x - gr * 0.88, y)
    c.close_path()
    c.stroke()


def szene_titel(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    for k, x in enumerate((MITTE - 300, MITTE + 300)):
        a = phase(t, 0.1 + k * 0.2, 0.6)
        laterne(c, x, 470, 80, 0.12 * math.sin(t * 2.2 + k) * (1 - 0.5 * glatt(t / 5)), a)
    r = phase(t, 0.4, 0.8)
    raute(c, MITTE, 560, 150 * (0.6 + 0.4 * glatt(r)), r)
    c.set_source_rgba(*AKZENT, phase(t, T(s, 2.64), 0.6))
    runde_box(c, MITTE - 60, 1330, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 560), '春', zeichen(150), GOLD_PIL, 'mm', r)
    a = phase(t, 0, 0.4)
    text(bild, (MITTE, 880 + 30 * (1 - a)), L('Chinesisches'), es.titel_schrift(70), es.HELLBLAU, 'ma', a)
    text(bild, (MITTE, 980 + 30 * (1 - a)), L('Frühlingsfest'), es.titel_schrift(118), anker='ma', deckkraft=a)
    zentriert(bild, 1170, L('Das Neujahr der Sino-Mauritier').upper(), es.mono(34, True), AKZENT_PIL,
              phase(t, T(s, 2.64), 0.6), breite=900)  # „Neujahr“
    return bild


MONATE_X = (MITTE - 380, MITTE + 380)


def szene_mond(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    neu = phase(t, T(s, 1.84), 0.8)  # „Mondkalender“
    for k in range(4):
        mond(c, MITTE - 330 + k * 220, 470, 60, max(0.0, 0.85 - k * 0.28), phase(t, 0.1 + k * 0.15, 0.4))
    c.set_source_rgba(1, 1, 1, 0.12 * neu)
    runde_box(c, MITTE - 400, 900, 800, 90, 20)
    c.fill()
    x0, x1 = MITTE - 400, MITTE + 400  # 1. Januar … 28. Februar, Spanne 21.1.–20.2.
    a, b = x0 + 800 * 20 / 59, x0 + 800 * 50 / 59
    c.set_source_rgba(*FROT, neu)
    runde_box(c, a, 900, (b - a) * glatt(phase(t, T(s, 1.84) + 0.3, 0.8)), 90, 20)
    c.fill()
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Mondkalender'), es.titel_schrift(80), anker='ma', deckkraft=phase(t, T(s, 1.84), 0.5))
    text(bild, (MITTE, 560), L('Neumond').upper(), es.mono(32, True), es.HELLBLAU, 'ma', neu)
    text(bild, (x0 + 20, 945), L('Jan.'), es.text_schrift(36), es.WEISS, 'lm', neu)
    text(bild, (x1 - 20, 945), L('Feb.'), es.text_schrift(36), es.WEISS, 'rm', neu)
    zentriert(bild, 1030, L('Neumond zwischen 21. Januar und 20. Februar'), es.text_schrift(40), es.WEISS,
              phase(t, T(s, 1.84) + 0.6, 0.5), breite=820)
    return bild


def haus(c: cairo.Context, x: float, y: float, b: float, a: float) -> None:
    """Haus im Umriss, Grundlinie bei y."""
    if a <= 0:
        return
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(7)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x - b / 2, y)
    c.line_to(x - b / 2, y - b * 0.6)
    c.line_to(x, y - b * 1.0)
    c.line_to(x + b / 2, y - b * 0.6)
    c.line_to(x + b / 2, y)
    c.close_path()
    c.stroke()
    c.rectangle(x - b * 0.1, y - b * 0.3, b * 0.2, b * 0.3)
    c.stroke()


def hemd(c: cairo.Context, x: float, y: float, gr: float, a: float) -> None:
    if a <= 0:
        return
    c.set_source_rgba(*FROT, a)
    c.move_to(x - gr * 0.35, y - gr)
    c.line_to(x - gr, y - gr * 0.6)
    c.line_to(x - gr * 0.75, y - gr * 0.2)
    c.line_to(x - gr * 0.5, y - gr * 0.35)
    c.line_to(x - gr * 0.5, y + gr)
    c.line_to(x + gr * 0.5, y + gr)
    c.line_to(x + gr * 0.5, y - gr * 0.35)
    c.line_to(x + gr * 0.75, y - gr * 0.2)
    c.line_to(x + gr, y - gr * 0.6)
    c.line_to(x + gr * 0.35, y - gr)
    c.close_path()
    c.fill()
    c.set_source_rgba(*GOLD, a)
    for k in range(4):
        c.arc(x, y - gr * 0.6 + k * gr * 0.4, 5, 0, 2 * math.pi)
        c.fill()


def umschlag(c: cairo.Context, x: float, y: float, gr: float, a: float, muenze: float = 0.0) -> None:
    """Roter Umschlag (Fung Pao), hochkant, Mittelpunkt (x, y)."""
    if a <= 0:
        return
    c.set_source_rgba(*FROT, a)
    runde_box(c, x - gr * 0.6, y - gr, gr * 1.2, gr * 2, gr * 0.1)
    c.fill()
    c.set_source_rgba(0.65, 0.07, 0.1, a)
    c.move_to(x - gr * 0.6, y - gr * 0.55)
    c.line_to(x, y - gr * 0.15)
    c.line_to(x + gr * 0.6, y - gr * 0.55)
    c.set_line_width(3)
    c.stroke()
    c.set_source_rgba(*GOLD, a)
    c.arc(x, y + gr * 0.35, gr * 0.3, 0, 2 * math.pi)
    c.fill()
    if muenze > 0:
        c.set_source_rgba(*GOLD, a * muenze)
        for k in range(3):
            c.arc(x + gr * 0.9, y + gr * 0.8 - k * gr * 0.22 * muenze, gr * 0.28, 0, 2 * math.pi)
            c.fill()
            c.set_source_rgba(0.6, 0.45, 0.1, a * muenze)
            c.set_line_width(2)
            c.arc(x + gr * 0.9, y + gr * 0.8 - k * gr * 0.22 * muenze, gr * 0.28, 0, 2 * math.pi)
            c.stroke()
            c.set_source_rgba(*GOLD, a * muenze)


def szene_putzen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    haus(c, MITTE - 60, 800, 360, phase(t, 0.2, 0.5))
    fege = phase(t, T(s, 1.72), 1.2)  # „geputzt“
    if fege > 0:  # Besen schwingt
        w = -0.5 + 0.9 * math.sin(fege * math.pi * 3)
        c.save()
        c.translate(MITTE + 200, 790)
        c.rotate(w * 0.4)
        c.set_source_rgba(*lv.hex_rgb(es.HELLBLAU), 1 - phase(t, T(s, 4.48), 0.5))
        c.set_line_width(8)
        c.move_to(0, 0)
        c.line_to(0, -230)
        c.stroke()
        c.move_to(-40, 0)
        c.line_to(40, 0)
        c.line_to(25, 50)
        c.line_to(-25, 50)
        c.close_path()
        c.fill()
        c.restore()
    raus = phase(t, T(s, 2.5), 1.2)  # „alte Sachen“ fliegen hinaus
    if 0 < raus < 1:
        bx, by = MITTE - 60 + 420 * raus, 720 - 260 * math.sin(raus * math.pi) + 200 * raus
        c.save()
        c.translate(bx, by)
        c.rotate(raus * 2)
        c.set_source_rgba(0.55, 0.42, 0.3, 1 - raus * 0.6)
        c.rectangle(-45, -35, 90, 70)
        c.fill()
        c.restore()
    for k, (art, wort) in enumerate((('laterne', 4.48), ('hemd', 5.38), ('umschlag', 6.86))):
        x, a = MITTE - 300 + k * 300, phase(t, T(s, wort), 0.5)  # „Dekoration“, „Kleidung“, „Farbe“
        if art == 'laterne':
            laterne(c, x, 1080, 70, 0.08 * math.sin(t * 2), a, schnur=30)
        elif art == 'hemd':
            hemd(c, x, 1080, 80, a)
        else:
            umschlag(c, x, 1080, 70, a)
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Vor dem Fest'), es.titel_schrift(80), anker='ma', deckkraft=phase(t, 0, 0.5))
    if 0 < raus < 1:
        text(bild, (MITTE - 60 + 420 * raus, 720 - 260 * math.sin(raus * math.pi) + 200 * raus), L('alt').upper(),
             es.mono(24, True), es.WEISS, 'mm', 1 - raus * 0.6)
    text(bild, (MITTE - 60, 830), L('Hausputz').upper(), es.mono(30, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 1.72), 0.5))
    text(bild, (MITTE, 1250), L('Rot, die Farbe des Glücks'), es.titel_schrift(52), FROT_PIL, 'ma',
         phase(t, T(s, 6.86), 0.5))
    return bild


def knallkette(c: cairo.Context, x: float, y: float, n: int, t: float, start: float) -> None:
    """Kette roter Knallkörper; ab start knallen sie von unten nach oben, mit Funken."""
    an = phase(t, start - 0.6, 0.5) * (1 - phase(t, start + (n - 1) * 0.18 + 0.25, 0.3))
    if an <= 0:
        return
    c.set_source_rgba(*GOLD, an)
    c.set_line_width(3)
    c.move_to(x, y - 30)
    c.line_to(x, y + n * 42)
    c.stroke()
    for k in range(n):
        yy = y + (n - 1 - k) * 42
        knall = phase(t, start + k * 0.18, 0.25)
        weg = 1 - knall
        an_k = phase(t, start - 0.6, 0.5)
        for dx in (-1, 1):
            c.save()
            c.translate(x + dx * 18, yy)
            c.rotate(dx * 0.5)
            c.set_source_rgba(*FROT, an_k * weg)
            runde_box(c, -9, -20, 18, 40, 5)
            c.fill()
            c.restore()
        if 0 < knall < 1:
            for j in range(10):
                w = j / 10 * 2 * math.pi + k
                r = 20 + 60 * knall
                c.set_source_rgba(*(GOLD if j % 2 else (1, 1, 1)), 1 - knall)
                c.arc(x + math.cos(w) * r, yy + math.sin(w) * r, 4, 0, 2 * math.pi)
                c.fill()


def szene_vorabend(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    weg = 1 - 0.65 * phase(t, T(s, 4.02), 0.6)  # Tisch tritt zurück, „Danach“
    tisch = phase(t, T(s, 0.78), 0.6)  # „Vorabend“
    tx, ty = MITTE, 760
    for k in range(6):
        w = math.pi * (1.1 + k * 0.16) if k < 3 else math.pi * (0.1 + (k - 3) * 0.4)
        figur(c, tx + math.cos(w) * 270, ty + math.sin(w) * 150 + 20, 42, AKZENT,
              phase(t, T(s, 2.04) + k * 0.08, 0.4) * weg)  # „Familie“
    c.save()
    c.translate(tx, ty)
    c.scale(1, 0.45)
    c.arc(0, 0, 220, 0, 2 * math.pi)
    c.restore()
    c.set_source_rgba(0.55, 0.3, 0.2, tisch * weg)
    c.fill()
    for k in range(5):
        w = k / 5 * 2 * math.pi
        c.set_source_rgba(1, 1, 1, tisch * weg)
        c.save()
        c.translate(tx + math.cos(w) * 120, ty + math.sin(w) * 50)
        c.scale(1, 0.5)
        c.arc(0, 0, 32, 0, 2 * math.pi)
        c.restore()
        c.fill()
    for x in (MITTE - 300, MITTE + 300):
        knallkette(c, x, 520, 9, t, T(s, 4.86))  # „Knallkörper“
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Am Vorabend'), es.titel_schrift(80), anker='ma', deckkraft=phase(t, T(s, 0.78), 0.5))
    text(bild, (MITTE, 960), L('Die ganze Familie isst zusammen'), es.text_schrift(44), es.WEISS, 'ma',
         phase(t, T(s, 2.04), 0.5) * weg)
    zentriert(bild, 1110, L('Knallkörper vertreiben böse Geister'), es.titel_schrift(52), GOLD_PIL,
              phase(t, T(s, 4.86), 0.5), breite=600)
    return bild


def pagode(c: cairo.Context, x: float, y: float, b: float, a: float) -> None:
    """Pagode mit drei geschwungenen Dächern, Grundlinie bei y."""
    if a <= 0:
        return
    h = b * 0.32
    for k in range(3):
        w = b * (1 - k * 0.22)
        yb = y - k * h
        c.set_source_rgba(*FROT, a)
        c.rectangle(x - w * 0.36, yb - h * 0.75, w * 0.72, h * 0.75)
        c.fill()
        c.set_source_rgba(0.95, 0.75, 0.3, a)
        for dx in (-0.25, 0.25):
            c.rectangle(x + w * dx - 6, yb - h * 0.75, 12, h * 0.75)
            c.fill()
        c.set_source_rgba(0.1, 0.45, 0.4, a)  # geschwungenes Dach
        yd = yb - h * 0.75
        c.move_to(x - w * 0.62, yd - h * 0.05)
        c.curve_to(x - w * 0.45, yd + h * 0.05, x - w * 0.3, yd - h * 0.25, x, yd - h * 0.45)
        c.curve_to(x + w * 0.3, yd - h * 0.25, x + w * 0.45, yd + h * 0.05, x + w * 0.62, yd - h * 0.05)
        c.line_to(x + w * 0.4, yd + h * 0.06)
        c.line_to(x - w * 0.4, yd + h * 0.06)
        c.close_path()
        c.fill()
    c.set_source_rgba(*GOLD, a)
    c.arc(x, y - 3 * h + h * 0.05, b * 0.04, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(0.3, 0.1, 0.08, a)
    c.arc(x, y - h * 0.35, b * 0.07, math.pi, 2 * math.pi)
    c.rectangle(x - b * 0.07, y - h * 0.35, b * 0.14, h * 0.35)
    c.fill()


def rauch(c: cairo.Context, x: float, y: float, t: float, a: float) -> None:
    if a <= 0:
        return
    c.set_source_rgba(*GOLD, a)
    c.set_line_width(4)
    c.move_to(x, y)
    c.line_to(x, y - 90)
    c.stroke()
    c.set_source_rgba(1, 0.4, 0.2, a)
    c.arc(x, y - 92, 5, 0, 2 * math.pi)
    c.fill()
    c.set_line_width(3)
    c.set_source_rgba(1, 1, 1, 0.35 * a)
    c.move_to(x, y - 100)
    for j in range(1, 30):
        u = j / 30
        c.line_to(x + 18 * math.sin(u * 8 - t * 2), y - 100 - 160 * u)
    c.stroke()


def szene_pagode(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pagode(c, MITTE, 1000, 520, phase(t, 0.1, 0.6))
    for k, dx in enumerate((-60, 0, 60)):
        rauch(c, MITTE + dx, 1180, t + k, phase(t, T(s, 1.18) + k * 0.15, 0.5))  # „beten“
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Am Morgen'), es.titel_schrift(80), anker='ma', deckkraft=phase(t, T(s, 0.8), 0.5))
    text(bild, (MITTE, 1240), L('Gebet in der Pagode').upper(), es.mono(30, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 2.36), 0.5))  # „Pagoden“
    text(bild, (MITTE, 1300), L('Pagode Kwan Tee, Port-Louis'), es.titel_schrift(48), GOLD_PIL, 'ma',
         phase(t, T(s, 3.88), 0.5))  # „Pagode Kwan Tee“
    return bild


def szene_fungpao(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    figur(c, MITTE - 260, 900, 110, AKZENT, phase(t, T(s, 0.78), 0.5))  # „Älteren“
    kind = phase(t, T(s, 1.92), 0.5)  # „Kindern“
    verbeugen = phase(t, T(s, 2.66) + 0.8, 0.6) * (1 - phase(t, T(s, 2.66) + 1.6, 0.6))
    c.save()
    c.translate(MITTE + 260, 1010)
    c.rotate(0.25 * verbeugen)
    figur(c, 0, -60, 70, (0.75, 0.9, 1.0), kind)
    c.restore()
    flug = glatt(phase(t, T(s, 1.34), T(s, 2.66) - T(s, 1.34)))  # „schenken“ … „Umschläge“
    ux = MITTE - 150 + 300 * flug
    uy = 820 - 120 * math.sin(flug * math.pi)
    umschlag(c, ux, uy, 60, phase(t, T(s, 1.34), 0.3), muenze=phase(t, T(s, 3.4), 0.5))  # „Geld“
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Rote Umschläge mit Geld'), es.titel_schrift(56), anker='ma',
         deckkraft=phase(t, T(s, 2.24), 0.5))  # „rote“
    text(bild, (MITTE, 1120), 'Fung Pao', es.titel_schrift(110), FROT_PIL, 'ma', phase(t, T(s, 4.22), 0.5))
    text(bild, (MITTE, 1260), L('von den Älteren für die Kinder').upper(), es.mono(28, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 4.22), 0.5))
    return bild


def szene_kuchen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    hx = (MITTE - 300, MITTE, MITTE + 300)
    for k, x in enumerate(hx):
        haus(c, x, 560, 150, phase(t, T(s, (0.5, 1.22, 1.22)[k]) + k * 0.1, 0.5))  # „Freunde“, „Nachbarn“
    ku = phase(t, T(s, 2.16), 0.6)  # „Gato“
    if ku > 0:
        c.set_source_rgba(0.3, 0.6, 0.3, ku)
        c.save()
        c.translate(MITTE, 960)
        c.scale(1, 0.42)
        c.arc(0, 0, 230, 0, 2 * math.pi)
        c.restore()
        c.fill()
        for dy, farbe in ((30, (0.35, 0.18, 0.08)), (0, (0.52, 0.28, 0.12))):
            c.set_source_rgba(*farbe, ku)
            c.save()
            c.translate(MITTE, 930 + dy)
            c.scale(1, 0.4)
            c.arc(0, 0, 160, 0, 2 * math.pi)
            c.restore()
            c.fill()
        c.set_source_rgba(1, 0.85, 0.6, 0.35 * ku)
        c.save()
        c.translate(MITTE - 40, 915)
        c.scale(1, 0.3)
        c.arc(0, 0, 60, 0, 2 * math.pi)
        c.restore()
        c.fill()
    pfeil = phase(t, T(s, 2.58), 0.8)
    if pfeil > 0:
        c.set_source_rgba(*GOLD, pfeil)
        c.set_line_width(5)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for x in hx:
            ex, ey = MITTE + (x - MITTE) * 0.85, 640
            c.move_to(MITTE + (x - MITTE) * 0.3, 860)
            c.line_to(MITTE + (x - MITTE) * 0.3 + (ex - MITTE - (x - MITTE) * 0.3) * pfeil, 860 + (ey - 860) * pfeil)
            c.stroke()
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Für Freunde und Nachbarn'), es.titel_schrift(56), anker='ma',
         deckkraft=phase(t, T(s, 0.5), 0.5))
    text(bild, (MITTE, 1100), 'Gato lasir', es.titel_schrift(96), GOLD_PIL, 'ma', ku)
    text(bild, (MITTE, 1230), L('der Wachskuchen').upper(), es.mono(30, True), es.HELLBLAU, 'ma',
         phase(t, T(s, 3.44), 0.5))  # „Wachskuchen“
    return bild


def loewe(c: cairo.Context, x: float, y: float, gr: float, t: float, a: float, augen: float, pupille: float) -> None:
    """Stilisierter Löwenkopf des Löwentanzes; augen = Glanz, pupille = rote Punkte (0–1)."""
    if a <= 0:
        return
    wipp = 12 * math.sin(t * 3)
    y += wipp
    c.set_source_rgba(1, 1, 1, a)  # Mähne
    for k in range(18):
        w = k / 18 * 2 * math.pi
        c.arc(x + math.cos(w) * gr, y + math.sin(w) * gr * 0.9, gr * 0.22, 0, 2 * math.pi)
        c.fill()
    c.set_source_rgba(*FROT, a)
    c.save()
    c.translate(x, y)
    c.scale(1, 0.9)
    c.arc(0, 0, gr, 0, 2 * math.pi)
    c.restore()
    c.fill()
    c.set_source_rgba(*GOLD, a)  # Stirn mit Horn
    c.arc(x, y - gr * 0.62, gr * 0.16, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(*AKZENT, a)
    runde_box(c, x - gr * 0.7, y - gr * 0.42, gr * 1.4, gr * 0.12, gr * 0.06)
    c.fill()
    for dx in (-1, 1):  # Augen
        ex, ey = x + dx * gr * 0.38, y - gr * 0.12
        c.set_source_rgba(1, 1, 1, a)
        c.arc(ex, ey, gr * 0.2, 0, 2 * math.pi)
        c.fill()
        if pupille > 0:
            c.set_source_rgba(0.75, 0.05, 0.08, a * pupille)
            c.arc(ex, ey, gr * 0.1 * pupille, 0, 2 * math.pi)
            c.fill()
        if augen > 0:
            c.set_source_rgba(1, 0.95, 0.6, 0.6 * augen * a)
            c.set_line_width(4)
            for j in range(8):
                w = j / 8 * 2 * math.pi
                c.move_to(ex + math.cos(w) * gr * 0.26, ey + math.sin(w) * gr * 0.26)
                c.line_to(ex + math.cos(w) * gr * (0.26 + 0.14 * augen), ey + math.sin(w) * gr * (0.26 + 0.14 * augen))
                c.stroke()
    c.set_source_rgba(*GOLD, a)  # Maul
    c.save()
    c.translate(x, y + gr * 0.42)
    c.scale(1, 0.45)
    c.arc(0, 0, gr * 0.45, 0, math.pi)
    c.restore()
    c.fill()
    c.set_source_rgba(1, 1, 1, a)
    for dx in (-0.25, -0.08, 0.08, 0.25):
        c.rectangle(x + dx * gr - 6, y + gr * 0.42, 12, 16)
        c.fill()


def szene_loewe(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    glueck = phase(t, T(s, 1.68), 0.6)  # „Glück“
    rot = phase(t, T(s, 5.48), 0.5)  # „rot“
    loewe(c, MITTE, 760, 250, t, phase(t, T(s, 0.76), 0.5), max(glueck * (1 - phase(t, T(s, 3.8), 0.4)),
                                                              phase(t, T(s, 5.48) + 0.3, 0.5)), rot)
    pinsel = phase(t, T(s, 4.54), 0.5) * (1 - phase(t, T(s, 5.48) + 0.3, 0.4))  # „Augen“
    if pinsel > 0:
        tupf = math.sin(phase(t, T(s, 5.48) - 0.2, 0.6) * math.pi)
        px, py = MITTE + 95 + 30, 760 - 30 - 90 * (1 - tupf) + 12 * math.sin(t * 3)
        c.save()
        c.translate(px, py)
        c.rotate(0.6)
        c.set_source_rgba(0.75, 0.55, 0.3, pinsel)
        runde_box(c, -8, -230, 16, 210, 6)
        c.fill()
        c.set_source_rgba(0.2, 0.2, 0.2, pinsel)
        c.move_to(-10, -22)
        c.line_to(10, -22)
        c.line_to(0, 10)
        c.close_path()
        c.fill()
        c.set_source_rgba(0.75, 0.05, 0.08, pinsel)
        c.arc(0, 4, 6, 0, 2 * math.pi)
        c.fill()
        c.restore()
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('Der Löwentanz'), es.titel_schrift(80), anker='ma', deckkraft=phase(t, T(s, 0.76), 0.5))
    text(bild, (MITTE, 1100), L('soll Glück und Schutz bringen'), es.text_schrift(46), GOLD_PIL, 'ma', glueck)
    zentriert(bild, 1200, L('Neue Löwen: Augen werden rot bemalt'), es.titel_schrift(48), es.WEISS,
              phase(t, T(s, 4.54), 0.5), breite=860)
    return bild


AFRIKA = [(0, 0), (120, -30), (230, -10), (300, 60), (330, 150), (420, 170), (390, 240), (330, 330), (300, 440),
          (250, 560), (200, 620), (150, 610), (120, 500), (100, 380), (60, 300), (-20, 250), (-60, 170), (-50, 70)]


def szene_einwanderung(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    weg = 1 - phase(t, T(s, 6.02), 0.4)  # „Mauritius ist …“
    kx, ky = MITTE - 330, 520
    mx, my = MITTE + 300, 860
    karte = phase(t, 0.0, 0.5) * weg
    c.set_source_rgba(*GRAU, 0.6 * karte)
    c.arc(kx, ky, 60, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(*AKZENT, karte)
    c.arc(mx, my, 22, 0, 2 * math.pi)
    c.fill()
    fahrt = glatt(phase(t, T(s, 1.06), T(s, 4.44) - T(s, 1.06)))  # „Chinesen“ … „Kanton“
    c.set_source_rgba(1, 1, 1, 0.5 * karte)
    c.set_line_width(3)
    c.set_dash([10, 10])
    c.move_to(kx + 40, ky + 50)
    c.curve_to(kx + 200, ky + 300, mx - 200, my - 120, mx - 30, my - 10)
    c.stroke()
    c.set_dash([])
    u = fahrt
    p0, p1, p2, p3 = (kx + 40, ky + 50), (kx + 200, ky + 300), (mx - 200, my - 120), (mx - 30, my - 10)
    bx = (1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * p1[0] + 3 * (1 - u) * u * u * p2[0] + u ** 3 * p3[0]
    by = (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * p1[1] + 3 * (1 - u) * u * u * p2[1] + u ** 3 * p3[1]
    schiff(c, bx, by - 10, 34, phase(t, T(s, 1.06), 0.4) * weg)
    af = phase(t, T(s, 6.02), 0.6)
    if af > 0:
        ax, ay, m = MITTE - 230, 560, 1.15
        c.set_source_rgba(*GRAU, 0.55 * af)
        c.move_to(ax + AFRIKA[0][0] * m, ay + AFRIKA[0][1] * m)
        for x, y in AFRIKA[1:]:
            c.line_to(ax + x * m, ay + y * m)
        c.close_path()
        c.fill()
        c.save()  # Madagaskar
        c.translate(ax + 450 * m, ay + 480 * m)
        c.rotate(0.35)
        c.scale(0.35, 1)
        c.arc(0, 0, 70, 0, 2 * math.pi)
        c.restore()
        c.fill()
        leuchten = phase(t, T(s, 7.12), 0.6)  # „einzige“
        px, py = ax + 560 * m, ay + 440 * m
        c.set_source_rgba(*FROT, af)
        c.arc(px, py, 14 + 10 * leuchten, 0, 2 * math.pi)
        c.fill()
        if leuchten > 0:
            c.set_source_rgba(*FROT, 0.35 * leuchten)
            c.set_line_width(4)
            c.arc(px, py, 40 + 20 * math.sin(t * 4), 0, 2 * math.pi)
            c.stroke()
    bild = zu_pil(fl)
    text(bild, (MITTE, 300), L('ab den 1780er-Jahren'), es.titel_schrift(70), GOLD_PIL, 'ma',
         phase(t, T(s, 2.5), 0.5) * weg)  # „1780er“
    text(bild, (kx, ky + 80), L('Kanton').upper(), es.mono(26, True), es.HELLBLAU, 'ma', karte)
    text(bild, (mx, my + 40), L('Mauritius').upper(), es.mono(26, True), es.HELLBLAU, 'ma', karte)
    text(bild, (MITTE, 1060), L('Die ersten Chinesen kamen aus Kanton'), es.text_schrift(42), es.WEISS, 'ma',
         phase(t, T(s, 4.44), 0.5) * weg)
    if af > 0:
        text(bild, (MITTE - 230 + 560 * 1.15 - 10, 560 + 440 * 1.15 + 40), L('Mauritius').upper(), es.mono(24, True),
             FROT_PIL, 'ma', af)
    zentriert(bild, 300, L('Einziges Land Afrikas mit diesem Feiertag'), es.titel_schrift(54), es.WEISS,
              phase(t, T(s, 7.12), 0.5), breite=860)
    return bild


WORT_GEBAEUDE = (1.6, 2.36, 2.86)  # „Behörden“, „Schulen“, „Bankfilialen“


def szene_geschlossen(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    arten = (('amt', 'Behörden'), ('schule', 'Schulen'), ('bank', 'Bankfilialen'))
    xs = (MITTE - 290, MITTE, MITTE + 290)
    for i, (art, _) in enumerate(arten):
        gebaeude(c, art, xs[i], 680, phase(t, T(s, WORT_GEBAEUDE[i]), 0.5))
        schloss(c, xs[i] + 80, 500, phase(t, T(s, 3.8) + i * 0.2, 0.4))  # „geschlossen“
    zwei = phase(t, T(s, 5.38), 0.6)  # „Wer arbeiten muss …“
    for k in range(6):
        for j, x in enumerate((MITTE - 90, MITTE + 90)):
            h = phase(t, T(s, 6.6) + j * 0.5 + k * 0.06, 0.25)  # „bekommt“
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
    text(bild, (MITTE, 330), L('Am Feiertag geschlossen'), es.titel_schrift(56), anker='ma',
         deckkraft=phase(t, T(s, 0.82), 0.5))  # „Feiertag“
    for i, (_, name) in enumerate(arten):
        text(bild, (xs[i], 720), L(name), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, T(s, WORT_GEBAEUDE[i]), 0.5))
    text(bild, (MITTE, 860), L('Arbeit am Feiertag'), es.titel_schrift(56), anker='ma', deckkraft=zwei)
    text(bild, (MITTE + 210, 1040), '2×', es.titel_schrift(110), GOLD_PIL, 'la', phase(t, T(s, 7.76), 0.5))
    text(bild, (MITTE, 1290), L('mindestens doppelter Lohn'), es.text_schrift(48), es.WEISS, 'ma',
         phase(t, T(s, 7.76), 0.5))  # „doppelten“
    return bild


def ziege(c: cairo.Context, x: float, y: float, gr: float, a: float) -> None:
    """Stilisierte Ziege nach rechts, Mittelpunkt des Körpers (x, y)."""
    if a <= 0:
        return
    c.set_source_rgba(1, 1, 1, a)
    c.save()
    c.translate(x, y)
    c.scale(1, 0.55)
    c.arc(0, 0, gr, 0, 2 * math.pi)
    c.restore()
    c.fill()
    c.set_line_width(gr * 0.13)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-0.6, -0.3, 0.35, 0.65):
        c.move_to(x + dx * gr, y + gr * 0.3)
        c.line_to(x + dx * gr, y + gr * 1.05)
        c.stroke()
    hx, hy = x + gr * 1.05, y - gr * 0.55
    c.move_to(x + gr * 0.7, y - gr * 0.2)
    c.line_to(hx, hy)
    c.set_line_width(gr * 0.3)
    c.stroke()
    c.save()
    c.translate(hx + gr * 0.15, hy)
    c.rotate(0.5)
    c.scale(1, 0.6)
    c.arc(0, 0, gr * 0.3, 0, 2 * math.pi)
    c.restore()
    c.fill()
    c.move_to(hx + gr * 0.25, hy + gr * 0.25)  # Bart
    c.line_to(hx + gr * 0.2, hy + gr * 0.5)
    c.set_line_width(gr * 0.08)
    c.stroke()
    c.set_source_rgba(*GOLD, a)  # Hörner
    c.set_line_width(gr * 0.1)
    c.move_to(hx - gr * 0.05, hy - gr * 0.15)
    c.curve_to(hx - gr * 0.3, hy - gr * 0.6, hx - gr * 0.6, hy - gr * 0.5, hx - gr * 0.55, hy - gr * 0.25)
    c.stroke()


def szene_termin(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    blatt_weg = 1 - phase(t, T(s, 6.62), 0.5)  # „Dann beginnt …“
    schluss = phase(t, T(s, 9.52), 0.7)  # „Alle Feiertage …“
    x, y, b, h = MITTE - 230, 560, 460, 520
    a = phase(t, T(s, 1.0), 0.5) * blatt_weg  # „2027“
    kalenderblatt(c, x, y, b, h, a, kreis=phase(t, T(s, 4.92), 0.8))  # „6.“
    zg = phase(t, T(s, 6.94), 0.6) * (1 - schluss)  # „beginnt“
    ziege(c, MITTE - 40, 820, 170, zg)
    if schluss > 0:
        c.set_source_rgba(*AKZENT, schluss)
        runde_box(c, MITTE - 60, 1180, 120, 10, 5)
        c.fill()
    bild = zu_pil(fl)
    if a > 0:
        blatt_text(bild, x, y, b, h, '6', L('Februar'), a)
    text(bild, (MITTE, 300), L('Frühlingsfest 2027'), es.titel_schrift(64), anker='ma',
         deckkraft=phase(t, T(s, 1.0), 0.5) * (1 - schluss))
    text(bild, (MITTE, 1140), L('Samstag'), es.titel_schrift(72), GOLD_PIL, 'ma',
         phase(t, T(s, 3.88), 0.5) * blatt_weg)  # „Samstag“
    text(bild, (MITTE, 1080), L('Jahr der Ziege'), es.titel_schrift(72), GOLD_PIL, 'ma',
         phase(t, T(s, 8.16), 0.5) * (1 - schluss))  # „Ziege“
    if schluss > 0:  # Schlusskarte: Logo, Adresse, Dossier mit Stand
        logo = es.logo_weiss(220, round(schluss, 2))
        bild.paste(logo, (MITTE - 110, 560), logo)
        text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=schluss)
        text(bild, (MITTE, 980), L('Dossier Feiertage auf Mauritius'), es.text_schrift(44), es.HELLBLAU, 'ma',
             schluss)
        text(bild, (MITTE, 1060), L('Stand: 30.12.2026').upper(), es.mono(28, True), AKZENT_PIL, 'ma', schluss)
    return bild


SZENEN = [
    Szene(1, 'Das chinesische Frühlingsfest, das Neujahr der Sino-Mauritier.', '', szene_titel),
    Szene(2, 'Es folgt dem chinesischen Mondkalender.', 'Dossier Feiertage', szene_mond),
    Szene(3, 'Vor dem Fest wird das Haus geputzt, alte Sachen kommen weg. Dekoration und Kleidung sind rot, die '
             'Farbe des Glücks.', "L'Express", szene_putzen),
    Szene(4, 'Am Vorabend isst die ganze Familie zusammen. Danach vertreiben Knallkörper die bösen Geister.',
          "L'Express", szene_vorabend),
    Szene(5, 'Am Morgen beten viele in den Pagoden, etwa in der Pagode Kwan Tee in Port-Louis.', "L'Express",
          szene_pagode),
    Szene(6, 'Die Älteren schenken den Kindern rote Umschläge mit Geld, die Fung Pao.', "L'Express", szene_fungpao),
    Szene(7, 'Freunde und Nachbarn bekommen Gato lasir, den Wachskuchen.', "L'Express", szene_kuchen),
    Szene(8, 'Der Löwentanz soll Glück und Schutz bringen. Vorher werden die Augen neuer Löwen rot bemalt.',
          "L'Express", szene_loewe, pause_nach=1.2),
    Szene(9, 'Die ersten Chinesen kamen in den 1780er-Jahren aus Kanton. Mauritius ist das einzige Land Afrikas, in '
             'dem das Fest Feiertag ist.', 'Dossier Feiertage', szene_einwanderung, pause_nach=1.2),
    Szene(10, 'Am Feiertag haben Behörden, Schulen und Bankfilialen geschlossen. Wer arbeiten muss, bekommt '
              'mindestens den doppelten Lohn.', "Workers' Rights Act 2019", szene_geschlossen, pause_nach=1.2),
    Szene(11, 'Im Jahr 2027 fällt das Fest auf Samstag, den 6. Februar. Dann beginnt das Jahr der Ziege. Alle '
              'Feiertage finden Sie im Dossier auf gazet.morisyen.de.', 'Büro des Premierministers', szene_termin,
          pause_nach=1.4),
]

# Deutsch spricht die Standardstimme Helmut (lernvideo.STANDARD_ELEVENLABS); gesprochene Schreibweisen:
ELEVENLABS_SPRECHEN = {'de': {'2027': 'Zweitausendsiebenundzwanzig', '1780er-Jahren': 'siebzehnhundertachtziger Jahren'}}

TEXTE = {
    'en': {
        1: 'The Chinese Spring Festival, the New Year of the Sino-Mauritians.',
        2: 'It follows the Chinese lunar calendar.',
        3: 'Before the festival, the house is cleaned and old things are thrown out. Decorations and clothes are red, '
           'the colour of luck.',
        4: 'On the eve, the whole family eats together. Afterwards, firecrackers chase away evil spirits.',
        5: 'In the morning, many people pray in the pagodas, for example at the Kwan Tee pagoda in Port Louis, the capital.',
        6: 'The elders give the children red envelopes with money, the fung pao.',
        7: 'Friends and neighbours receive gato lasir, the wax cake.',
        8: 'The lion dance is meant to bring luck and protection. Beforehand, the eyes of new lions are painted red.',
        9: 'The first Chinese came in the 1780s, from Canton. Mauritius is the only country in Africa where the '
           'festival is a public holiday.',
        10: 'On the public holiday, government offices, schools and bank branches are closed. Anyone who has to work '
            'gets at least double pay.',
        11: 'In 2027, the festival falls on Saturday, 6 February. Then the Year of the Goat begins. You can find all '
            'public holidays in the explainer at gazet.morisyen.de.',
    },
    'fr': {
        1: 'La fête du Printemps chinoise, le Nouvel An des Sino-Mauriciens.',
        2: 'Elle suit le calendrier lunaire chinois.',
        3: 'Avant la fête, on nettoie la maison et on jette les vieilles affaires. Les décorations et les vêtements '
           'sont rouges, la couleur de la chance.',
        4: 'La veille, toute la famille dîne ensemble. Ensuite, des pétards chassent les mauvais esprits.',
        5: 'Le matin, beaucoup prient dans les pagodes, par exemple à la pagode Kwan Tee à Port-Louis.',
        6: "Les aînés offrent aux enfants des enveloppes rouges avec de l'argent, les fung pao.",
        7: 'Les amis et les voisins reçoivent du gato lasir, le gâteau la cire.',
        8: 'La danse du lion doit apporter chance et protection. Avant, les yeux des nouveaux lions sont peints en '
           'rouge.',
        9: "Les premiers Chinois sont arrivés dans les années 1780, de Canton. Maurice est le seul pays d'Afrique où "
           'cette fête est fériée.',
        10: 'Ce jour férié, les administrations, les écoles et les agences bancaires sont fermées. Qui doit travailler '
            'est payé au moins le double.',
        11: "En 2027, la fête tombe le samedi 6 février. Commence alors l'année de la Chèvre. Tous les jours fériés "
            'sont dans le dossier sur gazet.morisyen.de.',
    },
}

# Wort-Anker je Szene (deutsch, englisch, französisch) für lernvideo.T; leer = in dieser Sprache ohne Anker
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('Neujahr', 'New', 'Nouvel')],
    2: [('Mondkalender', 'lunar', 'calendrier')],
    3: [('geputzt', 'cleaned', 'maison'),  # Erkennung hört „nettoie“ nicht sicher
        ('alte', 'old', 'vieilles'), ('Dekoration', 'Decorations', 'décorations'),
        ('Kleidung', 'clothes', 'vêtements'), ('Farbe', 'colour', 'couleur')],
    4: [('Vorabend', '', 'veille'), ('Familie', 'family', 'famille'), ('Knallkörper', 'firecrackers', 'pétards')],
    5: [('Morgen', 'morning', 'matin'), ('beten', 'pray', 'beaucoup'),  # „prient“ wird oft als „pris“ erkannt
        ('Pagoden', 'pagodas', 'pagodes'),
        ('Pagode', 'example', 'exemple')],
    6: [('Älteren', 'elders', 'aînés'), ('schenken', 'give', 'offrent'), ('Kindern', 'children', 'enfants'),
        ('rote', 'red', ''), ('Umschläge', 'envelopes', 'enveloppes'), ('Geld', 'money', 'argent')],
    7: [('Nachbarn', 'neighbours', 'voisins'), ('Wachskuchen', 'wax', '')],
    8: [('Löwentanz', 'lion', 'danse'), ('Glück', 'luck', 'chance'), ('Augen', 'eyes', 'yeux'), ('rot', 'red', 'rouge')],
    9: [('Chinesen', 'Chinese', 'Chinois'), ('Kanton', 'Canton', 'Canton'), ('einzige', 'only', 'seul')],
    10: [('Behörden', 'offices', 'administrations'), ('Schulen', 'schools', 'écoles'), ('Bankfilialen', 'bank', 'agences'),
         ('geschlossen', 'closed', 'fermées'), ('bekommt', 'gets', 'payer'), ('doppelten', 'double', 'double')],
    11: [('2027', '2027', '2027'), ('Samstag', 'Saturday', 'samedi'), ('Ziege', 'Goat', 'Chèvre'),
         ('Alle', 'all', 'Tous')],
}

UI: dict[str, dict[str, str]] = {
    'en': {
        'Chinesisches': 'Chinese', 'Frühlingsfest': 'Spring Festival',
        'Das Neujahr der Sino-Mauritier': 'New Year of the Sino-Mauritians', 'Mondkalender': 'Lunar calendar',
        'Neumond': 'New moon', 'Jan.': 'Jan', 'Feb.': 'Feb',
        'Neumond zwischen 21. Januar und 20. Februar': 'New moon between 21 January and 20 February',
        'Vor dem Fest': 'Before the festival', 'alt': 'old', 'Hausputz': 'Big clean',
        'Rot, die Farbe des Glücks': 'Red, the colour of luck', 'Am Vorabend': 'On the eve',
        'Die ganze Familie isst zusammen': 'The whole family eats together',
        'Knallkörper vertreiben böse Geister': 'Firecrackers chase away evil spirits', 'Am Morgen': 'In the morning',
        'Gebet in der Pagode': 'Prayer in the pagoda', 'Pagode Kwan Tee, Port-Louis': 'Kwan Tee pagoda, Port Louis',
        'Rote Umschläge mit Geld': 'Red envelopes with money',
        'von den Älteren für die Kinder': 'from the elders to the children',
        'Für Freunde und Nachbarn': 'For friends and neighbours', 'der Wachskuchen': 'the wax cake',
        'Der Löwentanz': 'The lion dance', 'soll Glück und Schutz bringen': 'meant to bring luck and protection',
        'Neue Löwen: Augen werden rot bemalt': 'New lions: eyes are painted red', 'ab den 1780er-Jahren': 'from the 1780s',
        'Kanton': 'Canton', 'Mauritius': 'Mauritius', 'Die ersten Chinesen kamen aus Kanton': 'The first Chinese came from Canton',
        'Einziges Land Afrikas mit diesem Feiertag': 'The only country in Africa with this public holiday',
        'Am Feiertag geschlossen': 'Closed on the holiday', 'Behörden': 'Government offices', 'Schulen': 'Schools',
        'Bankfilialen': 'Bank branches', 'Arbeit am Feiertag': 'Working on the holiday',
        'mindestens doppelter Lohn': 'at least double pay', 'Frühlingsfest 2027': 'Spring Festival 2027',
        'Februar': 'February', 'Samstag': 'Saturday', 'Jahr der Ziege': 'Year of the Goat',
        'Dossier Feiertage auf Mauritius': 'Explainer: public holidays in Mauritius',
        'Stand: 30.12.2026': 'As of 30 Dec 2026', 'Dossier Feiertage': 'Explainer: public holidays',
        'Büro des Premierministers': "Prime Minister's Office",
    },
    'fr': {
        'Chinesisches': 'Fête du', 'Frühlingsfest': 'Printemps',
        'Das Neujahr der Sino-Mauritier': 'Le Nouvel An des Sino-Mauriciens', 'Mondkalender': 'Calendrier lunaire',
        'Neumond': 'Nouvelle lune', 'Jan.': 'janv.', 'Feb.': 'févr.',
        'Neumond zwischen 21. Januar und 20. Februar': 'Nouvelle lune entre le 21 janvier et le 20 février',
        'Vor dem Fest': 'Avant la fête', 'alt': 'vieux', 'Hausputz': 'Grand ménage',
        'Rot, die Farbe des Glücks': 'Le rouge, couleur de la chance', 'Am Vorabend': 'La veille',
        'Die ganze Familie isst zusammen': 'Toute la famille dîne ensemble',
        'Knallkörper vertreiben böse Geister': 'Les pétards chassent les mauvais esprits', 'Am Morgen': 'Le matin',
        'Gebet in der Pagode': 'Prière à la pagode', 'Pagode Kwan Tee, Port-Louis': 'Pagode Kwan Tee, Port-Louis',
        'Rote Umschläge mit Geld': "Enveloppes rouges avec de l'argent",
        'von den Älteren für die Kinder': 'des aînés aux enfants',
        'Für Freunde und Nachbarn': 'Pour les amis et les voisins', 'der Wachskuchen': 'le gâteau la cire',
        'Der Löwentanz': 'La danse du lion', 'soll Glück und Schutz bringen': 'pour la chance et la protection',
        'Neue Löwen: Augen werden rot bemalt': 'Nouveaux lions : les yeux peints en rouge',
        'ab den 1780er-Jahren': 'dès les années 1780', 'Kanton': 'Canton', 'Mauritius': 'Maurice',
        'Die ersten Chinesen kamen aus Kanton': 'Les premiers Chinois venaient de Canton',
        'Einziges Land Afrikas mit diesem Feiertag': "Seul pays d'Afrique où cette fête est fériée",
        'Am Feiertag geschlossen': 'Fermé le jour férié', 'Behörden': 'Administrations', 'Schulen': 'Écoles',
        'Bankfilialen': 'Agences bancaires', 'Arbeit am Feiertag': 'Travail un jour férié',
        'mindestens doppelter Lohn': 'au moins le double du salaire', 'Frühlingsfest 2027': 'Fête du Printemps 2027',
        'Februar': 'février', 'Samstag': 'Samedi', 'Jahr der Ziege': 'Année de la Chèvre',
        'Dossier Feiertage auf Mauritius': 'Dossier : les jours fériés à Maurice',
        'Stand: 30.12.2026': 'Situation au 30/12/2026', 'Dossier Feiertage': 'Dossier jours fériés',
        'Büro des Premierministers': 'Bureau du Premier ministre',
    },
}

QUELLEN = [
    ("L'Express – Une célébration traditionnelle et familiale (16.2.2026)",
     'https://fr.allafrica.com/stories/202602170326.html'),
    ("L'Express – Entre traditions et spiritualité, place à l'année du Cheval de Feu (17.2.2026)",
     'https://fr.allafrica.com/stories/202602170251.html'),
    ("L'Express – Dix nouveaux lions prêts à entrer en scène (3.2.2026)",
     'https://fr.allafrica.com/stories/202602040199.html'),
    ('Embassy of the PRC in Mauritius – Spring Festival in Mauritius (2019)',
     'https://mu.china-embassy.gov.cn/eng/sgxw/201902/t20190225_6578107.htm'),
    ('South China Morning Post – Year of the Fire Goat 2027',
     'https://www.scmp.com/lifestyle/chinese-zodiac/article/3378645/why-year-fire-goat-2027-could-be-one-crisis-or-prosperity'),
    ("Workers' Rights Act 2019 (consolidated, 9 August 2025)",
     "https://labour.govmu.org/Documents/Legislations/THE%20WORKERS%20RIGHTS%20Act%202019/"
     "A%20Consolidated%20Version%20of%20the%20Workers'%20Rights%20Act%202019%20as%20at%209%20August%202025.pdf"),
    ("Prime Minister's Office – Public Holidays 2027", 'https://pmo.govmu.org/Communique/Public_Holidays_2027.pdf'),
]

VORSCHAU_FOTO = None  # gezeichnet, siehe vorschau_grafik()
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Chinesisches', 'Frühlingsfest'], 'zahl': '6.2.2027',
           'zahl_text': 'das Neujahr der Sino-Mauritier', 'stand': 'FEIERTAGE AUF MAURITIUS', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Chinese', 'Spring Festival'], 'zahl': '6 Feb 2027',
           'zahl_text': 'New Year of the Sino-Mauritians', 'stand': 'PUBLIC HOLIDAYS IN MAURITIUS', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Fête du', 'Printemps'], 'zahl': '06/02/2027',
           'zahl_text': 'le Nouvel An des Sino-Mauriciens', 'stand': 'JOURS FÉRIÉS À MAURICE', 'foto': ''},
}


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: Löwenkopf zwischen zwei roten Laternen."""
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
    for dx in (-230, 230):
        laterne(c, mx + dx, my - 150, 70, 0.0, 1.0)
    loewe(c, mx, my + 60, 190, 0.0, 1.0, 1.0, 1.0)
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


_SERIE = {'de': 'Feiertage auf Mauritius', 'en': 'Public holidays in Mauritius', 'fr': 'Les jours fériés à Maurice'}
YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Chinesisches Frühlingsfest: das Neujahr der Sino-Mauritier #Shorts | Gazet Morisyen erklärt',
        'text': ('Das chinesische Frühlingsfest auf Mauritius: Hausputz und Rot vor dem Fest, das Familienessen am '
                 'Vorabend, Knallkörper, Gebete in den Pagoden, rote Umschläge (Fung Pao), Gato lasir für die '
                 'Nachbarn und der Löwentanz. Dazu Geschichte und was am Feiertag gilt.\n\n'
                 f'Reihe „{_SERIE["de"]}“. Alle Feiertage, Termine und Quellen im Dossier (Stand: 30.12.2026):\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (ElevenLabs, Stimme „Helmut“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Frühlingsfest', 'Chinesisches Neujahr', 'Sino-Mauritier', 'Löwentanz', 'Feiertage',
                 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Chinese Spring Festival: New Year for Sino-Mauritians #Shorts | Gazet Morisyen explains',
        'text': ('The Chinese Spring Festival in Mauritius: the big clean and the colour red, the family dinner on '
                 'the eve, firecrackers, prayers in the pagodas, red envelopes (fung pao), gato lasir for the '
                 'neighbours and the lion dance. Plus history and what applies on the public holiday.\n\n'
                 f'Series "{_SERIE["en"]}". All public holidays, dates and sources in our explainer '
                 f'(as of 30 December 2026):\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'Spring Festival', 'Chinese New Year', 'Sino-Mauritians', 'lion dance',
                 'public holidays', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Fête du Printemps : le Nouvel An des Sino-Mauriciens #Shorts | Gazet Morisyen explique',
        'text': ('La fête du Printemps à Maurice : le grand ménage et le rouge, le dîner en famille la veille, les '
                 'pétards, les prières dans les pagodes, les enveloppes rouges (fung pao), le gato lasir pour les '
                 "voisins et la danse du lion. Avec l'histoire et ce qui s'applique ce jour férié."
                 f'\n\nSérie « {_SERIE["fr"]} ». Tous les jours fériés, dates et sources dans notre dossier '
                 f'(situation au 30 décembre 2026) :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'Fête du Printemps', 'Nouvel An chinois', 'Sino-Mauriciens', 'danse du lion',
                 'jours fériés', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
