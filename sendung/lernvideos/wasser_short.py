"""
Short „Trotz Regen: Die Reservoirs sinken weiter“ (Dossier Wasserversorgung, Stand 4.12.2026), Hochformat 1080 × 1920,
rund eine Minute. Grundlage sind allein Angaben aus dem Dossier (Chronik-Einträge vom 27.11., 4.12. und 5.12.2026).
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import HELL, L, ROT, Szene, T, WASSER, leinwand, phase, runde_box, text, zahl_de, zu_pil
from lernvideos.strom import GELB, GELB_PIL, MINT_PIL, ROT_PIL, haken, kasten, passend

STAMM = 'lernvideo-wasser-short'
STAND_DATUM = dt.date(2026, 12, 4)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/wasserversorgung#kurz'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe

# Einsatzzeiten der Grafiken je Szene (Sekunden ab Szenenbeginn, an der deutschen Tonspur); lernvideo.T bildet sie über
# ANKER auf EN/FR ab.
CUES: dict[int, list[float]] = {
    1: [0.5, 1.0, 2.5, 3.0],
    2: [0.8, 2.5, 3.9, 7.2, 8.7],
    3: [3.3, 1.2, 2.0],
    4: [0.9, 1.4, 2.6, 4.8, 7.3, 6.0],
    5: [0.5, 0.9, 2.6],
    6: [2.3, 1.0, 5.1, 6.7],
    7: [0.5, 1.3, 3.0, 4.4],
    8: [0.7, 1.6, 3.8, 4.8],
    9: [0.5, 1.1, 1.6],
}


def Z(s: Szene, i: int) -> float:
    return T(s, CUES[s.nr][i])


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    return zu_pil(fl)


def pzt(wert: float) -> str:
    """Prozentangabe mit einer Nachkommastelle im Format der Fassung."""
    zahl = zahl_de(wert, 1)
    return f'{zahl}%' if lv.SPRACHE == 'en' else f'{zahl} %'


def mono_passend(bild, xy, inhalt, breite, groesse, farbe, anker='ma', a=1.0):
    passend(bild, xy, inhalt, breite, groesse, farbe, anker, a, schrift=lambda g: es.mono(g, True))


def kopf(bild: Image.Image, inhalt: str, t: float, start: float, y: int = 250, farbe=es.HELLBLAU) -> None:
    mono_passend(bild, (MITTE, y), L(inhalt), 860, 34, farbe, 'ma', phase(t, start, 0.5))


# ----------------------------------------------------------------- Zeichenhilfen

def regen(c: cairo.Context, x: float, y: float, t: float, a: float, breite: float = 240, tiefe: float = 260) -> None:
    """Fallende Tropfen unter einer Wolke; x = Mitte, y = Oberkante."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*WASSER, 0.9 * a)
    for i in range(7):
        xx = x - breite / 2 + i * breite / 6
        yy = y + ((t * 220 + i * 67) % tiefe)
        lv.tropfen(c, xx, yy, 11)
        c.fill()
    c.restore()


def pfeil_hoch(c: cairo.Context, x: float, y: float, g: float, a: float, hoch: bool = True, farbe=WASSER) -> None:
    if a <= 0:
        return
    r = 1 if hoch else -1
    c.save()
    c.set_source_rgba(*farbe, a)
    c.set_line_width(g * 0.18)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x, y + r * g * 0.5)
    c.line_to(x, y - r * g * 0.5)
    c.move_to(x - g * 0.32, y - r * g * 0.16)
    c.line_to(x, y - r * g * 0.5)
    c.line_to(x + g * 0.32, y - r * g * 0.16)
    c.stroke()
    c.restore()


def bohrturm(c: cairo.Context, x: float, y: float, g: float, a: float, t: float = 0.0) -> None:
    """Bohrung mit Pumpe: Gestell, Rohr in den Boden, Wasser am Auslauf; x = Mitte, y = Boden, g = Höhe."""
    if a <= 0:
        return
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*HELL, 0.95 * a)
    c.set_line_width(g * 0.05)
    c.move_to(x - g * 0.28, y)
    c.line_to(x, y - g)
    c.line_to(x + g * 0.28, y)
    c.stroke()
    for k in (0.3, 0.6):
        c.move_to(x - g * 0.28 * (1 - k), y - g * k)
        c.line_to(x + g * 0.28 * (1 - k), y - g * k)
        c.stroke()
    c.set_line_width(g * 0.07)
    c.move_to(x, y - g * 0.9)
    c.line_to(x, y + g * 0.45)
    c.stroke()
    c.move_to(x - g * 0.6, y)
    c.line_to(x + g * 0.6, y)
    c.stroke()
    c.set_source_rgba(*WASSER, 0.9 * a)
    for i in range(3):
        lv.tropfen(c, x + g * 0.42, y - g * 0.36 + ((t * 120 + i * 40) % (g * 0.34)), g * 0.045)
        c.fill()
    c.set_source_rgba(*WASSER, 0.5 * a)
    runde_box(c, x - g * 0.5, y + g * 0.45, g, g * 0.16, g * 0.08)
    c.fill()
    c.restore()


def hahn(c: cairo.Context, x: float, y: float, g: float, a: float, t: float = 0.0) -> None:
    """Wasserhahn mit Tropfen; x, y = Mitte, g = Breite."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*HELL, 0.95 * a)
    c.set_line_width(g * 0.16)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - g * 0.5, y)
    c.line_to(x + g * 0.2, y)
    c.arc(x + g * 0.2, y + g * 0.2, g * 0.2, -math.pi / 2, 0)
    c.line_to(x + g * 0.4, y + g * 0.34)
    c.stroke()
    c.set_line_width(g * 0.10)
    c.move_to(x - g * 0.1, y - g * 0.08)
    c.line_to(x - g * 0.1, y - g * 0.3)
    c.move_to(x - g * 0.28, y - g * 0.3)
    c.line_to(x + g * 0.08, y - g * 0.3)
    c.stroke()
    c.set_source_rgba(*WASSER, a)
    lv.tropfen(c, x + g * 0.4, y + g * 0.62 + (t * 60) % (g * 0.3), g * 0.07)
    c.fill()
    c.restore()


def lupe(c: cairo.Context, x: float, y: float, g: float, a: float) -> None:
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*GELB, a)
    c.set_line_width(g * 0.12)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(x, y, g * 0.34, 0, 2 * math.pi)
    c.stroke()
    c.move_to(x + g * 0.26, y + g * 0.26)
    c.line_to(x + g * 0.56, y + g * 0.56)
    c.stroke()
    c.restore()


# ----------------------------------------------------------------- Szene 1: Titel

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, Z(s, 0), 0.5)
    lv.wolke(c, MITTE, 330, a)
    regen(c, MITTE, 420, t, phase(t, Z(s, 1), 0.5))
    sink = phase(t, Z(s, 2), 2.5)
    lv.behaelter(c, MITTE - 230, 700, 460, 300, 0.62 - 0.19 * sink, a)
    pfeil_hoch(c, MITTE + 320, 850, 130, phase(t, Z(s, 2), 0.5), hoch=False, farbe=ROT)
    bild = zu_pil(fl)
    passend(bild, (MITTE, 1090), L('Trotz Regen:'), 900, 84, es.WEISS, 'ma', phase(t, Z(s, 2), 0.5))
    passend(bild, (MITTE, 1200), L('Die Reservoirs'), 900, 104, ROT_PIL, 'ma', phase(t, Z(s, 3), 0.5))
    passend(bild, (MITTE, 1320), L('sinken weiter'), 900, 104, ROT_PIL, 'ma', phase(t, Z(s, 3), 0.5))
    mono_passend(bild, (MITTE, 1470), L('STAND: 4. DEZEMBER 2026'), 860, 30, es.HELLBLAU, 'ma', phase(t, Z(s, 3), 0.5))
    return bild


# ----------------------------------------------------------------- Szenen 2 und 3: Füllstand und Vorjahr

BX0, BX1, BY, BB, BH = 130, 590, 420, 320, 620  # zwei Behälter (2026 links, 2025 rechts)


def zwei_behaelter(c: cairo.Context, t: float, a26: float, a25: float, luecke: float = 0.0) -> None:
    lv.behaelter(c, BX0, BY, BB, BH, 0.429 * a26, min(1.0, a26 * 3 + 0.01) if a26 > 0 else 0)
    lv.behaelter(c, BX1, BY, BB, BH, 0.668 * a25, min(1.0, a25 * 3 + 0.01) if a25 > 0 else 0)
    if luecke > 0:  # Fehlmenge im linken Behälter rot markieren
        y0, y1 = BY + BH * (1 - 0.668), BY + BH * (1 - 0.429)
        c.set_source_rgba(*ROT, 0.55 * luecke)
        c.rectangle(BX0 + 4, y0, BB - 8, (y1 - y0))
        c.fill()
        c.set_source_rgba(*ROT, luecke)
        c.set_line_width(5)
        c.set_dash([14, 10])
        c.move_to(BX0, y0)
        c.line_to(BX1 + BB, y0)
        c.stroke()
        c.set_dash([])


def behaelter_texte(bild: Image.Image, a26: float, a25: float, jahr26: float | None = None) -> None:
    text(bild, (BX0 + BB / 2, BY + BH + 30), '2026', es.mono(40, True), es.WEISS, 'ma', a26 if jahr26 is None else jahr26)
    text(bild, (BX1 + BB / 2, BY + BH + 30), '2025', es.mono(40, True), es.HELLBLAU, 'ma', a25)
    passend(bild, (BX0 + BB / 2, BY + BH * (1 - 0.429) - 100), pzt(42.9), BB - 20, 76, ROT_PIL, 'ma', a26)
    passend(bild, (BX1 + BB / 2, BY + BH * (1 - 0.668) - 100), pzt(66.8), BB - 20, 76, es.WEISS, 'ma', a25)


def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a26, a25 = phase(t, Z(s, 2), 1.2), phase(t, Z(s, 4), 1.2)
    zwei_behaelter(c, t, a26, a25)
    bild = zu_pil(fl)
    kopf(bild, 'SIEBEN GROSSE RESERVOIRS', t, Z(s, 1), 250)
    mono_passend(bild, (MITTE, 320), L('FÜLLSTAND AM 4. DEZEMBER'), 860, 30, GELB_PIL, 'ma', phase(t, Z(s, 0), 0.5))
    behaelter_texte(bild, phase(t, Z(s, 2) + 0.6, 0.5), phase(t, Z(s, 4) + 0.6, 0.5))
    if a25 > 0:
        mono_passend(bild, (BX1 + BB / 2, BY + BH + 90), L('EIN JAHR ZUVOR'), BB + 60, 26, es.HELLBLAU, 'ma',
                     phase(t, Z(s, 3), 0.5))
    return bild


def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    lu = phase(t, Z(s, 1), 0.7)
    zwei_behaelter(c, t, 1.0, 1.0, lu)
    bild = zu_pil(fl)
    kopf(bild, 'WENIGER ALS VOR EINEM JAHR', t, Z(s, 0), 250, ROT_PIL)
    behaelter_texte(bild, 1.0 - lu, 1.0, jahr26=1.0)
    passend(bild, (MITTE, 1180), L('− 22 Mio. m³'), 900, 120, ROT_PIL, 'ma', phase(t, Z(s, 1), 0.5))
    mono_passend(bild, (MITTE, 1330), L('RUND 22 MILLIONEN KUBIKMETER'), 860, 30, es.HELLBLAU, 'ma',
                 phase(t, Z(s, 2), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 4: die niedrigsten Stauseen

def szene_04(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, b = 100, 880
    zeilen = (('La Ferme', 27.3, 1, 2, 450), ('Mare-aux-Vacoas', 30.6, 3, 4, 860))
    ps = []
    for _name, wert, cue_n, cue_w, y in zeilen:
        pn, pw = phase(t, Z(s, cue_n), 0.5), phase(t, Z(s, cue_w), 0.9)
        ps.append((pn, pw))
        if pn > 0:
            c.set_source_rgba(1, 1, 1, 0.12 * pn)
            runde_box(c, x0, y, b, 110, 16)
            c.fill()
        if pw > 0:
            c.set_source_rgba(*ROT, 0.95)
            runde_box(c, x0, y, b * wert / 100 * pw + 0.01, 110, 16)
            c.fill()
    bild = zu_pil(fl)
    kopf(bild, 'AM NIEDRIGSTEN', t, Z(s, 0), 250, ROT_PIL)
    for (name, wert, _a, _b, y), (pn, pw) in zip(zeilen, ps):
        passend(bild, (x0, y - 20), name, 600, 64, es.WEISS, 'ld', pn)
        passend(bild, (x0 + b, y - 20), pzt(wert), 300, 64, ROT_PIL, 'rd', min(1, pw * 2))
    mono_passend(bild, (x0, 1010), L('DAS GRÖSSTE RESERVOIR'), 700, 28, es.HELLBLAU, 'la', phase(t, Z(s, 5), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 5: nur zwei gestiegen

def szene_05(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, Z(s, 0), 0.5)
    lage = [(170 + (i % 4) * 235 + (117 if i >= 4 else 0), 430 + (i // 4) * 420) for i in range(7)]
    art = ['hoch', 'hoch', 'gleich', 'tief', 'tief', 'tief', 'tief']
    ph, pr = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5)
    for (x, y), ar in zip(lage, art):
        lv.behaelter(c, x - 80, y, 160, 220, 0.45, a, WASSER if ar == 'hoch' else HELL)
        if ar == 'hoch':
            pfeil_hoch(c, x, y + 300, 90, ph)
        elif ar == 'tief':
            pfeil_hoch(c, x, y + 300, 90, pr, hoch=False, farbe=ROT)
        elif pr > 0:
            c.set_source_rgba(*HELL, pr)
            c.set_line_width(16)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(x - 36, y + 300)
            c.line_to(x + 36, y + 300)
            c.stroke()
    bild = zu_pil(fl)
    kopf(bild, 'NACH DEM REGEN', t, Z(s, 0), 250)
    passend(bild, (MITTE, 1280), L('Nur 2 von 7 gestiegen'), 900, 80, MINT_PIL, 'ma', ph)
    return bild


# ----------------------------------------------------------------- Szene 6: keine neuen Einschränkungen, Beobachtung

def szene_06(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa, pb = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5)
    kasten(c, 100, 360, 880, 420, pa, WASSER)
    hahn(c, 260, 520, 200, pa, t)
    haken(c, 250, 700, 60, phase(t, Z(s, 1) + 0.5, 0.4))
    kasten(c, 100, 860, 880, 380, pb, GELB)
    lv.behaelter(c, 180, 950, 180, 220, 0.306, pb)
    lupe(c, 290, 1050, 190, phase(t, Z(s, 3), 0.5))
    bild = zu_pil(fl)
    kopf(bild, 'WASSERBEHÖRDE CWA', t, Z(s, 0), 250)
    passend(bild, (430, 480), L('Vorerst keine'), 520, 60, es.WEISS, 'lm', pa)
    passend(bild, (430, 560), L('neuen'), 520, 60, es.WEISS, 'lm', pa)
    passend(bild, (430, 640), L('Einschränkungen'), 520, 60, es.WEISS, 'lm', pa)
    passend(bild, (430, 1000), 'Mare-aux-Vacoas', 520, 56, GELB_PIL, 'lm', pb)
    passend(bild, (430, 1080), L('unter besonderer'), 520, 44, es.WEISS, 'lm', pb, schrift=es.text_schrift)
    passend(bild, (430, 1140), L('Beobachtung'), 520, 44, es.WEISS, 'lm', pb, schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 7: Bohrungen

def szene_07(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, Z(s, 1), 0.6)
    bohrturm(c, 300, 820, 380, a, t)
    pz_, pd = phase(t, Z(s, 2), 0.5), phase(t, Z(s, 3), 0.5)
    kasten(c, 100, 1110, 880, 260, pd, GELB)
    bild = zu_pil(fl)
    kopf(bild, 'BOHRUNGEN SOLLEN HELFEN', t, Z(s, 0), 250)
    passend(bild, (750, 560), L('rund 10'), 420, 130, MINT_PIL, 'ma', pz_)
    mono_passend(bild, (750, 720), L('IN BETRIEB'), 420, 34, es.HELLBLAU, 'ma', pz_)
    passend(bild, (160, 1200), L('+ 3 weitere'), 520, 80, GELB_PIL, 'lm', pd)
    passend(bild, (160, 1300), L('bis zum 22. Dezember'), 760, 44, es.WEISS, 'lm', pd, schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 8: der Regen entscheidet

def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, Z(s, 1), 0.5)
    lv.wolke(c, MITTE, 400, a)
    regen(c, MITTE, 490, t, a, tiefe=150)
    pk = phase(t, Z(s, 2), 1.2)
    xm, ym, r = MITTE, 950, 210
    if phase(t, Z(s, 2), 0.3) > 0:
        c.set_source_rgba(1, 1, 1, 0.14)
        c.arc(xm, ym, r, 0, 2 * math.pi)
        c.fill()
        c.set_source_rgba(*WASSER, 0.95)
        c.move_to(xm, ym)
        c.arc(xm, ym, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 2 / 3 * pk)
        c.close_path()
        c.fill()
    bild = zu_pil(fl)
    kopf(bild, 'DER REGEN ENTSCHEIDET', t, Z(s, 0), 250, GELB_PIL)
    passend(bild, (MITTE, 1210), L('Fast zwei Drittel'), 900, 80, MINT_PIL, 'ma', phase(t, Z(s, 2), 0.5))
    passend(bild, (MITTE, 1320), L('des Jahresregens fallen im Sommer'), 900, 44, es.WEISS, 'ma', phase(t, Z(s, 3), 0.5),
            schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 9: Schlusskarte

def szene_09(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    schluss = phase(t, Z(s, 0), 0.6)
    c.set_source_rgba(*GELB, schluss)
    runde_box(c, MITTE - 60, 1180, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    logo = es.logo_weiss(220, round(schluss, 2))
    bild.paste(logo, (MITTE - 110, 560), logo)
    text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=phase(t, Z(s, 1), 0.6))
    passend(bild, (MITTE, 980), L('Dossier Wasserversorgung'), 900, 44, es.HELLBLAU, 'ma', phase(t, Z(s, 1), 0.6),
            schrift=es.text_schrift)
    text(bild, (MITTE, 1060), L('Stand: 4.12.2026').upper(), es.mono(28, True), GELB_PIL, 'ma', phase(t, Z(s, 2), 0.6))
    return bild


SZENEN = [
    Szene(1, 'Es hat geregnet. Trotzdem sinken die Reservoirs von Mauritius weiter.', '', szene_01),
    Szene(2, 'Am 4. Dezember waren die sieben großen Reservoirs zu 42,9 Prozent gefüllt. Ein Jahr zuvor waren es 66,8 '
             'Prozent.', 'Défi Media', szene_02),
    Szene(3, 'Das sind rund 22 Millionen Kubikmeter Wasser weniger als vor einem Jahr.', 'Défi Media', szene_03,
          pause_nach=1.2),
    Szene(4, 'Am niedrigsten stehen La Ferme mit 27,3 Prozent und Mare-aux-Vacoas, das größte Reservoir, mit 30,6 '
             'Prozent.', 'Défi Media', szene_04),
    Szene(5, 'Nur zwei der sieben Reservoirs sind nach dem Regen leicht gestiegen.', 'Défi Media', szene_05,
          pause_nach=1.2),
    Szene(6, 'Neue Einschränkungen plant die Wasserbehörde CWA vorerst nicht. Mare-aux-Vacoas steht aber unter '
             'besonderer Beobachtung.', 'Défi Media', szene_06),
    Szene(7, 'Helfen sollen Bohrungen. Rund zehn sind in Betrieb, drei weitere sollen bis zum 22. Dezember folgen.',
          'Défi Media, Le Mauricien', szene_07, pause_nach=1.2),
    Szene(8, 'Entscheidend ist der Regen der nächsten Wochen. Fast zwei Drittel des Jahresregens fallen im Sommer.',
          'Défi Media', szene_08, pause_nach=1.2),
    Szene(9, 'Mehr im Dossier auf gazet.morisyen.de.', '', szene_09, pause_nach=1.4),
]

TEXTE = {
    'en': {
        1: 'It has rained. Yet the reservoirs of Mauritius keep falling.',
        2: 'On 4 December, the seven main reservoirs were 42.9 per cent full. A year earlier, it was 66.8 per cent.',
        3: 'That is around 22 million cubic metres of water less than a year ago.',
        4: 'Lowest of all: La Ferme at 27.3 per cent, and Mare-aux-Vacoas, the largest reservoir, at 30.6 per cent.',
        5: 'Only two of the seven reservoirs have risen slightly after the rain.',
        6: 'The water authority CWA is not planning new restrictions for now. But Mare-aux-Vacoas is under close '
           'watch.',
        7: 'New boreholes are meant to help. About ten are in service, and three more will follow by 22 December.',
        8: 'What matters now is the rainfall of the coming weeks. Nearly two thirds of the annual rainfall comes in '
           'summer.',
        9: 'More in our explainer at gazet.morisyen.de.',
    },
    'fr': {
        1: 'Il a plu. Pourtant, les réservoirs de Maurice continuent de baisser.',
        2: 'Le 4 décembre, les sept principaux réservoirs étaient remplis à 42,9 pour cent. Un an plus tôt, ils '
           "l'étaient à 66,8 pour cent.",
        3: "C'est environ 22 millions de mètres cubes d'eau de moins qu'il y a un an.",
        4: 'Les plus bas sont La Ferme, à 27,3 pour cent, et Mare-aux-Vacoas, le plus grand réservoir, à 30,6 pour '
           'cent.',
        5: 'Seuls deux des sept réservoirs ont légèrement monté après la pluie.',
        6: "La CWA, l'autorité de l'eau, ne prévoit pas de nouvelles restrictions pour le moment. Mais "
           'Mare-aux-Vacoas reste sous haute surveillance.',
        7: "Des forages doivent aider. Une dizaine sont en service, et trois autres doivent suivre d'ici le 22 "
           'décembre.',
        8: 'Tout dépend de la pluie des prochaines semaines. Près des deux tiers des pluies annuelles tombent en été.',
        9: "Plus d'informations dans notre dossier sur gazet.morisyen.de.",
    },
}
# Wort-Anker je Szene (deutsches, englisches, französisches Wort); siehe lernvideos/strom.py
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('sinken', 'keep', 'continuent')],
    2: [('Reservoirs', 'reservoirs', 'réservoirs')],
    3: [('Millionen', 'million', 'millions')],
    5: [('sieben', 'seven', 'sept')],
    7: [('Rund', 'About', 'dizaine'), ('drei', 'three', 'trois')],
    8: [('Drittel', 'thirds', 'tiers')],
}

UI_EN: dict[str, str] = {
    'Trotz Regen:': 'Despite the rain:', 'Die Reservoirs': 'the reservoirs', 'sinken weiter': 'keep falling',
    'STAND: 4. DEZEMBER 2026': 'AS OF 4 DECEMBER 2026', 'SIEBEN GROSSE RESERVOIRS': 'SEVEN MAIN RESERVOIRS',
    'FÜLLSTAND AM 4. DEZEMBER': 'FILL LEVEL ON 4 DECEMBER', 'EIN JAHR ZUVOR': 'A YEAR EARLIER',
    'WENIGER ALS VOR EINEM JAHR': 'LESS THAN A YEAR AGO', '− 22 Mio. m³': '− 22 million m³',
    'RUND 22 MILLIONEN KUBIKMETER': 'AROUND 22 MILLION CUBIC METRES', 'AM NIEDRIGSTEN': 'THE LOWEST',
    'DAS GRÖSSTE RESERVOIR': 'THE LARGEST RESERVOIR', 'NACH DEM REGEN': 'AFTER THE RAIN',
    'Nur 2 von 7 gestiegen': 'Only 2 of 7 have risen', 'WASSERBEHÖRDE CWA': 'WATER AUTHORITY CWA',
    'Vorerst keine': 'For now, no', 'neuen': 'new', 'Einschränkungen': 'restrictions',
    'unter besonderer': 'under close', 'Beobachtung': 'watch', 'BOHRUNGEN SOLLEN HELFEN': 'BOREHOLES ARE MEANT TO HELP',
    'rund 10': 'about 10', 'IN BETRIEB': 'IN SERVICE', '+ 3 weitere': '+ 3 more',
    'bis zum 22. Dezember': 'by 22 December', 'DER REGEN ENTSCHEIDET': 'THE RAIN WILL DECIDE',
    'Fast zwei Drittel': 'Nearly two thirds', 'des Jahresregens fallen im Sommer': 'of annual rainfall comes in summer',
    'Dossier Wasserversorgung': 'Explainer: water supply', 'Stand: 4.12.2026': 'As of 4 Dec 2026',
}
UI_FR: dict[str, str] = {
    'Trotz Regen:': 'Malgré la pluie :', 'Die Reservoirs': 'les réservoirs', 'sinken weiter': 'baissent encore',
    'STAND: 4. DEZEMBER 2026': 'SITUATION AU 4 DÉCEMBRE 2026', 'SIEBEN GROSSE RESERVOIRS': 'SEPT PRINCIPAUX RÉSERVOIRS',
    'FÜLLSTAND AM 4. DEZEMBER': 'TAUX DE REMPLISSAGE AU 4 DÉCEMBRE', 'EIN JAHR ZUVOR': 'UN AN PLUS TÔT',
    'WENIGER ALS VOR EINEM JAHR': "MOINS QU'IL Y A UN AN", '− 22 Mio. m³': '− 22 millions de m³',
    'RUND 22 MILLIONEN KUBIKMETER': 'ENVIRON 22 MILLIONS DE MÈTRES CUBES', 'AM NIEDRIGSTEN': 'LES PLUS BAS',
    'DAS GRÖSSTE RESERVOIR': 'LE PLUS GRAND RÉSERVOIR', 'NACH DEM REGEN': 'APRÈS LA PLUIE',
    'Nur 2 von 7 gestiegen': 'Seuls 2 sur 7 ont monté', 'WASSERBEHÖRDE CWA': "CWA, AUTORITÉ DE L'EAU",
    'Vorerst keine': 'Pour le moment,', 'neuen': 'pas de nouvelles', 'Einschränkungen': 'restrictions',
    'unter besonderer': 'sous haute', 'Beobachtung': 'surveillance', 'BOHRUNGEN SOLLEN HELFEN': 'DES FORAGES EN RENFORT',
    'rund 10': 'une dizaine', 'IN BETRIEB': 'EN SERVICE', '+ 3 weitere': '+ 3 autres',
    'bis zum 22. Dezember': "d'ici le 22 décembre", 'DER REGEN ENTSCHEIDET': 'TOUT DÉPEND DE LA PLUIE',
    'Fast zwei Drittel': 'Près des deux tiers', 'des Jahresregens fallen im Sommer': 'des pluies annuelles tombent en été',
    'Dossier Wasserversorgung': "Dossier : l'approvisionnement en eau", 'Stand: 4.12.2026': 'Situation au 4.12.2026',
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
    ('Défi Media – Reservoirs trotz Regen ohne Erholung (5.12.2026, Zahlen der Water Resources Commission)',
     'https://defimedia.info/eau-point-de-repit-pour-nos-reservoirs-malgre-les-recentes-pluies'),
    ('Le Mauricien – fünf Bohrungen im Dezember',
     'https://www.lemauricien.com/actualites/crise-de-leau-cinq-forages-pour-renforcer-lapprovisionnement-en-decembre/724899/'),
    ('Défi Media – Wetterdienst zu den Sommerregen (27.11.2026)',
     'https://defimedia.info/crise-de-leau-le-repit-depend-des-pluies-de-decembre'),
]


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: Regenwolke über einem Behälter mit niedrigem Pegel und rotem Pfeil nach unten."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    verlauf = cairo.LinearGradient(0, 0, 0, hoehe)
    verlauf.add_color_stop_rgb(0, *lv.hex_rgb(es.NAVY))
    verlauf.add_color_stop_rgb(1, *lv.hex_rgb(es.NAVY_TIEF))
    c.set_source(verlauf)
    c.paint()
    xm = breite / 2 - 40
    lv.wolke(c, xm, hoehe * 0.16, 1.0)
    regen(c, xm, hoehe * 0.27, 0.4, 1.0, tiefe=hoehe * 0.12)
    lv.behaelter(c, xm - 230, hoehe * 0.46, 460, hoehe * 0.42, 0.43, 1.0)
    pfeil_hoch(c, xm + 330, hoehe * 0.67, 150, 1.0, hoch=False, farbe=ROT)
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Trotz Regen:', 'Reservoirs', 'sinken weiter'],
           'zahl': '42,9 %', 'zahl_text': 'gefüllt am 4. Dezember', 'stand': 'STAND: DEZ. 2026', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Despite rain,', 'reservoirs', 'keep falling'],
           'zahl': '42.9%', 'zahl_text': 'full on 4 December', 'stand': 'AS OF DEC 2026', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Malgré la pluie,', 'les réservoirs', 'baissent'],
           'zahl': '42,9 %', 'zahl_text': 'remplis au 4 décembre', 'stand': 'SITUATION : DÉC. 2026', 'foto': ''},
}

YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Trotz Regen: Die Reservoirs sinken weiter #Shorts | Gazet Morisyen erklärt',
        'text': ('Trotz Regen sinken die Reservoirs von Mauritius weiter: Am 4. Dezember 2026 waren die sieben großen '
                 'Reservoirs zu 42,9 Prozent gefüllt, ein Jahr zuvor zu 66,8 Prozent. Welche Stauseen am niedrigsten '
                 'stehen, was die Wasserbehörde CWA plant und warum der Sommerregen entscheidet.\n\n'
                 f'Stand: 4. Dezember 2026. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Wasser', 'Reservoirs', 'Wasserversorgung', 'CWA', 'Mare-aux-Vacoas', 'Shorts',
                 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Despite the rain, the reservoirs keep falling #Shorts | Gazet Morisyen explains',
        'text': ('Despite the rain, the reservoirs of Mauritius keep falling: on 4 December 2026 the seven main '
                 'reservoirs were 42.9 per cent full, against 66.8 per cent a year earlier. Which reservoirs are '
                 'lowest, what the water authority CWA plans, and why the summer rain will decide.\n\n'
                 f'As of 4 December 2026. All figures, sources and latest news in our explainer:\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'water', 'reservoirs', 'water supply', 'CWA', 'Mare-aux-Vacoas', 'Shorts',
                 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Malgré la pluie, les réservoirs baissent encore #Shorts | Gazet Morisyen explique',
        'text': ('Malgré la pluie, les réservoirs de Maurice continuent de baisser : le 4 décembre 2026, les sept '
                 'principaux réservoirs étaient remplis à 42,9 pour cent, contre 66,8 pour cent un an plus tôt. Quels '
                 'réservoirs sont les plus bas, ce que prévoit la CWA et pourquoi tout dépend des pluies de '
                 "l'été.\n\n"
                 f'Situation au 4 décembre 2026. Chiffres, sources et dernières informations dans notre dossier :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'eau', 'réservoirs', "approvisionnement en eau", 'CWA', 'Mare-aux-Vacoas', 'Shorts',
                 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
