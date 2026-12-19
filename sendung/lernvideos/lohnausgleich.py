"""
Lernvideo „Lohnausgleich 2027: 1.000 Rupien für alle“ (Dossier lohnausgleich, Stand 19.12.2026).
Grundlage ist allein das Dossier. Gebaut mit dem Baukasten lernvideo.py; Zeichenhelfer teils aus lernvideos/strom.py
und lernvideos/dorfratswahlen.py.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import B, HELL, L, ROT, Szene, T, WASSER, leinwand, phase, runde_box, text, zahl_de, zu_pil
from lernvideos.dorfratswahlen import pfeil
from lernvideos.strom import (GELB, GELB_PIL, MINT_PIL, ROT_PIL, absatz, etikett, haken, kasten, kreuz, passend, pz,
                              saeulen, zwei_karten)

STAMM = 'lernvideo-lohnausgleich'
STAND_DATUM = dt.date(2026, 12, 19)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/lohnausgleich'

# Einsatzzeiten der Grafiken je Szene (Sekunden ab Szenenbeginn, an der deutschen Tonspur); lernvideo.T bildet sie über
# ANKER auf EN/FR ab.
CUES: dict[int, list[float]] = {
    1: [0.5, 5.2, 7.8, 11.4, 15.2],
    2: [0.5, 1.7, 4.0, 7.2],
    3: [0.5, 3.3, 7.6, 12.2, 17.0, 19.3],
    4: [0.5, 3.9, 6.4, 9.5],
    5: [0.5, 3.7, 7.6, 13.6, 16.5, 18.9],
    6: [0.5, 3.7, 6.6, 11.5],
    7: [0.5, 7.4, 14.6],
    8: [0.5, 4.2, 10.0, 12.0],
    9: [0.5, 4.3, 5.4, 6.8, 8.7],
    10: [0.5, 0.9, 6.6, 9.5],
    11: [0.5, 3.3, 6.6, 9.7],
    12: [0.5, 3.9, 11.8],
    13: [0.5, 3.9, 9.9, 12.1],
    15: [0.5, 3.7, 0.9, 4.6],
}


def Z(s: Szene, i: int) -> float:
    return T(s, CUES[s.nr][i])


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    return zu_pil(fl)


def titel(bild: Image.Image, inhalt: str, t: float, start: float, y: int = 150, farbe=es.WEISS) -> None:
    passend(bild, (B / 2, y), L(inhalt), 1700, 64, farbe, 'ma', phase(t, start, 0.5))


def rs(wert: float, stellen: int = 0) -> str:
    """Rupien-Betrag im Format der Fassung: de „1.000 Rupien“, en „Rs 1,000“, fr „1 000 roupies“."""
    zahl = zahl_de(wert, stellen)
    if lv.SPRACHE == 'en':
        return f'Rs {zahl}'
    return f'{zahl} {"roupies" if lv.SPRACHE == "fr" else "Rupien"}'


def mrd(wert: float) -> str:
    """Milliarden Rupien: de „6,4 Mrd. Rupien“, en „Rs 6.4 billion“, fr „6,4 milliards de roupies“."""
    stellen = 2 if round(wert * 100) % 10 else 1
    zahl = zahl_de(wert, stellen)
    if lv.SPRACHE == 'en':
        return f'Rs {zahl} billion'
    if lv.SPRACHE == 'fr':
        return f'{zahl} milliards de roupies'
    return f'{zahl} Mrd. Rupien'


def pz1(wert: float) -> str:
    zahl = zahl_de(wert, 1)
    return f'{zahl}%' if lv.SPRACHE == 'en' else f'{zahl} %'


# ----------------------------------------------------------------- Zeichenhilfen

def geldschein(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=WASSER) -> None:
    """Geldschein; x, y = Mitte, g = Breite."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*farbe, 0.95 * a)
    runde_box(c, x - g / 2, y - g * 0.27, g, g * 0.54, g * 0.05)
    c.fill()
    c.set_source_rgba(*lv.NAVY, 0.7 * a)
    c.arc(x, y, g * 0.14, 0, 2 * math.pi)
    c.fill()
    c.set_line_width(g * 0.02)
    runde_box(c, x - g * 0.44, y - g * 0.21, g * 0.88, g * 0.42, g * 0.03)
    c.stroke()
    c.restore()


def person(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=HELL) -> None:
    """Figur; x = Mitte, y = Kopfoberkante, g = Höhe."""
    if a <= 0:
        return
    c.set_source_rgba(*farbe, 0.92 * a)
    c.arc(x, y + g * 0.16, g * 0.16, 0, 2 * math.pi)
    c.fill()
    runde_box(c, x - g * 0.2, y + g * 0.38, g * 0.4, g * 0.62, g * 0.14)
    c.fill()


def pfeil_hoch(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=WASSER) -> None:
    """Pfeil nach oben; x = Mitte, y = Fuß, g = Höhe."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*farbe, a)
    c.set_line_width(g * 0.12)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x, y)
    c.line_to(x, y - g * a)
    c.move_to(x - g * 0.22, y - g * a + g * 0.24)
    c.line_to(x, y - g * a)
    c.line_to(x + g * 0.22, y - g * a + g * 0.24)
    c.stroke()
    c.restore()


def zahl_kasten(c: cairo.Context, x: float, y: float, b: float, h: float, a: float, farbe=WASSER) -> None:
    kasten(c, x - b / 2, y, b, h, a, farbe)


# ----------------------------------------------------------------- Szene 1: Titel

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, Z(s, 0), 0.6)
    for i in range(3):
        p = phase(t, Z(s, 0) + i * 0.25, 0.6)
        geldschein(c, 520 - i * 36, 470 + i * 70, 420, p)
    bild = zu_pil(fl)
    passend(bild, (1000, 300), L('Lohnausgleich 2027'), 820, 96, es.WEISS, 'la', a)
    passend(bild, (1000, 440), f'{rs(1000)} {L("für alle")}', 820, 76, GELB_PIL, 'la', phase(t, Z(s, 1), 0.5))
    etikett(bild, (1004, 570), 'BESCHLOSSEN AM 18. DEZEMBER 2026', 30, es.HELLBLAU, phase(t, Z(s, 2), 0.6), 'la')
    passend(bild, (1000, 640), L('Was ist das, und wie kommt er zustande?'), 820, 44, es.WEISS, 'la',
            phase(t, Z(s, 3), 0.5), schrift=es.text_schrift)
    etikett(bild, (1004, 760), 'STAND: 19. DEZEMBER 2026', 26, es.HELLBLAU, phase(t, Z(s, 4), 0.6), 'la')
    return bild


# ----------------------------------------------------------------- Szene 2: Was der Lohnausgleich ist

def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa, pb = phase(t, Z(s, 1), 0.8), phase(t, Z(s, 1) + 0.6, 0.8)
    kasten(c, 300, 300, 600, 420, phase(t, Z(s, 1), 0.5), ROT)
    kasten(c, 1020, 300, 600, 420, phase(t, Z(s, 1) + 0.6, 0.5), WASSER)
    pfeil_hoch(c, 780, 660, 280, pa, ROT)
    pfeil_hoch(c, 1500, 660, 280, pb, WASSER)
    bild = zu_pil(fl)
    titel(bild, 'Ein Ausgleich für die Teuerung', t, Z(s, 0))
    passend(bild, (350, 480), L('Preise steigen'), 380, 52, es.WEISS, 'lm', phase(t, Z(s, 1), 0.5))
    passend(bild, (1070, 480), L('Lohnausgleich'), 380, 52, MINT_PIL, 'lm', phase(t, Z(s, 1) + 0.6, 0.5))
    passend(bild, (B / 2, 790), L('Kein Lohnabschluss im üblichen Sinn'), 1500, 46, GELB_PIL, 'ma', phase(t, Z(s, 2), 0.5))
    absatz(bild, B / 2, 870, L('Arbeitsminister: Ausgleich für verlorene Kaufkraft, keine Gehaltsrevision'), 1500, 34,
           es.HELLBLAU, phase(t, Z(s, 3), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 3: das Verfahren

def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    schritte = ('Statistikamt nennt die Inflation', 'Gewerkschaften und Arbeitgeber machen Vorschläge',
                'Sitzung unter Vorsitz des Premierministers', 'Der Ministerrat entscheidet', 'Gilt ab Januar')
    monate = ('ENDE NOVEMBER', 'BIS ANFANG DEZEMBER', 'DEZEMBER', 'DEZEMBER', 'JANUAR')
    b, abstand = 320, 30
    x0 = (B - (5 * b + 4 * abstand)) / 2
    ps = [phase(t, Z(s, i + 1), 0.5) for i in range(5)]
    for i, p in enumerate(ps):
        kasten(c, x0 + i * (b + abstand), 320, b, 440, p, GELB if i == 3 else WASSER)
        if i > 0 and p > 0:
            c.set_source_rgba(*HELL, 0.9 * p)
            c.set_line_width(6)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            xa = x0 + i * (b + abstand) - abstand + 4
            c.move_to(xa, 540)
            c.line_to(xa + abstand - 8, 540)
            c.stroke()
    bild = zu_pil(fl)
    titel(bild, 'Jedes Jahr dasselbe Verfahren', t, Z(s, 0))
    for i, (schritt, monat, p) in enumerate(zip(schritte, monate, ps)):
        xm = x0 + i * (b + abstand) + b / 2
        text(bild, (xm, 370), str(i + 1), es.titel_schrift(96), GELB_PIL if i == 3 else MINT_PIL, 'ma', p)
        etikett(bild, (xm, 500), monat, 22, es.HELLBLAU, p)
        absatz(bild, xm, 560, L(schritt), b - 50, 32, es.WEISS, p, 42)
    return bild


# ----------------------------------------------------------------- Szene 4: drei Streitfragen

def szene_04(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    fragen = (('Die Zahl', 'Welche Zahl gilt für die Teuerung?'), ('Die Form', 'Fester Betrag oder Prozentsatz?'),
              ('Die Grenze', 'Bis zu welchem Gehalt wird gezahlt?'))
    b, abstand = 500, 50
    x0 = (B - (3 * b + 2 * abstand)) / 2
    ps = [phase(t, Z(s, i + 1), 0.5) for i in range(3)]
    for i, p in enumerate(ps):
        kasten(c, x0 + i * (b + abstand), 320, b, 440, p, ROT)
    bild = zu_pil(fl)
    titel(bild, 'Drei Streitfragen', t, Z(s, 0))
    for i, ((kopf, frage), p) in enumerate(zip(fragen, ps)):
        xm = x0 + i * (b + abstand) + b / 2
        text(bild, (xm, 370), '?', es.titel_schrift(120), ROT_PIL, 'ma', p)
        passend(bild, (xm, 540), L(kopf), b - 60, 46, es.WEISS, 'ma', p)
        absatz(bild, xm, 620, L(frage), b - 80, 34, es.HELLBLAU, p)
    return bild


# ----------------------------------------------------------------- Szene 5: Rückblick 2023 bis 2026

def szene_05(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('2023', 1000, False), ('2024', 2000, False), ('2025', 610, False), ('2026', 635, True)]
    lage = saeulen(c, werte, [Z(s, 1), Z(s, 2), Z(s, 3), Z(s, 4)], t, 2200, 360, 1560, 800, 480)
    bild = zu_pil(fl)
    titel(bild, 'Der Ausgleich der vergangenen Jahre', t, Z(s, 0))
    for (label, wert, hervor), (xm, yy, p) in zip(werte, lage):
        if p <= 0:
            continue
        text(bild, (xm, yy - 80), zahl_de(wert, 0), es.titel_schrift(60), ROT_PIL if hervor else es.WEISS, 'ma',
             min(1, p * 2))
        text(bild, (xm, 830), label, es.mono(34, True), es.HELLBLAU, 'ma', min(1, p * 2))
    etikett(bild, (360, 250), 'RUPIEN IM MONAT', 26, es.HELLBLAU, phase(t, Z(s, 1), 0.5), 'la')
    etikett(bild, (lage[1][0], 880), 'HÖCHSTBETRAG (10 %)', 22, es.HELLBLAU, phase(t, Z(s, 2) + 0.8, 0.5))
    etikett(bild, ((lage[2][0] + lage[3][0]) / 2, 880), 'NUR BIS 50.000 RUPIEN GRUNDGEHALT', 22, GELB_PIL,
            phase(t, Z(s, 5), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 6: Zahlen 2026

def zwei_zahlen(t: float, s: Szene, ueberschrift: str, links: tuple[str, str, str], rechts: tuple[str, str, str],
                cues: tuple[int, int, int, int], farbe_rechts=GELB) -> Image.Image:
    """Zwei große Kennzahlen: (Zahl, Zeile darunter, Zusatz). cues = (Titel, links, Zusatz links, rechts)."""
    fl, c = leinwand()
    pl, pz_, pr = phase(t, Z(s, cues[1]), 0.5), phase(t, Z(s, cues[2]), 0.5), phase(t, Z(s, cues[3]), 0.5)
    zahl_kasten(c, 560, 320, 700, 440, pl, WASSER)
    zahl_kasten(c, 1360, 320, 700, 440, pr, farbe_rechts)
    for i in range(5):
        person(c, 400 + i * 80, 590, 110, pl)
    for i in range(3):
        geldschein(c, 1240 + i * 120, 650 - i * 10, 200, pr)
    bild = zu_pil(fl)
    titel(bild, ueberschrift, t, Z(s, cues[0]))
    passend(bild, (560, 370), links[0], 620, 110, es.WEISS, 'ma', pl)
    passend(bild, (560, 500), L(links[1]), 620, 38, es.HELLBLAU, 'ma', pl, schrift=es.text_schrift)
    passend(bild, (560, 800), L(links[2]), 660, 36, MINT_PIL, 'ma', pz_)
    passend(bild, (1360, 370), rechts[0], 620, 84, GELB_PIL, 'ma', pr)
    passend(bild, (1360, 500), L(rechts[1]), 620, 38, es.HELLBLAU, 'ma', pr, schrift=es.text_schrift)
    passend(bild, (1360, 800), L(rechts[2]), 660, 36, GELB_PIL, 'ma', pr)
    return bild


def szene_06(t: float, s: Szene) -> Image.Image:
    return zwei_zahlen(t, s, 'Der Ausgleich für 2026', (zahl_de(409400, 0), 'Beschäftigte', '88 % der Arbeitnehmer'),
                       (mrd(3.38), 'Kosten im Jahr', 'für Staat und Betriebe'), (0, 1, 2, 3))


# ----------------------------------------------------------------- Szene 7: Runde 2027, Forderungen

def szene_07(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Die Runde für 2027: Inflation mit 4,7 % veranschlagt',
                       [('Gewerkschaften', 'Bezweifeln die Zahl. Sie fordern 1.200 bis 1.700 Rupien im Monat.'),
                        ('Arbeitgeber', 'Mahnen zur Mäßigung und wollen die Grenze von 50.000 Rupien behalten.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


# ----------------------------------------------------------------- Szene 8: 835 gerechnet, 1.000 beschlossen

def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('', 835, False), ('', 1000, True)]
    lage = saeulen(c, werte, [Z(s, 1), Z(s, 2)], t, 1150, 520, 1400, 780, 440)
    bild = zu_pil(fl)
    titel(bild, 'Mehr als die Inflationsrechnung', t, Z(s, 0))
    namen = ('Nach 4,7 % Inflation', 'Beschlossen')
    for (_l, wert, hervor), (xm, yy, p), name in zip(werte, lage, namen):
        if p <= 0:
            continue
        text(bild, (xm, yy - 86), zahl_de(wert, 0), es.titel_schrift(66), GELB_PIL if hervor else es.WEISS, 'ma',
             min(1, p * 2))
        passend(bild, (xm, 805), L(name), 400, 34, es.HELLBLAU, 'ma', min(1, p * 2), schrift=lambda g: es.mono(g, True))
    etikett(bild, (520, 250), 'RUPIEN IM MONAT', 26, es.HELLBLAU, phase(t, Z(s, 1), 0.5), 'la')
    passend(bild, (B / 2, 890), f'{pz1(5.6)} {L("des Mindestlohns von")} {rs(17745)}', 1500, 40, MINT_PIL, 'ma',
            phase(t, Z(s, 3), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 9: für alle, ohne Gehaltsgrenze

def szene_09(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa, pb, pg = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5), phase(t, Z(s, 3), 0.5)
    kasten(c, 260, 300, 660, 260, pa, WASSER)
    kasten(c, 1000, 300, 660, 260, pb, WASSER)
    haken(c, 360, 440, 70, pa)
    haken(c, 1100, 440, 70, pb)
    kasten(c, 260, 620, 1400, 200, pg, ROT)
    kreuz(c, 360, 720, 70, pg)
    bild = zu_pil(fl)
    titel(bild, 'Neu: für alle Beschäftigten', t, Z(s, 0), farbe=GELB_PIL)
    passend(bild, (460, 430), L('Öffentlicher Sektor'), 430, 48, es.WEISS, 'lm', pa)
    passend(bild, (1200, 430), L('Privater Sektor'), 430, 48, es.WEISS, 'lm', pb)
    passend(bild, (460, 720), L('Keine Gehaltsgrenze mehr'), 1150, 52, es.WEISS, 'lm', pg)
    absatz(bild, B / 2, 880, L('Die Vorschläge der Privatwirtschaft wurden nicht übernommen.'), 1500, 36, es.HELLBLAU,
           phase(t, Z(s, 4), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 10: Zahlen 2027

def szene_10(t: float, s: Szene) -> Image.Image:
    return zwei_zahlen(t, s, 'Der Ausgleich für 2027', (zahl_de(469600, 0), 'Beschäftigte', 'öffentlicher und privater Sektor'),
                       (mrd(6.4), 'Kosten im Jahr', 'davon 4,6 Mrd. in der Privatwirtschaft'), (0, 1, 1, 2))


# ----------------------------------------------------------------- Szene 11: Grundrenten

def szene_11(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    ps = [phase(t, Z(s, i + 1), 0.5) for i in range(3)]
    xs = (430, 960, 1490)
    for x, p, farbe in zip(xs, ps, (WASSER, GELB, WASSER)):
        kasten(c, x - 230, 330, 460, 400, p, farbe)
    bild = zu_pil(fl)
    titel(bild, 'Auch die Grundrenten steigen', t, Z(s, 0))
    werte = (f'+ {pz1(4.7)}', zahl_de(735, 0), zahl_de(320000, 0))
    namen = ('zum 1. Januar 2027', 'Rupien im Monat (gerundet)', 'Empfänger (mehr als)')
    for x, p, w, n, farbe in zip(xs, ps, werte, namen, (es.WEISS, GELB_PIL, es.WEISS)):
        passend(bild, (x, 410), w, 400, 110, farbe, 'ma', p)
        passend(bild, (x, 610), L(n), 400, 38, es.HELLBLAU, 'ma', p, schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 12: Reaktionen

def szene_12(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Die Reaktionen',
                       [('Handelskammer MCCI', 'Eine erhebliche Last, vor allem für kleine und mittlere Betriebe. Sie '
                                               'fordert eine befristete Hilfe.'),
                        ('Gewerkschaftsbund CTSP', 'Begrüßt, dass auch höhere Gehälter den Ausgleich erhalten.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


# ----------------------------------------------------------------- Szene 13: Warnung der CTSP

def szene_13(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    pa, pb, pc = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5), phase(t, Z(s, 3), 0.5)
    kasten(c, 260, 320, 620, 300, pa, ROT)
    kasten(c, 1040, 320, 620, 300, pb, WASSER)
    kreuz(c, 780, 500, 70, pa)
    kasten(c, 460, 690, 1000, 220, pc, ROT)
    bild = zu_pil(fl)
    titel(bild, 'Die Warnung der CTSP', t, Z(s, 0))
    passend(bild, (310, 420), L('CSG-Zulage'), 400, 52, es.WEISS, 'lm', pa)
    passend(bild, (310, 510), L('soll im Juni 2027 wegfallen'), 420, 34, es.HELLBLAU, 'lm', pa, schrift=es.text_schrift)
    passend(bild, (1090, 420), f'+ {rs(1000)}', 520, 60, MINT_PIL, 'lm', pb)
    passend(bild, (1090, 510), L('Lohnausgleich 2027'), 520, 34, es.HELLBLAU, 'lm', pb, schrift=es.text_schrift)
    passend(bild, (B / 2, 720), f'− {rs(1255)}', 900, 84, ROT_PIL, 'ma', pc)
    passend(bild, (B / 2, 835), L('im Monat bei Mindestlohn, nach Rechnung der CTSP'), 920, 34, es.HELLBLAU, 'ma', pc,
            schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 14: offene Fragen

def szene_14(t: float, s: Szene) -> Image.Image:
    return lv.karten(t, s, [('Kleine Betriebe', 'Bekommen sie Hilfe vom Staat?'),
                            ('CSG-Zulage', 'Was geschieht mit ihr im Juni 2027?'),
                            ('Gehaltsgrenze', 'Bleibt es künftig beim Ausgleich für alle?')],
                     L('Offen bleibt'), fragen=True)


# ----------------------------------------------------------------- Szene 15: Abspann

def szene_15(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    bild = zu_pil(fl)
    a = phase(t, Z(s, 0), 0.6)
    if a > 0:
        logo = es.logo_weiss(150)
        logo.putalpha(logo.getchannel('A').point(lambda v: round(v * a)))
        bild.paste(logo, (260, 300), logo)
    text(bild, (440, 330), 'gazet.morisyen.de', es.titel_schrift(96), deckkraft=a)
    passend(bild, (444, 460), L('DOSSIER: LOHNAUSGLEICH · STAND 19.12.2026'), 880, 30, es.HELLBLAU, 'la',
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
    Szene(1, 'Ab Januar 2027 bekommen alle Beschäftigten auf Mauritius 1.000 Rupien mehr im Monat. Das hat die '
             'Regierung am 18. Dezember beschlossen. Was ist dieser Lohnausgleich, und wie kommt er zustande? Stand: '
             '19. Dezember 2026.', 'Défi Media', szene_01, pause_nach=1.4),
    # --- Was er ist und wie er entsteht
    Szene(2, 'Der Lohnausgleich soll die Teuerung ausgleichen. Er ist kein Lohnabschluss im üblichen Sinn. Der '
             'Arbeitsminister spricht von einem Ausgleich für verlorene Kaufkraft, nicht von einer Gehaltsrevision.',
          'Défi Media', szene_02),
    Szene(3, 'Das Verfahren wiederholt sich jedes Jahr. Ende November nennt das Statistikamt die Teuerungsrate. Dann '
             'reichen Gewerkschaften und Arbeitgeber ihre Vorschläge ein. Im Dezember tagen alle drei Seiten unter '
             'Vorsitz des Premierministers. Am Ende entscheidet der Ministerrat, und der Betrag gilt ab Januar.',
          'Dossier', szene_03),
    Szene(4, 'Gestritten wird jedes Jahr über drei Fragen. Welche Zahl gilt für die Teuerung? Fester Betrag oder '
             'Prozentsatz? Und bis zu welchem Gehalt wird gezahlt?', 'Dossier', szene_04, pause_nach=1.4),
    # --- Rückblick
    Szene(5, 'Ein Blick zurück, in Rupien pro Monat. 2023 gab es pauschal 1.000. 2024 waren es zehn Prozent des '
             'Grundgehalts, höchstens 2.000. 2025 folgten 610 und 2026 dann 635, jeweils nur bis zu einem '
             'Grundgehalt von 50.000 Rupien.', "ION News, Le Mauricien, L'Express", szene_05),
    Szene(6, 'Den Ausgleich für 2026 erhielten 409.400 Beschäftigte, das sind 88 Prozent der Arbeitnehmer. Er kostete '
             'Staat und Betriebe rund 3,38 Milliarden Rupien im Jahr.', "L'Express", szene_06, pause_nach=1.4),
    # --- Die Runde für 2027
    Szene(7, 'In der Runde für 2027 wurde die Inflation mit 4,7 Prozent veranschlagt. Die Gewerkschaften bezweifelten '
             'die Zahl und forderten 1.200 bis 1.700 Rupien im Monat. Die Arbeitgeber mahnten zur Mäßigung und '
             'wollten die Grenze von 50.000 Rupien behalten.', 'Défi Media', szene_07),
    Szene(8, 'Bei 4,7 Prozent Inflation hätte der Ausgleich rund 835 Rupien betragen. Die Regierung ging darüber '
             'hinaus und legte 1.000 Rupien fest. Das entspricht 5,6 Prozent des Mindestlohns von 17.745 Rupien.',
          'Défi Media', szene_08),
    Szene(9, 'Neu ist: Der Ausgleich gilt für alle Beschäftigten, im öffentlichen und im privaten Sektor, ohne '
             'Gehaltsgrenze. Die Vorschläge der Privatwirtschaft wurden nicht übernommen.', 'Défi Media', szene_09),
    Szene(10, 'Den Ausgleich erhalten rund 469.600 Beschäftigte. Die Kosten liegen bei 6,4 Milliarden im Jahr, davon '
              '4,6 Milliarden in der Privatwirtschaft.', 'Défi Media', szene_10),
    Szene(11, 'Auch die Grundrenten steigen zum 1. Januar, um 4,7 Prozent. Das sind gerundet 735 Rupien im Monat für '
              'mehr als 320.000 Empfänger.', 'Défi Media', szene_11, pause_nach=1.4),
    # --- Reaktionen und offene Fragen
    Szene(12, 'Die Reaktionen fallen unterschiedlich aus. Die Handelskammer hält den Betrag für eine erhebliche Last, '
              'vor allem für kleine und mittlere Betriebe, und fordert eine befristete Hilfe. Der Gewerkschaftsbund '
              'CTSP begrüßt, dass auch höhere Gehälter den Ausgleich erhalten.', 'Défi Media, ION News', szene_12),
    Szene(13, 'Die CTSP hat aber eine Warnung. Fällt die CSG-Zulage im Juni 2027 wie angekündigt weg, könnten Beschäftigte mit '
              'Mindestlohn trotz der 1.000 Rupien rund 1.255 Rupien im Monat verlieren.', 'ION News', szene_13,
          pause_nach=1.4),
    Szene(14, 'Bekommen kleine Betriebe Hilfe vom Staat? Was geschieht mit der CSG-Zulage? Und bleibt es auch künftig '
              'bei einem Ausgleich ohne Gehaltsgrenze?', 'Dossier', szene_14, pause_nach=1.4),
    Szene(15, 'Alle Zahlen, Quellen und neue Meldungen finden Sie im Dossier auf gazet.morisyen.de.', '', szene_15,
          pause_nach=2.5),
]

TEXT_EN: dict[int, str] = {1: 'From January 2027, all employees in Mauritius will get 1,000 rupees more a month. The government decided this '
    'on 18 December. What is this salary compensation, and how does it come about? As of 19 December 2026.',
 2: 'Salary compensation is meant to offset rising prices. It is not a pay settlement in the usual sense. The labour '
    'minister speaks of compensation for lost purchasing power, not of a salary revision.',
 3: 'The procedure is repeated every year. At the end of November, the statistics office announces the inflation '
    'rate. Then unions and employers submit their proposals. In December, all three sides meet under the '
    'chairmanship of the Prime Minister. In the end the Cabinet decides, and the amount applies from January.',
 4: 'Every year, the dispute is about three questions. Which inflation figure applies? A fixed amount or a '
    'percentage? And up to what salary is it paid?',
 5: 'A look back, in rupees a month. In 2023, there was a flat 1,000. In 2024, it was ten per cent of basic pay, '
    'with a maximum of 2,000. In 2025 came 610 and in 2026 then 635, each time only up to a basic salary of 50,000 '
    'rupees.',
 6: 'The compensation for 2026 went to 409,400 employees, which is 88 per cent of all employees. It cost the state '
    'and businesses around 3.38 billion rupees a year.',
 7: 'In the round for 2027, inflation was put at 4.7 per cent. The unions doubted the figure and demanded 1,200 to '
    '1,700 rupees a month. Employers urged restraint and wanted to keep the ceiling of 50,000 rupees.',
 8: 'With inflation at 4.7 per cent, the compensation would have been around 835 rupees. The government went further '
    'and set it at 1,000 rupees. That equals 5.6 per cent of the minimum wage of 17,745 rupees.',
 9: 'What is new: the compensation applies to all employees, in the public and the private sector, with no salary '
    "ceiling. The private sector's proposals were not adopted.",
 10: 'Around 469,600 employees benefit. The cost is 6.4 billion rupees a year, of which 4.6 billion falls on the '
     'private sector.',
 11: 'Basic pensions will also rise on 1 January, by 4.7 per cent. That is a rounded 735 rupees a month for more '
     'than 320,000 recipients.',
 12: 'The reactions are mixed. The chamber of commerce considers the amount a substantial burden, especially for small and '
     'medium-sized businesses, and calls for temporary support. The trade union confederation CTSP welcomes the fact '
     'that higher salaries also receive the compensation.',
 13: 'But the CTSP has a warning. If the CSG allowance is removed in June 2027 as announced, minimum-wage earners '
     'could lose around 1,255 rupees a month despite the 1,000 rupees.',
 14: 'Will small businesses get help from the state? What will happen to the CSG allowance? And will the '
     'compensation stay without a salary ceiling in future?',
 15: 'You will find all figures, sources and the latest news in our explainer at gazet.morisyen.de.'}

TEXT_FR: dict[int, str] = {1: 'À partir de janvier 2027, tous les salariés de Maurice recevront 1 000 roupies de plus par mois. Le '
    "gouvernement l'a décidé le 18 décembre. Qu'est-ce que cette compensation salariale, et comment est-elle fixée ? "
    'Situation au 19 décembre 2026.',
 2: "La compensation salariale doit compenser la hausse des prix. Ce n'est pas un accord salarial au sens habituel. "
    "Le ministre du Travail parle d'une compensation pour la perte de pouvoir d'achat, et non d'une révision "
    'salariale.',
 3: "La procédure se répète chaque année. Fin novembre, l'institut de statistique annonce le taux d'inflation. Puis "
    'les syndicats et le patronat remettent leurs propositions. En décembre, les trois parties se réunissent sous la '
    "présidence du Premier ministre. À la fin, le Conseil des ministres tranche, et le montant s'applique à partir "
    'de janvier.',
 4: "Chaque année, le débat porte sur trois questions. Quel taux d'inflation retenir ? Un montant fixe ou un "
    "pourcentage ? Et jusqu'à quel salaire la compensation est-elle versée ?",
 5: "Un retour en arrière, en roupies par mois. En 2023, il y a eu 1 000 forfaitaires. En 2024, c'était dix pour "
    'cent du salaire de base, avec un maximum de 2 000. En 2025 ont suivi 610, puis 635 en 2026, à chaque fois '
    "seulement jusqu'à un salaire de base de 50 000 roupies.",
 6: 'La compensation pour 2026 a été versée à 409 400 salariés, soit 88 pour cent des employés. Elle a coûté à '
    "l'État et aux entreprises environ 3,38 milliards de roupies par an.",
 7: "Pour 2027, l'inflation a été estimée à 4,7 pour cent. Les syndicats ont contesté ce chiffre et réclamé 1 200 à "
    '1 700 roupies par mois. Le patronat a appelé à la modération et voulait garder le plafond de 50 000 roupies.',
 8: "Avec une inflation de 4,7 pour cent, la compensation aurait été d'environ 835 roupies. Le gouvernement est allé "
    "plus loin et l'a fixée à 1 000 roupies. Cela équivaut à 5,6 pour cent du salaire minimum de 17 745 roupies.",
 9: 'La nouveauté : la compensation vaut pour tous les salariés, du secteur public comme du secteur privé, sans '
    "plafond salarial. Les propositions du secteur privé n'ont pas été retenues.",
 10: 'Environ 469 600 salariés en bénéficient. Le coût est de 6,4 milliards de roupies par an, dont 4,6 milliards '
     'pour le secteur privé.',
 11: 'Les pensions de base augmentent aussi au 1er janvier, de 4,7 pour cent. Cela représente 735 roupies par mois '
     'après arrondi, pour plus de 320 000 bénéficiaires.',
 12: 'Les réactions divergent. La Chambre de commerce juge que ce montant est une charge conséquente, surtout pour '
     'les petites et moyennes entreprises, et demande une aide temporaire. La confédération syndicale CTSP salue le '
     'fait que les salaires plus élevés reçoivent aussi la compensation.',
 13: "Mais la CTSP met en garde. Si l'allocation CSG est supprimée en juin 2027 comme annoncé, les salariés au "
     'salaire minimum pourraient perdre environ 1 255 roupies par mois malgré les 1 000 roupies.',
 14: "Les petites entreprises recevront-elles une aide de l'État ? Qu'adviendra-t-il de l'allocation CSG ? Et la "
     "compensation restera-t-elle sans plafond salarial à l'avenir ?",
 15: 'Vous trouverez tous les chiffres, les sources et les dernières informations dans notre dossier sur '
     'gazet.morisyen.de.'}

TEXTE: dict[str, dict[int, str]] = {'en': TEXT_EN, 'fr': TEXT_FR}
# Wort-Anker je Szene (deutsches, englisches, französisches Wort); siehe lernvideos/strom.py
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('1', 'one', '1000')],
    5: [('folgten', 'came', 'suivi'), ('2026', '2026', '635'), ('jeweils', 'each', 'chaque')],
    6: [('409', '409', '409'), ('88', '88', '88'), ('rund', 'around', 'environ')],
    8: [('835', '835', '835'), ('1000', '1000', '1000')],
    9: [('öffentlichen', 'public', 'public'), ('privaten', 'private', 'privé'), ('Gehaltsgrenze', 'salary', 'plafond')],
    10: [('Milliarden', 'billion', 'milliards'), ('4', '4', '4')],
    11: [('4', '4', '4'), ('735', '735', '735'), ('320', '320', '320')],
    13: [('CSG', 'CSG', 'allocation'), ('Mindestlohn', 'minimum', 'minimum'), ('1255', '1', '1255')],
    15: [('Dossier', 'explainer', 'dossier')],
}

UI_EN: dict[str, str] = {'Lohnausgleich 2027': 'Salary compensation 2027',
 'für alle': 'for all',
 'BESCHLOSSEN AM 18. DEZEMBER 2026': 'DECIDED ON 18 DECEMBER 2026',
 'Was ist das, und wie kommt er zustande?': 'What is it, and how does it come about?',
 'STAND: 19. DEZEMBER 2026': 'AS OF 19 DECEMBER 2026',
 'Ein Ausgleich für die Teuerung': 'Compensation for rising prices',
 'Preise steigen': 'Prices rise',
 'Lohnausgleich': 'Compensation',
 'Kein Lohnabschluss im üblichen Sinn': 'Not a pay settlement in the usual sense',
 'Arbeitsminister: Ausgleich für verlorene Kaufkraft, keine Gehaltsrevision': 'Labour minister: compensation for '
                                                                              'lost purchasing power, not a salary '
                                                                              'revision',
 'Jedes Jahr dasselbe Verfahren': 'The same procedure every year',
 'Statistikamt nennt die Inflation': 'Statistics office announces inflation',
 'Gewerkschaften und Arbeitgeber machen Vorschläge': 'Unions and employers submit proposals',
 'Sitzung unter Vorsitz des Premierministers': 'Meeting chaired by the Prime Minister',
 'Der Ministerrat entscheidet': 'The Cabinet decides',
 'Gilt ab Januar': 'Applies from January',
 'ENDE NOVEMBER': 'END OF NOVEMBER',
 'BIS ANFANG DEZEMBER': 'BY EARLY DECEMBER',
 'DEZEMBER': 'DECEMBER',
 'JANUAR': 'JANUARY',
 'Drei Streitfragen': 'Three points of dispute',
 'Die Zahl': 'The figure',
 'Welche Zahl gilt für die Teuerung?': 'Which inflation figure applies?',
 'Die Form': 'The form',
 'Fester Betrag oder Prozentsatz?': 'A fixed amount or a percentage?',
 'Die Grenze': 'The ceiling',
 'Bis zu welchem Gehalt wird gezahlt?': 'Up to what salary is it paid?',
 'Der Ausgleich der vergangenen Jahre': 'The compensation in recent years',
 'RUPIEN IM MONAT': 'RUPEES A MONTH',
 'HÖCHSTBETRAG (10 %)': 'MAXIMUM (10%)',
 'NUR BIS 50.000 RUPIEN GRUNDGEHALT': 'ONLY UP TO RS 50,000 BASIC PAY',
 'Der Ausgleich für 2026': 'The compensation for 2026',
 'Beschäftigte': 'Employees',
 '88 % der Arbeitnehmer': '88% of all employees',
 'Kosten im Jahr': 'Cost per year',
 'für Staat und Betriebe': 'for the state and businesses',
 'Die Runde für 2027: Inflation mit 4,7 % veranschlagt': 'The 2027 round: inflation put at 4.7%',
 'Gewerkschaften': 'Unions',
 'Bezweifeln die Zahl. Sie fordern 1.200 bis 1.700 Rupien im Monat.': 'Doubt the figure. They demand Rs 1,200 to Rs '
                                                                      '1,700 a month.',
 'Arbeitgeber': 'Employers',
 'Mahnen zur Mäßigung und wollen die Grenze von 50.000 Rupien behalten.': 'Urge restraint and want to keep the Rs '
                                                                          '50,000 ceiling.',
 'Mehr als die Inflationsrechnung': 'More than the inflation calculation',
 'Nach 4,7 % Inflation': 'By 4.7% inflation',
 'Beschlossen': 'Decided',
 'des Mindestlohns von': 'of the minimum wage of',
 'Neu: für alle Beschäftigten': 'New: for all employees',
 'Öffentlicher Sektor': 'Public sector',
 'Privater Sektor': 'Private sector',
 'Keine Gehaltsgrenze mehr': 'No more salary ceiling',
 'Die Vorschläge der Privatwirtschaft wurden nicht übernommen.': "The private sector's proposals were not adopted.",
 'Der Ausgleich für 2027': 'The compensation for 2027',
 'öffentlicher und privater Sektor': 'public and private sector',
 'davon 4,6 Mrd. in der Privatwirtschaft': 'of which Rs 4.6 billion in the private sector',
 'Auch die Grundrenten steigen': 'Basic pensions rise too',
 'zum 1. Januar 2027': 'from 1 January 2027',
 'Rupien im Monat (gerundet)': 'rupees a month (rounded)',
 'Empfänger (mehr als)': 'recipients (more than)',
 'Die Reaktionen': 'The reactions',
 'Handelskammer MCCI': 'Chamber of commerce MCCI',
 'Eine erhebliche Last, vor allem für kleine und mittlere Betriebe. Sie fordert eine befristete Hilfe.': 'A '
                                                                                                         'substantial '
                                                                                                         'burden, '
                                                                                                         'especially '
                                                                                                         'for small '
                                                                                                         'and '
                                                                                                         'medium-sized '
                                                                                                         'businesses. '
                                                                                                         'It calls '
                                                                                                         'for '
                                                                                                         'temporary '
                                                                                                         'support.',
 'Gewerkschaftsbund CTSP': 'Union confederation CTSP',
 'Begrüßt, dass auch höhere Gehälter den Ausgleich erhalten.': 'Welcomes the fact that higher salaries also receive '
                                                               'the compensation.',
 'Die Warnung der CTSP': "The CTSP's warning",
 'CSG-Zulage': 'CSG allowance',
 'soll im Juni 2027 wegfallen': 'to be removed in June 2027',
 'im Monat bei Mindestlohn, nach Rechnung der CTSP': "a month on the minimum wage, by the CTSP's calculation",
 'Kleine Betriebe': 'Small businesses',
 'Bekommen sie Hilfe vom Staat?': 'Will they get help from the state?',
 'Was geschieht mit ihr im Juni 2027?': 'What will happen to it in June 2027?',
 'Gehaltsgrenze': 'Salary ceiling',
 'Bleibt es künftig beim Ausgleich für alle?': 'Will compensation for all remain?',
 'Offen bleibt': 'What remains open',
 'DOSSIER: LOHNAUSGLEICH · STAND 19.12.2026': 'EXPLAINER: SALARY COMPENSATION · AS OF 19 DEC 2026',
 'Alle Zahlen, Quellen und neue Meldungen': 'All figures, sources and the latest news',
 'ZUM DOSSIER': 'TO THE EXPLAINER',
 'Dossier': 'Explainer'}
UI_FR: dict[str, str] = {'Lohnausgleich 2027': 'Compensation salariale 2027',
 'für alle': 'pour tous',
 'BESCHLOSSEN AM 18. DEZEMBER 2026': 'DÉCIDÉ LE 18 DÉCEMBRE 2026',
 'Was ist das, und wie kommt er zustande?': "Qu'est-ce que c'est, et comment est-elle fixée ?",
 'STAND: 19. DEZEMBER 2026': 'SITUATION AU 19 DÉCEMBRE 2026',
 'Ein Ausgleich für die Teuerung': 'Une compensation pour la hausse des prix',
 'Preise steigen': 'Les prix montent',
 'Lohnausgleich': 'Compensation',
 'Kein Lohnabschluss im üblichen Sinn': 'Pas un accord salarial au sens habituel',
 'Arbeitsminister: Ausgleich für verlorene Kaufkraft, keine Gehaltsrevision': 'Ministre du Travail : une '
                                                                              'compensation pour la perte de pouvoir '
                                                                              "d'achat, pas une révision salariale",
 'Jedes Jahr dasselbe Verfahren': 'La même procédure chaque année',
 'Statistikamt nennt die Inflation': "L'institut de statistique annonce l'inflation",
 'Gewerkschaften und Arbeitgeber machen Vorschläge': 'Syndicats et patronat remettent leurs propositions',
 'Sitzung unter Vorsitz des Premierministers': 'Réunion présidée par le Premier ministre',
 'Der Ministerrat entscheidet': 'Le Conseil des ministres tranche',
 'Gilt ab Januar': "S'applique dès janvier",
 'ENDE NOVEMBER': 'FIN NOVEMBRE',
 'BIS ANFANG DEZEMBER': "JUSQU'À DÉBUT DÉCEMBRE",
 'DEZEMBER': 'DÉCEMBRE',
 'JANUAR': 'JANVIER',
 'Drei Streitfragen': 'Trois points de désaccord',
 'Die Zahl': 'Le chiffre',
 'Welche Zahl gilt für die Teuerung?': "Quel taux d'inflation ?",
 'Die Form': 'La forme',
 'Fester Betrag oder Prozentsatz?': 'Un montant fixe ou un pourcentage ?',
 'Die Grenze': 'Le plafond',
 'Bis zu welchem Gehalt wird gezahlt?': "Jusqu'à quel salaire est-elle versée ?",
 'Der Ausgleich der vergangenen Jahre': 'La compensation des dernières années',
 'RUPIEN IM MONAT': 'ROUPIES PAR MOIS',
 'HÖCHSTBETRAG (10 %)': 'MAXIMUM (10 %)',
 'NUR BIS 50.000 RUPIEN GRUNDGEHALT': "SEULEMENT JUSQU'À 50 000 ROUPIES DE SALAIRE DE BASE",
 'Der Ausgleich für 2026': 'La compensation pour 2026',
 'Beschäftigte': 'Salariés',
 '88 % der Arbeitnehmer': '88 % des employés',
 'Kosten im Jahr': 'Coût par an',
 'für Staat und Betriebe': "pour l'État et les entreprises",
 'Die Runde für 2027: Inflation mit 4,7 % veranschlagt': 'Le cycle 2027 : inflation estimée à 4,7 %',
 'Gewerkschaften': 'Syndicats',
 'Bezweifeln die Zahl. Sie fordern 1.200 bis 1.700 Rupien im Monat.': 'Contestent le chiffre. Ils réclament 1 200 à '
                                                                      '1 700 roupies par mois.',
 'Arbeitgeber': 'Patronat',
 'Mahnen zur Mäßigung und wollen die Grenze von 50.000 Rupien behalten.': 'Appelle à la modération et veut garder le '
                                                                          'plafond de 50 000 roupies.',
 'Mehr als die Inflationsrechnung': "Plus que le calcul de l'inflation",
 'Nach 4,7 % Inflation': "Selon 4,7 % d'inflation",
 'Beschlossen': 'Décidé',
 'des Mindestlohns von': 'du salaire minimum de',
 'Neu: für alle Beschäftigten': 'Nouveau : pour tous les salariés',
 'Öffentlicher Sektor': 'Secteur public',
 'Privater Sektor': 'Secteur privé',
 'Keine Gehaltsgrenze mehr': 'Plus de plafond salarial',
 'Die Vorschläge der Privatwirtschaft wurden nicht übernommen.': "Les propositions du secteur privé n'ont pas été "
                                                                 'retenues.',
 'Der Ausgleich für 2027': 'La compensation pour 2027',
 'öffentlicher und privater Sektor': 'secteurs public et privé',
 'davon 4,6 Mrd. in der Privatwirtschaft': 'dont 4,6 milliards pour le secteur privé',
 'Auch die Grundrenten steigen': 'Les pensions de base augmentent aussi',
 'zum 1. Januar 2027': 'au 1er janvier 2027',
 'Rupien im Monat (gerundet)': 'roupies par mois (arrondi)',
 'Empfänger (mehr als)': 'bénéficiaires (plus de)',
 'Die Reaktionen': 'Les réactions',
 'Handelskammer MCCI': 'Chambre de commerce MCCI',
 'Eine erhebliche Last, vor allem für kleine und mittlere Betriebe. Sie fordert eine befristete Hilfe.': 'Une charge '
                                                                                                         'conséquente, '
                                                                                                         'surtout '
                                                                                                         'pour les '
                                                                                                         'petites et '
                                                                                                         'moyennes '
                                                                                                         'entreprises. '
                                                                                                         'Elle '
                                                                                                         'demande '
                                                                                                         'une aide '
                                                                                                         'temporaire.',
 'Gewerkschaftsbund CTSP': 'Confédération syndicale CTSP',
 'Begrüßt, dass auch höhere Gehälter den Ausgleich erhalten.': 'Salue le fait que les salaires plus élevés reçoivent '
                                                               'aussi la compensation.',
 'Die Warnung der CTSP': "L'avertissement de la CTSP",
 'CSG-Zulage': 'Allocation CSG',
 'soll im Juni 2027 wegfallen': 'doit être supprimée en juin 2027',
 'im Monat bei Mindestlohn, nach Rechnung der CTSP': 'par mois au salaire minimum, selon les calculs de la CTSP',
 'Kleine Betriebe': 'Petites entreprises',
 'Bekommen sie Hilfe vom Staat?': "Recevront-elles une aide de l'État ?",
 'Was geschieht mit ihr im Juni 2027?': "Qu'adviendra-t-il d'elle en juin 2027 ?",
 'Gehaltsgrenze': 'Plafond salarial',
 'Bleibt es künftig beim Ausgleich für alle?': 'La compensation pour tous restera-t-elle ?',
 'Offen bleibt': 'Ce qui reste ouvert',
 'DOSSIER: LOHNAUSGLEICH · STAND 19.12.2026': 'DOSSIER : COMPENSATION SALARIALE · SITUATION AU 19.12.2026',
 'Alle Zahlen, Quellen und neue Meldungen': 'Tous les chiffres, les sources et les dernières informations',
 'ZUM DOSSIER': 'VERS LE DOSSIER',
 'Dossier': 'Dossier'}
UI: dict[str, dict[str, str]] = {'en': UI_EN, 'fr': UI_FR}

QUELLEN = [
    ('Défi Media – 1.000 Rupien für alle Beschäftigten, 735 Rupien für Rentner (18.12.2026)',
     'https://defimedia.info/compensation-salariale-rs-1000-pour-tous-les-salaries-et-rs-735-pour-les-pensionnes'),
    ('Défi Media – Handelskammer MCCI zur Belastung der Betriebe (18.12.2026)',
     'https://defimedia.info/compensation-salariale-de-rs-1000-elle-pesera-lourd-sur-les-entreprises-estime-la-mcci'),
    ('ION News – Warnung der CTSP (19.12.2026)',
     'https://ionnews.mu/compensation-salariale-2027-la-ctsp-alerte-sur-une-perte-potentielle-de-rs-1-255-par-mois-pour-les-salaries-au-salaire-minimum/'),
    ('Défi Media – Forderungen der Gewerkschaften (27.11.2026)',
     'https://defimedia.info/compensation-salariale-2027-les-syndicats-reclament-entre-rs-1-200-et-rs-1-700-les-employeurs-0'),
    ("L'Express/allAfrica – Ausgleich für 2026 (13.12.2025)", 'https://fr.allafrica.com/stories/202512130019.html'),
    ('ION News – Ausgleich für 2023 (3.12.2022)',
     'https://ionnews.mu/compensation-salariale-433-000-employes-recevront-rs-1-000-a-partir-de-janvier-2023/'),
    ('Le Mauricien – Ausgleich für 2024 (8.12.2023)',
     'https://www.lemauricien.com/actualites/societe/annee-electorale-2024-compensation-salariale-dans-la-fourchette-de-rs-1-500-a-rs-2-000/616237/'),
    ('Mauritius Revenue Authority – Ausgleich für 2025',
     'https://www.mra.mu/eservices1/financial-assistance/fa-to-employers-payment-of-salary-compensation-2025'),
]


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Vorschaubild-Grafik: Stapel Geldscheine mit Pfeil nach oben."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    c.set_source_rgb(*lv.NAVY)
    c.paint()
    x = breite - 300
    for i in range(3):
        geldschein(c, x - i * 26, 330 + i * 64, 360, 1.0)
    pfeil_hoch(c, x + 150, 260, 190, 1.0, GELB)
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Lohnausgleich', '2027: Was', 'beschlossen ist'],
           'zahl': '1.000', 'zahl_text': 'Rupien für alle', 'stand': 'STAND: DEZ. 2026', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Salary', 'compensation', '2027'],
           'zahl': 'Rs 1,000', 'zahl_text': 'for all employees', 'stand': 'AS OF DEC 2026', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Compensation', 'salariale', '2027'],
           'zahl': '1 000', 'zahl_text': 'roupies pour tous', 'stand': 'SITUATION : DÉC. 2026', 'foto': ''},
}

YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Lohnausgleich 2027 auf Mauritius: 1.000 Rupien für alle (Dez. 2026) | Gazet Morisyen erklärt',
        'text': ('Ab Januar 2027 erhalten alle Beschäftigten auf Mauritius einen Lohnausgleich von 1.000 Rupien im '
                 'Monat, ohne Gehaltsgrenze. Das hat der Ministerrat am 18. Dezember 2026 beschlossen. Wir erklären, '
                 'was der Lohnausgleich ist, wie er jedes Jahr zustande kommt, wie hoch er in den vergangenen Jahren '
                 'war, was er kostet und wie Arbeitgeber und Gewerkschaften reagieren.\n\n'
                 'Stand: 19. Dezember 2026. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Lohnausgleich', 'Compensation salariale', 'Löhne', 'Inflation', 'Mindestlohn',
                 'Erklärvideo', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Salary compensation 2027 in Mauritius: Rs 1,000 for all (Dec 2026) | Gazet Morisyen explains',
        'text': ('From January 2027, all employees in Mauritius will receive a salary compensation of Rs 1,000 a '
                 'month, with no salary ceiling. The Cabinet decided this on 18 December 2026. We explain what salary '
                 'compensation is, how it is set every year, how much it was in recent years, what it costs and how '
                 'employers and unions are reacting.\n\n'
                 'As of 19 December 2026. All figures, sources and latest news in our explainer:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'salary compensation', 'wages', 'inflation', 'minimum wage', 'explainer',
                 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Compensation salariale 2027 à Maurice : Rs 1 000 pour tous (déc. 2026) | Gazet Morisyen explique',
        'text': ('À partir de janvier 2027, tous les salariés de Maurice recevront une compensation salariale de '
                 '1 000 roupies par mois, sans plafond salarial. Le Conseil des ministres en a décidé le 18 décembre '
                 "2026. Nous expliquons ce qu'est la compensation salariale, comment elle est fixée chaque année, son "
                 'montant ces dernières années, son coût et les réactions du patronat et des syndicats.\n\n'
                 'Situation au 19 décembre 2026. Chiffres, sources et dernières informations dans notre dossier :\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'compensation salariale', 'salaires', 'inflation', 'salaire minimum',
                 'vidéo explicative', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
