"""
Short „Falsche Banken auf Mauritius“ (Meldung „Notenbank warnt vor zwei nicht lizenzierten Banken“, 4.12.2026),
Hochformat 1080 × 1920, rund eine Minute.
Grundlage: Mitteilung der Bank of Mauritius vom 4.12.2026 laut Défi Media, dazu Défi Media vom 13. und 21.5.2026
(frühere Warnung, Interview mit dem Sprecher der Notenbank) und die Liste der zugelassenen Banken (Bank One Limited).
Es gibt kein Dossier; der Abspann verweist auf die Themenseite. Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import HELL, L, ROT, Szene, T, WASSER, WEISS, leinwand, phase, runde_box, text, zu_pil
from lernvideos.strom import GELB, GELB_PIL, MINT_PIL, ROT_PIL, haken, kasten, kreuz, passend

STAMM = 'lernvideo-bankenwarnung-short'
STAND_DATUM = dt.date(2026, 12, 4)
DOSSIER_URL = 'https://gazet.morisyen.de/thema/warnung-unlizenzierte-banken'  # Themenseite (kein Dossier)
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe

NAME_1 = 'MAURITIUS UNITÉ BANK'
NAME_2 = 'ONE BANK'
TELEFON = '202 3800'


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    return zu_pil(fl)


def mono_passend(bild, xy, inhalt, breite, groesse, farbe, anker='ma', a=1.0):
    passend(bild, xy, inhalt, breite, groesse, farbe, anker, a, schrift=lambda g: es.mono(g, True))


def kopf(bild: Image.Image, inhalt: str, t: float, start: float, y: int = 250, farbe=es.HELLBLAU) -> None:
    mono_passend(bild, (MITTE, y), L(inhalt), 860, 34, farbe, 'ma', phase(t, start, 0.5))


# ----------------------------------------------------------------- Zeichenhilfen

def bank(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=HELL, staerke: float = 1.0) -> None:
    """Bankgebäude mit Giebel und vier Säulen; x = Mitte, y = Giebelspitze, g = Breite."""
    if a <= 0:
        return
    h = g * 0.82
    c.save()
    c.set_source_rgba(*farbe, 0.95 * a)
    c.move_to(x, y)
    c.line_to(x + g / 2, y + h * 0.30)
    c.line_to(x - g / 2, y + h * 0.30)
    c.close_path()
    c.fill()
    c.rectangle(x - g * 0.46, y + h * 0.34, g * 0.92, h * 0.07)
    c.fill()
    sb = g * 0.10
    for i in range(4):
        sx = x - g * 0.40 + i * (g * 0.80 - sb) / 3
        c.rectangle(sx, y + h * 0.45, sb, h * 0.38 * staerke)
        c.fill()
    c.rectangle(x - g * 0.48, y + h * 0.86, g * 0.96, h * 0.06)
    c.fill()
    c.rectangle(x - g * 0.54, y + h * 0.94, g * 1.08, h * 0.06)
    c.fill()
    c.restore()


def warndreieck(c: cairo.Context, x: float, y: float, g: float, a: float) -> None:
    """Rotes Warndreieck mit Ausrufezeichen; x = Mitte, y = Spitze, g = Seitenlänge."""
    if a <= 0:
        return
    h = g * 0.87
    c.save()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_width(g * 0.10)
    c.move_to(x, y)
    c.line_to(x + g / 2, y + h)
    c.line_to(x - g / 2, y + h)
    c.close_path()
    c.set_source_rgba(*ROT, 0.95 * a)
    c.fill_preserve()
    c.stroke()
    c.set_source_rgba(1, 1, 1, a)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(g * 0.085)
    c.move_to(x, y + h * 0.36)
    c.line_to(x, y + h * 0.66)
    c.stroke()
    c.arc(x, y + h * 0.84, g * 0.05, 0, 2 * math.pi)
    c.fill()
    c.restore()


def handy(c: cairo.Context, x: float, y: float, b: float, h: float, a: float) -> None:
    """Handy im Hochformat; x, y = linke obere Ecke."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(1, 1, 1, 0.10 * a)
    runde_box(c, x, y, b, h, b * 0.11)
    c.fill_preserve()
    c.set_source_rgba(*HELL, 0.9 * a)
    c.set_line_width(6)
    c.stroke()
    c.set_source_rgba(*HELL, 0.7 * a)
    runde_box(c, x + b * 0.36, y + 22, b * 0.28, 12, 6)
    c.fill()
    c.restore()


def urkunde(c: cairo.Context, x: float, y: float, b: float, h: float, a: float) -> None:
    """Lizenz-Urkunde mit Zeilen und Siegel; x, y = linke obere Ecke."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(1, 1, 1, 0.92 * a)
    runde_box(c, x, y, b, h, 14)
    c.fill()
    c.set_source_rgba(*lv.NAVY, 0.55 * a)
    c.set_line_width(9)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, anteil in enumerate((0.55, 0.76, 0.76, 0.62)):
        yy = y + h * (0.20 + i * 0.12)
        c.move_to(x + b * 0.12, yy)
        c.line_to(x + b * (0.12 + anteil), yy)
        c.stroke()
    c.set_source_rgba(*GELB, a)
    c.arc(x + b * 0.72, y + h * 0.78, b * 0.11, 0, 2 * math.pi)
    c.fill()
    c.restore()


def schloss(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=WASSER) -> None:
    """Vorhängeschloss; x = Mitte, y = Oberkante des Bügels, g = Breite."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*farbe, a)
    c.set_line_width(g * 0.16)
    c.arc(x, y + g * 0.36, g * 0.28, math.pi, 2 * math.pi)
    c.line_to(x + g * 0.28, y + g * 0.56)
    c.move_to(x - g * 0.28, y + g * 0.36)
    c.line_to(x - g * 0.28, y + g * 0.56)
    c.stroke()
    runde_box(c, x - g / 2, y + g * 0.52, g, g * 0.72, g * 0.12)
    c.fill()
    c.set_source_rgba(*lv.NAVY, a)
    c.arc(x, y + g * 0.82, g * 0.09, 0, 2 * math.pi)
    c.fill()
    c.restore()


def schein(c: cairo.Context, x: float, y: float, g: float, a: float) -> None:
    """Geldschein; x, y = Mitte, g = Breite."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*WASSER, 0.95 * a)
    runde_box(c, x - g / 2, y - g * 0.27, g, g * 0.54, g * 0.06)
    c.fill()
    c.set_source_rgba(*lv.NAVY, 0.75 * a)
    c.arc(x, y, g * 0.13, 0, 2 * math.pi)
    c.fill()
    c.restore()


def sprechblase(c: cairo.Context, x: float, y: float, b: float, h: float, a: float) -> None:
    """Sprechblase mit Spitze unten links; x, y = linke obere Ecke."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(1, 1, 1, 0.95 * a)
    runde_box(c, x, y, b, h, 36)
    c.fill()
    c.move_to(x + b * 0.16, y + h - 4)
    c.line_to(x + b * 0.06, y + h + 70)
    c.line_to(x + b * 0.34, y + h - 4)
    c.close_path()
    c.fill()
    c.restore()


def hoerer(c: cairo.Context, x: float, y: float, g: float, a: float) -> None:
    """Telefonhörer (schräg); x, y = Mitte, g = Länge."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(-0.6)
    c.set_source_rgba(*HELL, 0.95 * a)
    c.set_line_width(g * 0.16)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(0, g * 0.36, g * 0.52, math.pi * 1.25, math.pi * 1.75)
    c.stroke()
    for sx in (-1, 1):
        runde_box(c, sx * g * 0.40 - g * 0.15, -g * 0.12, g * 0.30, g * 0.26, g * 0.08)
        c.fill()
    c.restore()


def wappen(c: cairo.Context, x: float, y: float, g: float, a: float) -> None:
    """Schild mit Stern (Polizei); x = Mitte, y = Oberkante, g = Breite."""
    if a <= 0:
        return
    h = g * 1.15
    c.save()
    c.move_to(x - g / 2, y)
    c.line_to(x + g / 2, y)
    c.line_to(x + g / 2, y + h * 0.50)
    c.curve_to(x + g / 2, y + h * 0.80, x + g * 0.2, y + h * 0.94, x, y + h)
    c.curve_to(x - g * 0.2, y + h * 0.94, x - g / 2, y + h * 0.80, x - g / 2, y + h * 0.50)
    c.close_path()
    c.set_source_rgba(1, 1, 1, 0.12 * a)
    c.fill_preserve()
    c.set_source_rgba(*HELL, 0.95 * a)
    c.set_line_width(8)
    c.stroke()
    c.set_source_rgba(*GELB, a)
    r = g * 0.26
    for i in range(10):
        w = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        (c.move_to if i == 0 else c.line_to)(x + rr * math.cos(w), y + h * 0.44 + rr * math.sin(w))
    c.close_path()
    c.fill()
    c.restore()


def namensschild(c: cairo.Context, bild_texte: list, y: float, name: str, a: float, stempel: float = 0.0,
                 farbe=HELL) -> None:
    """Namensschild über die Bildbreite; der Text wird nach dem Zeichnen gesetzt (bild_texte)."""
    if a <= 0:
        return
    b, h = 880, 170
    x = MITTE - b / 2
    kasten(c, x, y, b, h, a, ROT if stempel > 0 else farbe)
    bild_texte.append(('name', (MITTE, y + h / 2), name, a))
    if stempel > 0:
        bild_texte.append(('stempel', (MITTE, y + h + 44), 'Keine Lizenz', stempel))


def texte_setzen(bild: Image.Image, bild_texte: list) -> None:
    for art, xy, inhalt, a in bild_texte:
        if art == 'name':
            passend(bild, xy, inhalt, 800, 64, es.WEISS, 'mm', a)
        else:
            mono_passend(bild, xy, L(inhalt).upper(), 800, 34, ROT_PIL, 'ma', a)


# ----------------------------------------------------------------- Szene 1: Titel

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, 0, 0.5)
    bank(c, MITTE, 330, 560, a)
    fall = phase(t, T(s, 0.5), 0.5)
    warndreieck(c, MITTE, 420 - 260 * (1 - fall), 300, fall)
    bild = zu_pil(fl)
    passend(bild, (MITTE, 900), L('Falsche Banken'), 900, 120, ROT_PIL, 'ma', phase(t, T(s, 1.6), 0.5))
    passend(bild, (MITTE, 1050), L('auf Mauritius'), 900, 84, es.WEISS, 'ma', phase(t, T(s, 2.3), 0.5))
    mono_passend(bild, (MITTE, 1220), L('STAND: 4. DEZEMBER 2026'), 860, 30, es.HELLBLAU, 'ma', phase(t, T(s, 2.9), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 2: zwei Namen

def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    bank(c, MITTE, 300, 250, phase(t, T(s, 0.5), 0.5))
    texte: list = []
    namensschild(c, texte, 720, NAME_1, phase(t, T(s, 3.0), 0.5))
    namensschild(c, texte, 960, NAME_2, phase(t, T(s, 4.9), 0.5))
    bild = zu_pil(fl)
    kopf(bild, 'DIE NOTENBANK WARNT', t, T(s, 0.5), 560, GELB_PIL)
    mono_passend(bild, (MITTE, 640), L('vor zwei Namen'), 860, 30, es.HELLBLAU, 'ma', phase(t, T(s, 1.8), 0.5))
    texte_setzen(bild, texte)
    return bild


# ----------------------------------------------------------------- Szene 3: Auftritt in sozialen Netzwerken

def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    hx, hy, hb, hh = MITTE - 250, 330, 500, 900
    ha = phase(t, T(s, 0.5), 0.6)
    handy(c, hx, hy, hb, hh, ha)
    pa = phase(t, T(s, 2.7), 0.5)
    kasten(c, hx + 40, hy + 90, hb - 80, 330, pa, HELL)
    bank(c, hx + 130, hy + 130, 110, pa)
    ka = phase(t, T(s, 4.6), 0.5)
    kasten(c, hx + 40, hy + 460, hb - 80, 300, ka, WASSER)
    for i in range(3):
        schein(c, hx + 150 + i * 100, hy + 660 - i * 14, 150, ka)
    bild = zu_pil(fl)
    kopf(bild, 'IN SOZIALEN NETZWERKEN', t, T(s, 1.3), 250)
    passend(bild, (hx + 210, hy + 200), L('„Bank“'), 220, 56, es.WEISS, 'lm', pa)
    mono_passend(bild, (hx + hb / 2, hy + 330), L('angeblich zugelassen'), hb - 120, 26, es.HELLBLAU, 'ma',
                 phase(t, T(s, 3.0), 0.5))
    passend(bild, (hx + hb / 2, hy + 500), L('Kredit-Angebot'), hb - 120, 54, MINT_PIL, 'ma', ka)
    return bild


# ----------------------------------------------------------------- Szene 4: keine Lizenz

def szene_04(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    ua = phase(t, T(s, 0.5), 0.5)
    urkunde(c, MITTE - 170, 330, 340, 420, ua)
    kreuz(c, MITTE, 540, 330, phase(t, T(s, 1.6), 0.4))
    texte: list = []
    namensschild(c, texte, 900, NAME_1, phase(t, T(s, 0.5), 0.5), phase(t, T(s, 1.6), 0.4))
    namensschild(c, texte, 1180, NAME_2, phase(t, T(s, 0.5), 0.5), phase(t, T(s, 2.3), 0.4))
    bild = zu_pil(fl)
    kopf(bild, 'WEDER ZUGELASSEN NOCH REGULIERT', t, T(s, 1.3), 250, ROT_PIL)
    texte_setzen(bild, texte)
    return bild


# ----------------------------------------------------------------- Szene 5: nicht verwechseln mit Bank One

def szene_05(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    la = phase(t, T(s, 1.0), 0.5)
    ra = phase(t, T(s, 1.7), 0.5)
    b, h = 880, 330
    x = MITTE - b / 2
    kasten(c, x, 380, b, h, la, ROT)
    kreuz(c, x + 130, 380 + h / 2, 120, la)
    kasten(c, x, 900, b, h, ra, WASSER)
    haken(c, x + 80, 900 + h / 2, 110, phase(t, T(s, 2.8), 0.4))
    un = phase(t, T(s, 1.7), 0.4)
    if un > 0:
        c.set_source_rgba(*GELB, un)
        c.set_line_width(10)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for dy in (-16, 16):
            c.move_to(MITTE - 46, 805 + dy)
            c.line_to(MITTE + 46, 805 + dy)
            c.stroke()
        c.move_to(MITTE + 30, 760)
        c.line_to(MITTE - 30, 850)
        c.stroke()
    bild = zu_pil(fl)
    kopf(bild, 'NICHT VERWECHSELN', t, T(s, 0.5), 250, GELB_PIL)
    passend(bild, (x + 240, 380 + h / 2 - 40), NAME_2, 600, 84, es.WEISS, 'lm', la)
    mono_passend(bild, (x + 240, 380 + h / 2 + 50), L('KEINE LIZENZ'), 600, 32, ROT_PIL, 'la', la)
    passend(bild, (x + 240, 900 + h / 2 - 40), 'Bank One', 600, 84, es.WEISS, 'lm', ra)
    mono_passend(bild, (x + 240, 900 + h / 2 + 50), L('ZUGELASSENE BANK'), 600, 32, MINT_PIL, 'la', ra)
    return bild


# ----------------------------------------------------------------- Szene 6: Risiko

def szene_06(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    ba = phase(t, T(s, 2.5), 0.5)
    kasten(c, MITTE - 440, 360, 880, 370, ba, ROT)
    lauf = phase(t, T(s, 2.5), 1.6)
    for i in range(3):
        p = max(0.0, min(1.0, lauf * 1.6 - i * 0.25))
        schein(c, MITTE - 300 + 600 * p, 600, 170, ba * (1 - p * 0.85))
    warndreieck(c, MITTE + 290, 450, 190, phase(t, T(s, 2.5), 0.4))
    ia = phase(t, T(s, 3.8), 0.5)
    kasten(c, MITTE - 440, 800, 880, 370, ia, ROT)
    for i, sx in enumerate((-70, 70)):  # Kettenglieder
        if ia > 0:
            c.set_source_rgba(*HELL, 0.95 * ia)
            c.set_line_width(22)
            runde_box(c, MITTE + 240 + sx - 80, 1030, 160, 84, 42)
            c.stroke()
    bild = zu_pil(fl)
    kopf(bild, 'DAS RISIKO', t, T(s, 2.2), 250, ROT_PIL)
    passend(bild, (MITTE - 400, 440), L('Betrug'), 520, 84, es.WEISS, 'lm', ba)
    passend(bild, (MITTE - 400, 880), L('Illegale Geschäfte'), 800, 68, es.WEISS, 'lm', ia)
    mono_passend(bild, (MITTE - 400, 1040), L('mögliche Verwicklung'), 480, 30, es.HELLBLAU, 'lm', ia)
    return bild


# ----------------------------------------------------------------- Szene 7: Rat der Notenbank

def szene_07(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    zeilen = (('Bankdaten', 2.4), ('Passwörter', 3.4), ('PIN-Codes', 4.0))
    b, h = 880, 170
    x = MITTE - b / 2
    for i, (_name, st) in enumerate(zeilen):
        a = phase(t, T(s, st), 0.5)
        y = 350 + i * 200
        kasten(c, x, y, b, h, a, WASSER)
        schloss(c, x + 100, y + 30, 84, a)
    la = phase(t, T(s, 7.0), 0.5)
    kasten(c, x, 1010, b, h, la, ROT)
    kreuz(c, x + 100, 1010 + h / 2, 90, phase(t, T(s, 7.7), 0.4))
    bild = zu_pil(fl)
    kopf(bild, 'DIE NOTENBANK EMPFIEHLT', t, T(s, 0.5), 250, GELB_PIL)
    for i, (name, st) in enumerate(zeilen):
        passend(bild, (x + 200, 350 + i * 200 + h / 2), L(name), 640, 68, es.WEISS, 'lm', phase(t, T(s, st), 0.5))
    mono_passend(bild, (MITTE, 960), L('NIE AN UNBEKANNTE GEBEN'), 860, 30, MINT_PIL, 'ma', phase(t, T(s, 4.5), 0.5))
    passend(bild, (x + 200, 1010 + h / 2), L('Verdächtige Links'), 640, 60, es.WEISS, 'lm', la)
    return bild


# ----------------------------------------------------------------- Szene 8: echte Bank fragt nie nach der PIN

def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    ha = phase(t, T(s, 2.4), 0.5)
    hoerer(c, MITTE - 250, 950, 330, ha)
    sa = phase(t, T(s, 3.0), 0.5)
    sprechblase(c, MITTE - 150, 470, 560, 300, sa)
    kreuz(c, MITTE + 130, 620, 330, phase(t, T(s, 3.4), 0.4))
    bild = zu_pil(fl)
    kopf(bild, 'EINE ECHTE BANK FRAGT NIE', t, T(s, 0.5), 250, MINT_PIL)
    text(bild, (MITTE + 130, 620), 'PIN?', es.titel_schrift(150), es.NAVY, 'mm', sa)
    passend(bild, (MITTE, 1180), L('PIN oder Einmal-Passwort'), 900, 60, es.WEISS, 'ma', phase(t, T(s, 3.0), 0.5))
    mono_passend(bild, (MITTE, 1280), L('NIE AM TELEFON'), 860, 34, ROT_PIL, 'ma', phase(t, T(s, 2.1), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 9: Polizei und Telefonnummer

def szene_09(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa = phase(t, T(s, 1.2), 0.5)
    wappen(c, MITTE, 340, 250, pa)
    na = phase(t, T(s, 5.9), 0.5)
    kasten(c, MITTE - 440, 900, 880, 330, na, WASSER)
    bild = zu_pil(fl)
    kopf(bild, 'BEI VERDACHT', t, T(s, 0.5), 250, GELB_PIL)
    passend(bild, (MITTE, 680), L('Sofort zur Polizei'), 900, 76, es.WEISS, 'ma', pa)
    mono_passend(bild, (MITTE, 940), L('NACHFRAGEN BEI DER NOTENBANK'), 800, 30, es.HELLBLAU, 'ma',
                 phase(t, T(s, 3.7), 0.5))
    passend(bild, (MITTE, 1020), TELEFON, 800, 150, MINT_PIL, 'ma', na)
    return bild


# ----------------------------------------------------------------- Szene 10: Schlusskarte

def szene_10(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    schluss = phase(t, T(s, 0.5), 0.6)
    c.set_source_rgba(*GELB, schluss)
    runde_box(c, MITTE - 60, 1180, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    logo = es.logo_weiss(220, round(schluss, 2))
    bild.paste(logo, (MITTE - 110, 560), logo)
    text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=phase(t, T(s, 0.9), 0.6))
    passend(bild, (MITTE, 980), L('Thema: Notenbank warnt vor falschen Banken'), 900, 44, es.HELLBLAU, 'ma',
            phase(t, T(s, 0.9), 0.6), schrift=es.text_schrift)
    text(bild, (MITTE, 1060), L('Stand: 4.12.2026').upper(), es.mono(28, True), GELB_PIL, 'ma', phase(t, T(s, 1.6), 0.6))
    return bild


SZENEN = [
    Szene(1, 'Achtung, falsche Banken auf Mauritius!', '', szene_01),
    Szene(2, 'Die Notenbank warnt vor zwei Namen: Mauritius Unité Bank und One Bank.', 'Défi Media', szene_02),
    Szene(3, 'Sie treten in sozialen Netzwerken als zugelassene Banken auf und bieten Kredite an.', 'Défi Media',
          szene_03),
    Szene(4, 'Beide sind weder zugelassen noch reguliert.', 'Défi Media', szene_04),
    Szene(5, 'Nicht zu verwechseln mit Bank One, einer zugelassenen Bank auf Mauritius.', 'Liste der Banken',
          szene_05, pause_nach=1.2),
    Szene(6, 'Wer sich darauf einlässt, riskiert Betrug und kann in illegale Geschäfte verwickelt werden.',
          'Défi Media', szene_06, pause_nach=1.2),
    Szene(7, 'Die Notenbank empfiehlt: Bankdaten, Passwörter und PIN-Codes nie an Unbekannte geben. Keine verdächtigen '
             'Links anklicken.', 'Défi Media', szene_07),
    Szene(8, 'Eine echte Bank fragt nie am Telefon nach PIN oder Einmal-Passwort.', 'Défi Media, Mai 2026', szene_08,
          pause_nach=1.2),
    Szene(9, 'Bei Verdacht sofort die Polizei informieren. Nachfragen kann man bei der Notenbank unter 202 3800.',
          'Défi Media', szene_09, pause_nach=1.2),
    Szene(10, 'Mehr auf gazet.morisyen.de.', '', szene_10, pause_nach=1.4),
]

TEXTE = {
    'en': {
        1: 'Warning: fake banks in Mauritius!',
        2: 'The central bank is warning against two names: Mauritius Unité Bank and One Bank.',
        3: 'On social media, they pose as licensed banks and offer loans.',
        4: 'Neither is licensed or regulated.',
        5: 'Not to be confused with Bank One, a licensed bank in Mauritius.',
        6: 'Anyone who deals with them risks fraud and could be drawn into illegal transactions.',
        7: 'The central bank advises: never share bank details, passwords or PIN codes with strangers. Do not click '
           'on suspicious links.',
        8: 'A real bank never asks over the phone for your PIN or a one-time password.',
        9: 'If you suspect fraud, tell the police at once. You can check with the central bank on 202 3800.',
        10: 'More at gazet.morisyen.de.',
    },
    'fr': {
        1: 'Attention, fausses banques à Maurice !',
        2: 'La Banque de Maurice met en garde contre deux noms : Mauritius Unité Bank et One Bank.',
        3: 'Sur les réseaux sociaux, elles se présentent comme des banques agréées et proposent des prêts.',
        4: "Aucune des deux n'est agréée ni réglementée.",
        5: 'À ne pas confondre avec Bank One, une banque agréée à Maurice.',
        6: "Traiter avec elles expose à l'escroquerie et à une possible implication dans des transactions illicites.",
        7: 'La Banque de Maurice conseille : ne jamais communiquer ses coordonnées bancaires, mots de passe ou codes '
           'PIN à des inconnus. Ne pas cliquer sur des liens suspects.',
        8: 'Une vraie banque ne demande jamais par téléphone le code PIN ou un mot de passe à usage unique.',
        9: 'En cas de soupçon, alerter immédiatement la police. On peut vérifier auprès de la Banque de Maurice au '
           '202 3800.',
        10: "Plus d'informations sur gazet.morisyen.de.",
    },
}
# Wort-Anker je Szene (deutsches, englisches, französisches Wort); siehe lernvideos/strom.py
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('falsche', 'fake', 'fausses')],
    2: [('zwei', 'two', 'deux'), ('und', 'and', 'et')],
    3: [('zugelassene', 'licensed', 'agréées'), ('Kredite', 'loans.', 'prêts.')],
    4: [('zugelassen', 'licensed', 'agréée'), ('reguliert.', 'regulated.', 'réglementée.')],
    5: [('verwechseln', 'confused', 'confondre'), ('zugelassenen', 'licensed', 'agréée')],
    6: [('Betrug', 'fraud', 'escroquerie'), ('illegale', 'illegal', 'illicites.')],
    7: [('Bankdaten,', 'details,', 'bancaires,'), ('Passwörter', 'passwords', 'passe'), ('Unbekannte', 'strangers.', 'inconnus.'),
        ('Links', 'links.', 'liens')],
    8: [('nie', 'never', 'jamais'), ('Telefon', 'phone', 'téléphone')],
    9: [('Polizei', 'police', 'police.'), ('Notenbank', 'bank', 'Maurice')],
    10: [],
}

UI_EN: dict[str, str] = {
    'Falsche Banken': 'Fake banks', 'auf Mauritius': 'in Mauritius', 'STAND: 4. DEZEMBER 2026': 'AS OF 4 DECEMBER 2026',
    'DIE NOTENBANK WARNT': 'THE CENTRAL BANK WARNS', 'vor zwei Namen': 'against two names',
    'IN SOZIALEN NETZWERKEN': 'ON SOCIAL MEDIA', '„Bank“': '“Bank”', 'angeblich zugelassen': 'supposedly licensed',
    'Kredit-Angebot': 'Loan offer', 'WEDER ZUGELASSEN NOCH REGULIERT': 'NEITHER LICENSED NOR REGULATED',
    'Keine Lizenz': 'No licence', 'KEINE LIZENZ': 'NO LICENCE', 'NICHT VERWECHSELN': 'DO NOT CONFUSE',
    'ZUGELASSENE BANK': 'LICENSED BANK', 'DAS RISIKO': 'THE RISK', 'Betrug': 'Fraud',
    'Illegale Geschäfte': 'Illegal transactions', 'mögliche Verwicklung': 'possible involvement',
    'DIE NOTENBANK EMPFIEHLT': 'THE CENTRAL BANK ADVISES', 'Bankdaten': 'Bank details', 'Passwörter': 'Passwords',
    'PIN-Codes': 'PIN codes', 'NIE AN UNBEKANNTE GEBEN': 'NEVER SHARE WITH STRANGERS',
    'Verdächtige Links': 'Suspicious links', 'EINE ECHTE BANK FRAGT NIE': 'A REAL BANK NEVER ASKS',
    'PIN oder Einmal-Passwort': 'PIN or one-time password', 'NIE AM TELEFON': 'NEVER OVER THE PHONE',
    'BEI VERDACHT': 'IF YOU SUSPECT FRAUD', 'Sofort zur Polizei': 'Tell the police at once',
    'NACHFRAGEN BEI DER NOTENBANK': 'CHECK WITH THE CENTRAL BANK',
    'Thema: Notenbank warnt vor falschen Banken': 'Topic: central bank warns against fake banks',
    'Stand: 4.12.2026': 'As of 4 Dec 2026', 'Liste der Banken': 'List of banks',
    'Défi Media, Mai 2026': 'Défi Media, May 2026',
}
UI_FR: dict[str, str] = {
    'Falsche Banken': 'Fausses banques', 'auf Mauritius': 'à Maurice',
    'STAND: 4. DEZEMBER 2026': 'SITUATION AU 4 DÉCEMBRE 2026',
    'DIE NOTENBANK WARNT': 'LA BANQUE DE MAURICE ALERTE', 'vor zwei Namen': 'contre deux noms',
    'IN SOZIALEN NETZWERKEN': 'SUR LES RÉSEAUX SOCIAUX', '„Bank“': '« Banque »',
    'angeblich zugelassen': 'prétendument agréée', 'Kredit-Angebot': 'Offre de prêt',
    'WEDER ZUGELASSEN NOCH REGULIERT': 'NI AGRÉÉES NI RÉGLEMENTÉES', 'Keine Lizenz': 'Sans agrément',
    'KEINE LIZENZ': 'SANS AGRÉMENT', 'NICHT VERWECHSELN': 'À NE PAS CONFONDRE',
    'ZUGELASSENE BANK': 'BANQUE AGRÉÉE', 'DAS RISIKO': 'LE RISQUE', 'Betrug': 'Escroquerie',
    'Illegale Geschäfte': 'Transactions illicites', 'mögliche Verwicklung': 'implication possible',
    'DIE NOTENBANK EMPFIEHLT': 'LA BANQUE DE MAURICE CONSEILLE', 'Bankdaten': 'Coordonnées bancaires',
    'Passwörter': 'Mots de passe', 'PIN-Codes': 'Codes PIN', 'NIE AN UNBEKANNTE GEBEN': 'JAMAIS À DES INCONNUS',
    'Verdächtige Links': 'Liens suspects', 'EINE ECHTE BANK FRAGT NIE': 'UNE VRAIE BANQUE NE DEMANDE JAMAIS',
    'PIN oder Einmal-Passwort': 'Code PIN ou mot de passe unique', 'NIE AM TELEFON': 'JAMAIS PAR TÉLÉPHONE',
    'BEI VERDACHT': 'EN CAS DE SOUPÇON', 'Sofort zur Polizei': 'Alerter la police',
    'NACHFRAGEN BEI DER NOTENBANK': 'VÉRIFIER AUPRÈS DE LA BANQUE DE MAURICE',
    'Thema: Notenbank warnt vor falschen Banken': 'Sujet : la BoM alerte contre de fausses banques',
    'Stand: 4.12.2026': 'Situation au 4.12.2026', 'Liste der Banken': 'Liste des banques',
    'Défi Media, Mai 2026': 'Défi Media, mai 2026',
}
UI: dict[str, dict[str, str]] = {'en': UI_EN, 'fr': UI_FR}


def _verschoben(f, dy: int = 110):
    """Szeneninhalt etwas nach unten schieben: im oberen Drittel liegt die Kopfzeile, unten die Bedienknöpfe von YouTube."""
    def zeichne(t: float, s: Szene) -> Image.Image:
        bild = f(t, s)
        fl, _c = leinwand()
        grund = zu_pil(fl)
        grund.paste(bild.crop((0, 0, bild.width, bild.height - dy)), (0, dy))
        return grund
    return zeichne


for _sz in SZENEN:
    _sz.zeichne = _verschoben(_sz.zeichne)


QUELLEN = [
    ('Défi Media – Warnung der Bank of Mauritius vom 4.12.2026',
     'https://defimedia.info/faux-prets-fausses-banques-la-banque-de-maurice-sonne-lalerte-contre-mauritius-unite-bank-et-one'),
    ('Défi Media – Warnung vor gefälschten Nachrichten, 13.5.2026',
     'https://defimedia.info/scam-alert-la-banque-de-maurice-met-en-garde-contre-de-faux-e-mails-et-messages-frauduleux'),
    ('Défi Media – Interview mit dem Sprecher der Notenbank, 21.5.2026',
     'https://defimedia.info/feycal-caunhye-les-fraudeurs-exploitent-lia-et-des-techniques-tres-sophistiquees'),
    ('Liste der Banken auf Mauritius (nach der Liste der Bank of Mauritius)',
     'https://en.wikipedia.org/wiki/List_of_banks_in_Mauritius'),
]


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: Bankgebäude mit rotem Warndreieck."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    verlauf = cairo.LinearGradient(0, 0, 0, hoehe)
    verlauf.add_color_stop_rgb(0, *lv.hex_rgb(es.NAVY))
    verlauf.add_color_stop_rgb(1, *lv.hex_rgb(es.NAVY_TIEF))
    c.set_source(verlauf)
    c.paint()
    bank(c, breite / 2, hoehe * 0.10, breite * 0.62, 1.0)
    warndreieck(c, breite / 2, hoehe * 0.22, breite * 0.34, 1.0)
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Falsche', 'Banken auf', 'Mauritius'], 'zahl': '2',
           'zahl_text': 'Namen ohne Lizenz', 'stand': 'STAND: DEZ. 2026', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Fake banks', 'in Mauritius'], 'zahl': '2',
           'zahl_text': 'names without a licence', 'stand': 'AS OF DEC 2026', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Fausses', 'banques', 'à Maurice'], 'zahl': '2',
           'zahl_text': 'noms sans agrément', 'stand': 'SITUATION : DÉC. 2026', 'foto': ''},
}

YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Falsche Banken auf Mauritius #Shorts | Gazet Morisyen erklärt',
        'text': ('Die Bank of Mauritius warnt vor zwei Namen, die in sozialen Netzwerken als zugelassene Banken '
                 'auftreten und Kredite anbieten: „MAURITIUS UNITÉ BANK“ und „ONE BANK“. Beide sind laut Notenbank '
                 'weder zugelassen noch reguliert. Was sie rät und wo man nachfragen kann.\n\n'
                 f'Stand: 4. Dezember 2026. Die Meldung mit Quellen:\n{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Bank of Mauritius', 'Betrug', 'Banken', 'Kredit', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Fake banks in Mauritius #Shorts | Gazet Morisyen explains',
        'text': ('The Bank of Mauritius warns against two names posing on social media as licensed banks and '
                 'offering loans: “MAURITIUS UNITÉ BANK” and “ONE BANK”. According to the central bank, neither is '
                 'licensed or regulated. What it advises and where to check.\n\n'
                 f'As of 4 December 2026. The report with sources:\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'Bank of Mauritius', 'scam', 'banks', 'loans', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Fausses banques à Maurice #Shorts | Gazet Morisyen explique',
        'text': ('La Banque de Maurice met en garde contre deux noms qui se présentent sur les réseaux sociaux comme '
                 'des banques agréées et proposent des prêts : « MAURITIUS UNITÉ BANK » et « ONE BANK ». Selon la '
                 "Banque de Maurice, aucune des deux n'est agréée ni réglementée. Ses conseils et où vérifier.\n\n"
                 f'Situation au 4 décembre 2026. La dépêche avec ses sources :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'Banque de Maurice', 'arnaque', 'banques', 'prêts', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
