"""
Lernvideo „Tourismus auf Mauritius: Wie steht die Branche da?“ (Dossier tourismus, Stand 28.12.2026).
Grundlage ist allein das Dossier. Gebaut mit dem Baukasten lernvideo.py; Zeichenhelfer teils aus lernvideos/strom.py
und lernvideos/inflation_rupie.py.
"""

from __future__ import annotations

import datetime as dt

import cairo
from PIL import Image

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import B, HELL, L, ROT, Szene, T, WASSER, leinwand, phase, runde_box, text, zahl_de, zu_pil
from lernvideos.dorfratswahlen import pfeil
from lernvideos.inflation_rupie import pz1, titel, zahl_karte, zahl_karten_texte
from lernvideos.strom import (GELB, GELB_PIL, MINT_PIL, ROT_PIL, absatz, etikett, kasten, passend, saeulen,
                              zwei_karten)

STAMM = 'lernvideo-tourismus'
STAND_DATUM = dt.date(2026, 12, 28)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/tourismus'

# Helmut (ElevenLabs) verkürzt manche Zahlen („74.200“ klang wie „7.200“, Jahreszahlen wie „2020“): ausgeschrieben
# übergeben, ebenso Dezimalzahlen mit zwei Nachkommastellen. Bild und Untertitel behalten die Ziffern.
ELEVENLABS_SPRECHEN = {'de': {
    '74.200': 'vierundsiebzigtausendzweihundert',
    '1,44': 'eins Komma vier vier', '1,38': 'eins Komma drei acht', '1,39': 'eins Komma drei neun',
    '2022': 'zweitausendzweiundzwanzig', '2023': 'zweitausenddreiundzwanzig', '2024': 'zweitausendvierundzwanzig',
    '2025': 'zweitausendfünfundzwanzig', '2026': 'zweitausendsechsundzwanzig', '2031': 'zweitausendeinunddreißig',
}}

# Einsatzzeiten der Grafiken je Szene (Sekunden ab Szenenbeginn, an der deutschen Tonspur); lernvideo.T bildet sie über
# ANKER auf EN/FR ab.
CUES: dict[int, list[float]] = {
    1: [0.5, 7.3, 11.2, 13.7],
    2: [0.5, 1.7, 2.5, 3.7, 4.5, 5.7, 10.3],
    3: [0.5, 4.3, 8.3, 12.2, 17.2],
    4: [0.5, 2.5, 6.8],
    5: [0.5, 3.2, 5.4],
    6: [0.5, 3.7, 9.3, 11.6],
    7: [0.5, 9.4, 10.5, 11.5, 11.9, 2.1],
    8: [0.5, 3.6, 11.6],
    9: [0.5, 4.1, 6.3, 8.6, 11.8],
    10: [0.5, 4.6, 6.4, 8.0, 11.0],
    11: [0.5, 1.9, 4.6, 8.9],
    12: [0.5, 0.9, 5.7, 11.6],
    14: [0.5, 3.3, 0.9, 4.1],
}


def Z(s: Szene, i: int) -> float:
    return T(s, CUES[s.nr][i])


def ganz(wert: float) -> str:
    return zahl_de(wert, 0)


def mrd(wert: float, stellen: int = 1) -> str:
    zahl = zahl_de(wert, stellen)
    if lv.SPRACHE == 'en':
        return f'Rs {zahl} bn'
    return f'{zahl} {"Md Rs" if lv.SPRACHE == "fr" else "Mrd. Rupien"}'


def drei_karten(t: float, s: Szene, kopfzeile: str, eintraege: list[tuple[str, str]], akzent=WASSER,
                fuss: str = '', fuss_cue: int = 0) -> Image.Image:
    """Drei Karten nebeneinander mit eigenen Einsatzzeiten (CUES 1 bis 3); optional eine Zeile darunter."""
    fl, c = leinwand()
    b, abstand = 520, 40
    x0 = (B - (3 * b + 2 * abstand)) / 2
    ps = [phase(t, Z(s, i + 1), 0.5) for i in range(3)]
    for i, p in enumerate(ps):
        kasten(c, x0 + i * (b + abstand), 320, b, 400, p, akzent)
    bild = zu_pil(fl)
    titel(bild, kopfzeile, t, Z(s, 0))
    for i, ((kopf, zeile), p) in enumerate(zip(eintraege, ps)):
        xm = x0 + i * (b + abstand) + b / 2
        passend(bild, (xm, 380), L(kopf), b - 60, 48, es.WEISS, 'ma', p)
        absatz(bild, xm, 490, L(zeile), b - 80, 36, es.HELLBLAU, p, 48)
    if fuss:
        passend(bild, (B / 2, 800), L(fuss), 1500, 44, GELB_PIL, 'ma', phase(t, Z(s, fuss_cue), 0.5))
    return bild


def flugzeug(c: cairo.Context, x: float, y: float, g: float, a: float, farbe=HELL) -> None:
    """Schlichtes Flugzeug von oben; x, y = Mitte, g = Länge."""
    if a <= 0:
        return
    c.save()
    c.set_source_rgba(*farbe, 0.95 * a)
    runde_box(c, x - g * 0.5, y - g * 0.06, g, g * 0.12, g * 0.06)
    c.fill()
    c.move_to(x - g * 0.05, y)
    c.line_to(x - g * 0.22, y - g * 0.42)
    c.line_to(x - g * 0.10, y - g * 0.42)
    c.line_to(x + g * 0.18, y)
    c.line_to(x - g * 0.10, y + g * 0.42)
    c.line_to(x - g * 0.22, y + g * 0.42)
    c.close_path()
    c.fill()
    c.move_to(x - g * 0.42, y)
    c.line_to(x - g * 0.50, y - g * 0.16)
    c.line_to(x - g * 0.44, y - g * 0.16)
    c.line_to(x - g * 0.34, y)
    c.line_to(x - g * 0.44, y + g * 0.16)
    c.line_to(x - g * 0.50, y + g * 0.16)
    c.close_path()
    c.fill()
    c.restore()


# ----------------------------------------------------------------- Szene 1: Titel

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, Z(s, 0), 0.6)
    p = phase(t, Z(s, 1), 0.6)
    flugzeug(c, 520, 300, 260, a, WASSER)
    kasten(c, 240, 420, 560, 320, p, WASSER)
    bild = zu_pil(fl)
    passend(bild, (520, 470), ganz(1436250), 480, 96, MINT_PIL, 'ma', p)
    passend(bild, (520, 630), L('Gäste im Jahr 2025'), 480, 38, es.HELLBLAU, 'ma', p, schrift=es.text_schrift)
    passend(bild, (900, 340), L('Tourismus auf Mauritius'), 800, 84, es.WEISS, 'la', a)
    passend(bild, (900, 470), L('Wie steht die Branche da?'), 800, 52, GELB_PIL, 'la', phase(t, Z(s, 2), 0.5))
    passend(bild, (904, 580), L('Einer der wichtigsten Devisenbringer'), 800, 40, es.WEISS, 'la', a,
            schrift=es.text_schrift)
    etikett(bild, (904, 700), 'STAND: ENDE DEZEMBER 2026', 26, es.HELLBLAU, phase(t, Z(s, 3), 0.6), 'la')
    return bild


# ----------------------------------------------------------------- Szene 2: wer vom Tourismus lebt

def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    namen = ['Hotels', 'Restaurants', 'Händler', 'Fahrer', 'Kleine Anbieter']
    b, abstand = 300, 24
    x0 = (B - (5 * b + 4 * abstand)) / 2
    ps = [phase(t, Z(s, i + 1), 0.5) for i in range(5)]
    for i, p in enumerate(ps):
        kasten(c, x0 + i * (b + abstand), 300, b, 150, p, WASSER)
    q = phase(t, Z(s, 6), 0.6)
    kasten(c, 460, 540, 1000, 300, q, GELB)
    bild = zu_pil(fl)
    titel(bild, 'Wer vom Tourismus lebt', t, Z(s, 0))
    for i, (name, p) in enumerate(zip(namen, ps)):
        passend(bild, (x0 + i * (b + abstand) + b / 2, 375), L(name), b - 40, 42, es.WEISS, 'mm', p)
    passend(bild, (B / 2, 580), f'{ganz(74200)} {L("Rupien")}', 900, 96, GELB_PIL, 'ma', q)
    passend(bild, (B / 2, 740), L('gab ein Gast 2025 im Schnitt aus'), 900, 40, es.HELLBLAU, 'ma', q,
            schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 3: Ankünfte 2022 bis 2025

def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('2022', 997290, False), ('2023', 1295410, False), ('2024', 1382177, False), ('2025', 1436250, True)]
    lage = saeulen(c, werte, [Z(s, 1), Z(s, 2), Z(s, 3), Z(s, 4)], t, 1650000, 360, 1560, 800, 480)
    bild = zu_pil(fl)
    titel(bild, 'Touristenankünfte pro Jahr', t, Z(s, 0))
    for (label, wert, hervor), (xm, yy, p) in zip(werte, lage):
        if p <= 0:
            continue
        text(bild, (xm, yy - 70), ganz(wert), es.titel_schrift(46), ROT_PIL if hervor else es.WEISS, 'ma', min(1, p * 2))
        text(bild, (xm, 830), label, es.mono(34, True), es.HELLBLAU, 'ma', min(1, p * 2))
    etikett(bild, (360, 250), 'NACH DER PANDEMIE', 26, es.HELLBLAU, phase(t, Z(s, 0), 0.5), 'la')
    return bild


# ----------------------------------------------------------------- Szene 4: Einnahmen 2025

def szene_04(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    p, q = phase(t, Z(s, 2), 0.6), phase(t, Z(s, 1), 0.5)
    kasten(c, 460, 380, 1000, 400, p, GELB)
    bild = zu_pil(fl)
    titel(bild, 'Die Einnahmen 2025', t, Z(s, 0))
    passend(bild, (B / 2, 270), L('Erstmals über 100 Milliarden Rupien'), 1500, 44, es.HELLBLAU, 'ma', q,
            schrift=es.text_schrift)
    passend(bild, (B / 2, 430), mrd(103.3), 900, 130, GELB_PIL, 'ma', p)
    passend(bild, (B / 2, 660), L('ein Rekord'), 900, 44, es.WEISS, 'ma', p, schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 5: verletzlich

def szene_05(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Ein verletzliches Geschäft',
                       [('Anreise', 'Fast alle Gäste kommen mit dem Flugzeug.'),
                        ('Krisen', 'Was weit weg geschieht, wirkt rasch bis auf die Insel.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


# ----------------------------------------------------------------- Szene 6: das Jahr 2026

def szene_06(t: float, s: Szene) -> Image.Image:
    return drei_karten(t, s, 'Das Jahr 2026',
                       [('Ende Februar', 'Der Konflikt im Nahen Osten beginnt und stört Flugverbindungen.'),
                        ('Zweites Quartal', 'Schwächer als im Vorjahr.'),
                        ('Ab Juli', 'Die Zahlen steigen wieder.')], ROT)


# ----------------------------------------------------------------- Szene 7: Märkte

def szene_07(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    maerkte = [('Frankreich', 318880, 1), ('Großbritannien', 135789, 2), ('Deutschland', 129528, 3),
               ('La Réunion', 123690, 4), ('Südafrika', 108056, 4)]
    x0, breite, y0, h, abstand = 620, 900, 300, 64, 28
    ps = []
    for i, (_n, wert, cue) in enumerate(maerkte):
        p = phase(t, Z(s, cue) + (0.3 if i == 4 else 0), 0.7)
        ps.append(p)
        if p > 0:
            c.set_source_rgba(*(ROT if i == 0 else WASSER), 0.95)
            runde_box(c, x0, y0 + i * (h + abstand), breite * wert / 330000 * p + 0.01, h, 10)
            c.fill()
    bild = zu_pil(fl)
    titel(bild, 'Die wichtigsten Märkte 2026', t, Z(s, 0))
    for i, ((name, wert, _c), p) in enumerate(zip(maerkte, ps)):
        y = y0 + i * (h + abstand) + h / 2
        passend(bild, (x0 - 30, y), L(name), 360, 40, es.WEISS, 'rm', min(1, p * 2))
        text(bild, (x0 + breite * wert / 330000 + 24, y), ganz(wert), es.mono(30, True), es.HELLBLAU, 'lm',
             min(1, p * 2))
    etikett(bild, (B / 2, 250), 'ANKÜNFTE BIS 15. DEZEMBER', 26, es.HELLBLAU, phase(t, Z(s, 1), 0.5))
    passend(bild, (B / 2, 800), L('Werbung jetzt stärker in Indien, Südafrika und La Réunion'), 1600, 42, GELB_PIL,
            'ma', phase(t, Z(s, 5), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 8: Stand bis 15. Dezember

def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    teile: list = []
    zahl_karte(c, teile, 560, 340, 700, 420, phase(t, Z(s, 1), 0.5), WASSER, ganz(1392402),
               'Ankünfte bis 15. Dezember, 3,8 % mehr als im Vorjahr', MINT_PIL)
    zahl_karte(c, teile, 1360, 340, 700, 420, phase(t, Z(s, 2), 0.5), ROT, pz1(3.4, '− '),
               'Erste Dezemberhälfte, weniger Gäste als ein Jahr zuvor', ROT_PIL)
    bild = zu_pil(fl)
    titel(bild, 'Wo steht 2026?', t, Z(s, 0))
    zahl_karten_texte(bild, teile, 92)
    return bild


# ----------------------------------------------------------------- Szene 9: Einnahmen Januar bis Oktober

def szene_09(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('2025', 81.18, False), ('2026', 94.52, True)]
    lage = saeulen(c, werte, [Z(s, 1), Z(s, 2)], t, 115, 300, 1000, 780, 440)
    q = phase(t, Z(s, 3), 0.5)
    kasten(c, 1100, 380, 560, 280, q, GELB)
    bild = zu_pil(fl)
    titel(bild, 'Die Einnahmen wachsen schneller', t, Z(s, 0))
    for (label, wert, hervor), (xm, yy, p) in zip(werte, lage):
        if p <= 0:
            continue
        kurz = f'Rs {zahl_de(wert, 1)} bn' if lv.SPRACHE == 'en' else f'{zahl_de(wert, 1)} {"Md" if lv.SPRACHE == "fr" else "Mrd."}'
        text(bild, (xm, yy - 80), kurz, es.titel_schrift(48), GELB_PIL if hervor else es.WEISS, 'ma', min(1, p * 2))
        text(bild, (xm, 805), label, es.mono(34, True), es.HELLBLAU, 'ma', min(1, p * 2))
    etikett(bild, (300, 250), 'JANUAR BIS OKTOBER, IN RUPIEN', 26, es.HELLBLAU, phase(t, Z(s, 1), 0.5), 'la')
    passend(bild, (1380, 420), pz1(16.4, '+ '), 480, 110, GELB_PIL, 'ma', q)
    passend(bild, (1380, 580), L('gegenüber dem Vorjahr'), 480, 36, es.HELLBLAU, 'ma', q, schrift=es.text_schrift)
    passend(bild, (B / 2, 880), L('Hotelverband: Wechselkurs und Kosten mitrechnen'), 1600, 40, MINT_PIL, 'ma',
            phase(t, Z(s, 4), 0.5))
    return bild


# ----------------------------------------------------------------- Szenen 10 bis 12: Politik, Verband, Plan

def szene_10(t: float, s: Szene) -> Image.Image:
    return drei_karten(t, s, 'Was der Tourismusminister will',
                       [('Plan B', 'Für Krisen von außen.'),
                        ('Wertschöpfung', 'Mehr davon soll im Land bleiben.'),
                        ('Bezahlung', 'Bessere Löhne in den Hotels.')], WASSER,
                       'Qualität soll mehr zählen als die Zahl der Ankünfte', 4)


def szene_11(t: float, s: Szene) -> Image.Image:
    return drei_karten(t, s, 'Was der Hotelverband AHRIM fordert',
                       [('Abgaben', 'Berechenbare Regeln.'),
                        ('Unterkünfte', 'Informelle Angebote erfassen und regulieren.'),
                        ('Wasser', 'Selbstverpflichtung zum Wassersparen.')], GELB)


def szene_12(t: float, s: Szene) -> Image.Image:
    return drei_karten(t, s, 'Der Plan für die nächsten Jahre',
                       [('Aktionsplan 2026–31', 'Gestützt auf ein Zehnjahreskonzept der Weltbank.'),
                        ('Neue Schwerpunkte', 'Kultur, Erbe und Ausflüge ins Inselinnere.'),
                        ('Neue Flüge', 'Erster Direktflug aus Usbekistan am 26. Dezember.')], WASSER)


# ----------------------------------------------------------------- Szene 13: offene Fragen

def szene_13(t: float, s: Szene) -> Image.Image:
    return lv.karten(t, s, [('Jahreszahl 2026', 'Werden es knapp 1,5 Millionen Gäste?'),
                            ('Aktionsplan', 'Wann liegt er fertig vor?'),
                            ('Dürre und Strom', 'Wie trifft das Hotels und Gäste?')],
                     L('Offen bleibt'), fragen=True)


# ----------------------------------------------------------------- Szene 14: Abspann

def szene_14(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    bild = zu_pil(fl)
    a = phase(t, Z(s, 0), 0.6)
    if a > 0:
        logo = es.logo_weiss(150)
        logo.putalpha(logo.getchannel('A').point(lambda v: round(v * a)))
        bild.paste(logo, (260, 300), logo)
    text(bild, (440, 330), 'gazet.morisyen.de', es.titel_schrift(96), deckkraft=a)
    passend(bild, (444, 460), L('DOSSIER: TOURISMUS · STAND 28.12.2026'), 880, 30, es.HELLBLAU, 'la',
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
    Szene(1, 'Der Tourismus ist einer der wichtigsten Devisenbringer von Mauritius. 2025 kamen rund 1,44 Millionen '
             'Gäste. Wie steht die Branche heute da? Stand: Ende Dezember 2026.', 'Statistics Mauritius', szene_01,
          pause_nach=1.4),
    Szene(2, 'Vom Tourismus leben Hotels und Restaurants, aber auch Händler, Fahrer und viele kleine Anbieter. Im '
             'Schnitt gab ein Gast 2025 rund 74.200 Rupien aus.', 'Statistics Mauritius', szene_02),
    Szene(3, 'Nach der Pandemie erholte sich das Geschäft schnell. 2022 kamen knapp eine Million Gäste, 2023 rund 1,3 '
             'Millionen und 2024 rund 1,38 Millionen. 2025 waren es 1,44 Millionen.', 'Statistics Mauritius',
          szene_03),
    Szene(4, 'Im selben Jahr überschritten die Einnahmen erstmals 100 Milliarden Rupien. Am Ende waren es rund 103 '
             'Milliarden, ein Rekord.', 'Le Mauricien', szene_04, pause_nach=1.4),
    Szene(5, 'Das Geschäft ist aber verletzlich. Fast alle Gäste kommen mit dem Flugzeug, und Krisen weit weg wirken '
             'rasch bis auf die Insel.', 'Dossier', szene_05),
    Szene(6, 'Das zeigte sich 2026. Ende Februar begann der Konflikt im Nahen Osten und störte Flugverbindungen. Das '
             'zweite Quartal war schwächer, ab Juli stiegen die Zahlen wieder.', 'Le Mauricien', szene_06),
    Szene(7, 'Die Werbung wurde stärker auf nähere Märkte ausgerichtet, etwa Indien, Südafrika und La Réunion. Die '
             'meisten Gäste kommen weiterhin aus Frankreich, vor Großbritannien und Deutschland.',
          'Statistics Mauritius (Défi Media)', szene_07),
    Szene(8, 'Bis zum 15. Dezember wurden 1,39 Millionen Ankünfte gezählt, 3,8 Prozent mehr als ein Jahr zuvor. In '
             'der ersten Dezemberhälfte kamen allerdings 3,4 Prozent weniger Gäste.', 'Défi Media', szene_08,
          pause_nach=1.4),
    Szene(9, 'Die Einnahmen wuchsen kräftiger als die Ankünfte. Von Januar bis Oktober waren es 94,5 Milliarden '
             'Rupien, 16,4 Prozent mehr. Der Präsident des Hotelverbands mahnt, dabei Wechselkurs und Kosten '
             'mitzurechnen.', 'News Moris', szene_09),
    Szene(10, 'Was will die Politik? Der Tourismusminister will einen Plan B für Krisen, mehr Wertschöpfung im Land '
              'und bessere Bezahlung in den Hotels. Qualität soll mehr zählen als die Zahl der Ankünfte.',
          'Le Mauricien, Défi Media', szene_10),
    Szene(11, 'Der Hotelverband fordert berechenbare Regeln bei Abgaben. Informelle Unterkünfte sollen erfasst und '
              'reguliert werden. Außerdem kündigt er eine Selbstverpflichtung zum Wassersparen an.', 'Le Mauricien',
          szene_11),
    Szene(12, 'Für die nächsten Jahre entsteht ein Aktionsplan bis 2031. Kultur, Erbe und Ausflüge ins Inselinnere '
              'sollen mehr Gewicht bekommen. Neue Flugverbindungen sollen weitere Märkte erschließen, zuletzt kam der '
              'erste Direktflug aus Usbekistan.', 'Le Mauricien, Défi Media', szene_12),
    Szene(13, 'Erreicht die Insel 2026 die erwarteten knapp 1,5 Millionen Gäste? Wann liegt der fertige Aktionsplan '
              'vor? Und wie wirken sich Dürre und Stromengpässe auf Hotels und Gäste aus?', 'Dossier', szene_13,
          pause_nach=1.4),
    Szene(14, 'Alle Zahlen, Quellen und neue Meldungen finden Sie im Dossier auf gazet.morisyen.de.', '', szene_14,
          pause_nach=2.5),
]

TEXT_EN: dict[int, str] = {
    1: 'Tourism is one of the most important sources of foreign currency for Mauritius. In 2025, around 1.44 million '
       'visitors came. How is the industry doing today? As of the end of December 2026.',
    2: 'Hotels and restaurants live off tourism, but so do traders, drivers and many small providers. On average, a '
       'visitor spent around 74,200 rupees in 2025.',
    3: 'After the pandemic, business recovered quickly. In 2022, just under one million visitors came, in 2023 around '
       '1.3 million and in 2024 around 1.38 million. In 2025, the figure was 1.44 million.',
    4: 'In the same year, earnings passed 100 billion rupees for the first time. In the end, they came to around 103 '
       'billion, a record.',
    5: 'But the business is vulnerable. Almost all visitors arrive by plane, and crises far away are quickly felt on '
       'the island.',
    6: 'This became clear in 2026. At the end of February, the conflict in the Middle East began and disrupted '
       'flights. The second quarter was weaker, and from July the numbers rose again.',
    7: 'Promotion was shifted towards markets closer by, such as India, South Africa and Reunion Island. Most visitors '
       'still come from France, followed by Britain and Germany.',
    8: 'By the 15th of December, 1.39 million arrivals had been counted, 3.8 percent more than a year earlier. In the '
       'first half of December, however, 3.4 percent fewer visitors came.',
    9: 'Earnings grew faster than arrivals. From January to October, they came to 94.5 billion rupees, 16.4 percent '
       'more. The president of the hotel association warns that the exchange rate and costs must be taken into '
       'account.',
    10: 'What do policymakers want? The tourism minister wants a plan B for crises, more value created in the '
        'country, and better pay in hotels. Quality should count for more than the number of arrivals.',
    11: 'The hotel association is calling for predictable rules on levies. Informal accommodation should be '
        'registered and regulated. It has also announced a voluntary commitment to save water.',
    12: 'For the coming years, an action plan running to 2031 is being drawn up. Culture, heritage and trips inland '
        'are to be given more weight. New air links are meant to open up further markets, most recently the first '
        'direct flight from Uzbekistan.',
    13: 'Will the island reach the expected figure of almost 1.5 million visitors in 2026? When will the finished '
        'action plan be ready? And how will drought and power shortages affect hotels and visitors?',
    14: 'You will find all figures, sources and the latest news in our explainer at gazet.morisyen.de.',
}

TEXT_FR: dict[int, str] = {
    1: "Le tourisme est l'une des principales sources de devises de Maurice. En 2025, environ 1,44 million de "
       "visiteurs sont venus. Où en est le secteur aujourd'hui ? Situation à la fin décembre 2026.",
    2: "Les hôtels et les restaurants vivent du tourisme, mais aussi les commerçants, les chauffeurs et de nombreux "
       "petits prestataires. En moyenne, un visiteur a dépensé environ 74 200 roupies en 2025.",
    3: "Après la pandémie, l'activité s'est vite redressée. En 2022, un peu moins d'un million de visiteurs sont "
       "venus, en 2023 environ 1,3 million et en 2024 environ 1,38 million. En 2025, ils étaient 1,44 million.",
    4: "La même année, les recettes ont dépassé pour la première fois 100 milliards de roupies. Au final, elles ont "
       "atteint environ 103 milliards, un record.",
    5: "Mais le secteur est vulnérable. Presque tous les visiteurs arrivent en avion, et les crises lointaines se font "
       "vite sentir sur l'île.",
    6: "On l'a vu en 2026. Fin février, le conflit au Moyen-Orient a commencé et a perturbé les liaisons aériennes. Le "
       "deuxième trimestre a été plus faible, puis les chiffres sont repartis à la hausse à partir de juillet.",
    7: "La promotion a été réorientée vers des marchés plus proches, comme l'Inde, l'Afrique du Sud et La Réunion. La "
       "plupart des visiteurs viennent toujours de France, devant le Royaume-Uni et l'Allemagne.",
    8: "Au 15 décembre, 1,39 million d'arrivées avaient été enregistrées, soit 3,8 pour cent de plus qu'un an plus "
       "tôt. Dans la première moitié de décembre, toutefois, il y a eu 3,4 pour cent de visiteurs en moins.",
    9: "Les recettes ont progressé plus vite que les arrivées. De janvier à octobre, elles ont atteint 94,5 milliards "
       "de roupies, soit 16,4 pour cent de plus. Le président de l'association des hôteliers rappelle qu'il faut "
       "tenir compte du taux de change et des coûts.",
    10: "Que veulent les responsables politiques ? Le ministre du Tourisme veut un plan B face aux crises, davantage "
        "de valeur créée dans le pays et de meilleurs salaires dans les hôtels. La qualité doit compter davantage que "
        "le nombre d'arrivées.",
    11: "L'association des hôteliers réclame des règles prévisibles pour les prélèvements. Les hébergements informels "
        "doivent être recensés et encadrés. Elle annonce aussi un engagement volontaire pour économiser l'eau.",
    12: "Pour les prochaines années, un plan d'action allant jusqu'en 2031 est en préparation. La culture, le "
        "patrimoine et les excursions à l'intérieur de l'île doivent prendre plus de place. De nouvelles liaisons "
        "aériennes doivent ouvrir d'autres marchés, avec dernièrement le premier vol direct depuis l'Ouzbékistan.",
    13: "L'île atteindra-t-elle en 2026 le chiffre attendu de près de 1,5 million de visiteurs ? Quand le plan "
        "d'action définitif sera-t-il prêt ? Et quel effet la sécheresse et les pénuries d'électricité auront-elles "
        "sur les hôtels et les visiteurs ?",
    14: "Vous trouverez tous les chiffres, les sources et les dernières informations dans notre dossier sur "
        "gazet.morisyen.de.",
}

TEXTE: dict[str, dict[int, str]] = {'en': TEXT_EN, 'fr': TEXT_FR}

ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('rund', 'around', '')],
    2: [('Hotels', '', 'hôtels'), ('Restaurants', 'restaurants', 'restaurants'), ('Händler', 'traders', 'commerçants'),
        ('Fahrer', 'drivers', 'chauffeurs'), ('kleine', 'small', 'petits'), ('rund', 'around', 'environ')],
    3: [('2023', '2023', '2023'), ('2024', '2024', '2024')],
    4: [('erstmals', 'first', 'première'), ('rund', 'around', 'environ')],
    5: [('Flugzeug', 'plane', 'avion')],
    6: [('ab', 'from', 'puis')],
    7: [('nähere', 'markets', 'marchés'), ('Frankreich', 'France', 'France'), ('Großbritannien', 'Britain', 'Royaume'),
        ('Deutschland', 'Germany', 'Allemagne')],
    8: [('Millionen', 'million', 'million'), ('allerdings', 'however', 'toutefois')],
    9: [('94', '94', '94'), ('16', '16', '16')],
    10: [('Plan', 'plan', 'plan'), ('mehr', 'more', 'davantage'), ('bessere', 'better', 'meilleurs')],
    11: [('berechenbare', 'predictable', 'règles')],
    14: [('im', 'in', 'dans')],
}

UI_EN: dict[str, str] = {
    'Gäste im Jahr 2025': 'visitors in 2025', 'Tourismus auf Mauritius': 'Tourism in Mauritius',
    'Wie steht die Branche da?': 'How is the industry doing?',
    'Einer der wichtigsten Devisenbringer': 'A key source of foreign currency',
    'STAND: ENDE DEZEMBER 2026': 'AS OF THE END OF DECEMBER 2026',
    'Hotels': 'Hotels', 'Restaurants': 'Restaurants', 'Händler': 'Traders', 'Fahrer': 'Drivers',
    'Kleine Anbieter': 'Small providers', 'Wer vom Tourismus lebt': 'Who lives off tourism', 'Rupien': 'rupees',
    'gab ein Gast 2025 im Schnitt aus': 'spent per visitor on average in 2025',
    'Touristenankünfte pro Jahr': 'Tourist arrivals per year', 'NACH DER PANDEMIE': 'AFTER THE PANDEMIC',
    'Die Einnahmen 2025': 'Earnings in 2025',
    'Erstmals über 100 Milliarden Rupien': 'Above 100 billion rupees for the first time', 'ein Rekord': 'a record',
    'Ein verletzliches Geschäft': 'A vulnerable business', 'Anreise': 'Getting there',
    'Fast alle Gäste kommen mit dem Flugzeug.': 'Almost all visitors arrive by plane.',
    'Krisen': 'Crises', 'Was weit weg geschieht, wirkt rasch bis auf die Insel.':
        'What happens far away is quickly felt on the island.',
    'Das Jahr 2026': 'The year 2026', 'Ende Februar': 'End of February',
    'Der Konflikt im Nahen Osten beginnt und stört Flugverbindungen.':
        'The conflict in the Middle East begins and disrupts flights.',
    'Zweites Quartal': 'Second quarter', 'Schwächer als im Vorjahr.': 'Weaker than a year earlier.',
    'Ab Juli': 'From July', 'Die Zahlen steigen wieder.': 'The numbers rise again.',
    'Frankreich': 'France', 'Großbritannien': 'United Kingdom', 'Deutschland': 'Germany', 'La Réunion': 'Reunion',
    'Südafrika': 'South Africa', 'Die wichtigsten Märkte 2026': 'The main markets in 2026',
    'ANKÜNFTE BIS 15. DEZEMBER': 'ARRIVALS UP TO 15 DECEMBER',
    'Werbung jetzt stärker in Indien, Südafrika und La Réunion':
        'Promotion now focused more on India, South Africa and Reunion',
    'Ankünfte bis 15. Dezember, 3,8 % mehr als im Vorjahr': 'arrivals up to 15 December, 3.8% more than a year earlier',
    'Erste Dezemberhälfte, weniger Gäste als ein Jahr zuvor': 'first half of December, fewer visitors than a year earlier',
    'Wo steht 2026?': 'Where does 2026 stand?',
    'Die Einnahmen wachsen schneller': 'Earnings are growing faster', 'JANUAR BIS OKTOBER, IN RUPIEN': 'JANUARY TO OCTOBER, IN RUPEES',
    'gegenüber dem Vorjahr': 'compared with a year earlier',
    'Hotelverband: Wechselkurs und Kosten mitrechnen': 'Hotel association: take the exchange rate and costs into account',
    'Was der Tourismusminister will': 'What the tourism minister wants',
    'Plan B': 'Plan B', 'Für Krisen von außen.': 'For crises from outside.',
    'Wertschöpfung': 'Value created', 'Mehr davon soll im Land bleiben.': 'More of it should stay in the country.',
    'Bezahlung': 'Pay', 'Bessere Löhne in den Hotels.': 'Better wages in hotels.',
    'Qualität soll mehr zählen als die Zahl der Ankünfte': 'Quality should count for more than the number of arrivals',
    'Was der Hotelverband AHRIM fordert': 'What the hotel association AHRIM wants',
    'Abgaben': 'Levies', 'Berechenbare Regeln.': 'Predictable rules.',
    'Unterkünfte': 'Accommodation', 'Informelle Angebote erfassen und regulieren.':
        'Register and regulate informal offers.',
    'Wasser': 'Water', 'Selbstverpflichtung zum Wassersparen.': 'A voluntary commitment to save water.',
    'Der Plan für die nächsten Jahre': 'The plan for the coming years',
    'Aktionsplan 2026–31': 'Action plan 2026–31',
    'Gestützt auf ein Zehnjahreskonzept der Weltbank.': 'Based on a ten-year strategy by the World Bank.',
    'Neue Schwerpunkte': 'New priorities', 'Kultur, Erbe und Ausflüge ins Inselinnere.':
        'Culture, heritage and trips inland.',
    'Neue Flüge': 'New flights', 'Erster Direktflug aus Usbekistan am 26. Dezember.':
        'First direct flight from Uzbekistan on 26 December.',
    'Jahreszahl 2026': 'The 2026 total', 'Werden es knapp 1,5 Millionen Gäste?': 'Will it be almost 1.5 million visitors?',
    'Aktionsplan': 'Action plan', 'Wann liegt er fertig vor?': 'When will it be ready?',
    'Dürre und Strom': 'Drought and power', 'Wie trifft das Hotels und Gäste?': 'How will hotels and visitors be affected?',
    'Offen bleibt': 'Still open',
    'DOSSIER: TOURISMUS · STAND 28.12.2026': 'EXPLAINER: TOURISM · AS OF 28 DEC 2026',
    'Alle Zahlen, Quellen und neue Meldungen': 'All figures, sources and the latest news',
    'ZUM DOSSIER': 'TO THE EXPLAINER', 'Dossier': 'Explainer',
}

UI_FR: dict[str, str] = {
    'Gäste im Jahr 2025': 'visiteurs en 2025', 'Tourismus auf Mauritius': 'Le tourisme à Maurice',
    'Wie steht die Branche da?': 'Où en est le secteur ?',
    'Einer der wichtigsten Devisenbringer': "L'une des principales sources de devises",
    'STAND: ENDE DEZEMBER 2026': 'SITUATION À LA FIN DÉCEMBRE 2026',
    'Hotels': 'Hôtels', 'Restaurants': 'Restaurants', 'Händler': 'Commerçants', 'Fahrer': 'Chauffeurs',
    'Kleine Anbieter': 'Petits prestataires', 'Wer vom Tourismus lebt': 'Qui vit du tourisme', 'Rupien': 'roupies',
    'gab ein Gast 2025 im Schnitt aus': 'dépensées en moyenne par visiteur en 2025',
    'Touristenankünfte pro Jahr': 'Arrivées de touristes par an', 'NACH DER PANDEMIE': 'APRÈS LA PANDÉMIE',
    'Die Einnahmen 2025': 'Les recettes en 2025',
    'Erstmals über 100 Milliarden Rupien': 'Pour la première fois plus de 100 milliards de roupies',
    'ein Rekord': 'un record',
    'Ein verletzliches Geschäft': 'Un secteur vulnérable', 'Anreise': 'Le voyage',
    'Fast alle Gäste kommen mit dem Flugzeug.': 'Presque tous les visiteurs arrivent en avion.',
    'Krisen': 'Les crises', 'Was weit weg geschieht, wirkt rasch bis auf die Insel.':
        "Ce qui se passe au loin se fait vite sentir sur l'île.",
    'Das Jahr 2026': "L'année 2026", 'Ende Februar': 'Fin février',
    'Der Konflikt im Nahen Osten beginnt und stört Flugverbindungen.':
        'Le conflit au Moyen-Orient commence et perturbe les liaisons aériennes.',
    'Zweites Quartal': 'Deuxième trimestre', 'Schwächer als im Vorjahr.': "Plus faible qu'un an plus tôt.",
    'Ab Juli': 'Dès juillet', 'Die Zahlen steigen wieder.': 'Les chiffres repartent à la hausse.',
    'Frankreich': 'France', 'Großbritannien': 'Royaume-Uni', 'Deutschland': 'Allemagne', 'La Réunion': 'La Réunion',
    'Südafrika': 'Afrique du Sud', 'Die wichtigsten Märkte 2026': 'Les principaux marchés en 2026',
    'ANKÜNFTE BIS 15. DEZEMBER': "ARRIVÉES JUSQU'AU 15 DÉCEMBRE",
    'Werbung jetzt stärker in Indien, Südafrika und La Réunion':
        "Promotion renforcée en Inde, en Afrique du Sud et à La Réunion",
    'Ankünfte bis 15. Dezember, 3,8 % mehr als im Vorjahr': "arrivées au 15 décembre, 3,8 % de plus qu'un an plus tôt",
    'Erste Dezemberhälfte, weniger Gäste als ein Jahr zuvor': "première moitié de décembre, moins de visiteurs qu'un an plus tôt",
    'Wo steht 2026?': 'Où en est 2026 ?',
    'Die Einnahmen wachsen schneller': 'Les recettes progressent plus vite', 'JANUAR BIS OKTOBER, IN RUPIEN': 'JANVIER À OCTOBRE, EN ROUPIES',
    'gegenüber dem Vorjahr': "par rapport à l'an dernier",
    'Hotelverband: Wechselkurs und Kosten mitrechnen': 'Hôteliers : tenir compte du taux de change et des coûts',
    'Was der Tourismusminister will': 'Ce que veut le ministre du Tourisme',
    'Plan B': 'Plan B', 'Für Krisen von außen.': 'Face aux crises extérieures.',
    'Wertschöpfung': 'Valeur créée', 'Mehr davon soll im Land bleiben.': 'Davantage doit rester dans le pays.',
    'Bezahlung': 'Salaires', 'Bessere Löhne in den Hotels.': 'De meilleurs salaires dans les hôtels.',
    'Qualität soll mehr zählen als die Zahl der Ankünfte': "La qualité doit compter davantage que le nombre d'arrivées",
    'Was der Hotelverband AHRIM fordert': "Ce que demande l'AHRIM, l'association des hôteliers",
    'Abgaben': 'Prélèvements', 'Berechenbare Regeln.': 'Des règles prévisibles.',
    'Unterkünfte': 'Hébergements', 'Informelle Angebote erfassen und regulieren.':
        'Recenser et encadrer les offres informelles.',
    'Wasser': 'Eau', 'Selbstverpflichtung zum Wassersparen.': "Engagement volontaire pour économiser l'eau.",
    'Der Plan für die nächsten Jahre': 'Le plan pour les prochaines années',
    'Aktionsplan 2026–31': "Plan d'action 2026-31",
    'Gestützt auf ein Zehnjahreskonzept der Weltbank.': 'Fondé sur une stratégie décennale de la Banque mondiale.',
    'Neue Schwerpunkte': 'Nouvelles priorités', 'Kultur, Erbe und Ausflüge ins Inselinnere.':
        "Culture, patrimoine et excursions à l'intérieur de l'île.",
    'Neue Flüge': 'Nouveaux vols', 'Erster Direktflug aus Usbekistan am 26. Dezember.':
        "Premier vol direct depuis l'Ouzbékistan le 26 décembre.",
    'Jahreszahl 2026': 'Le total 2026', 'Werden es knapp 1,5 Millionen Gäste?': 'Près de 1,5 million de visiteurs ?',
    'Aktionsplan': "Plan d'action", 'Wann liegt er fertig vor?': 'Quand sera-t-il prêt ?',
    'Dürre und Strom': 'Sécheresse et électricité', 'Wie trifft das Hotels und Gäste?': 'Quel effet sur les hôtels ?',
    'Offen bleibt': 'Ce qui reste ouvert',
    'DOSSIER: TOURISMUS · STAND 28.12.2026': 'DOSSIER : TOURISME · SITUATION AU 28.12.2026',
    'Alle Zahlen, Quellen und neue Meldungen': 'Tous les chiffres, les sources et les dernières informations',
    'ZUM DOSSIER': 'VERS LE DOSSIER', 'Dossier': 'Dossier',
}
UI: dict[str, dict[str, str]] = {'en': UI_EN, 'fr': UI_FR}

QUELLEN = [
    ('Statistics Mauritius – Digest of Tourism Statistics 2025',
     'https://statsmauritius.govmu.org/Documents/Statistics/Digests/Tourism/Digest_Tourism_Yr25_290926.xlsx'),
    ('Statistics Mauritius – Survey of Inbound Tourism 2025',
     'https://statsmauritius.govmu.org/Documents/Statistics/By_Subject/Tourism/SIT/2025/SIT_Yr25_310726.pdf'),
    ('Le Mauricien – Einnahmen 2025',
     'https://www.lemauricien.com/actualites/economie/recettes-touristiques-rs-1033-milliards-un-record-historique/698726/'),
    ('News Moris – Einnahmen Januar bis Oktober 2026',
     'https://newsmoris.com/mauritius-tourism-receipts-surge-16-4-to-rs-94-52-billion-in-first-10-months-of-2026/'),
    ('Défi Media – Ankünfte bis 15. Dezember 2026',
     'https://defimedia.info/tourisme-maurice-franchit-le-cap-des-139-million-darrivees-au-15-decembre'),
    ('Le Mauricien – Jahresversammlung der AHRIM',
     'https://www.lemauricien.com/actualites/societe/lag-de-lahrim-tourisme-des-records-en-vue-mais-des-defis-pressants-pour-lhotellerie/723328/'),
    ('Défi Media – Plan B des Tourismusministers',
     'https://defimedia.info/tourisme-richard-duval-appelle-un-plan-b-face-aux-crises-internationales'),
    ('Le Mauricien – Aktionsplan 2026–31',
     'https://www.lemauricien.com/actualites/economie/tourisme-plan-daction-un-nouveau-cap-pour-accroitre-la-competitivite-de-maurice/724527/'),
    ('Le Mauricien – Prognose von Statistics Mauritius',
     'https://www.lemauricien.com/le-mauricien/economie-previsions-de-statistics-mauritius-ralentissement-a-3-de-la-croissance-en-2026/726504/'),
    ('Défi Media – erster Direktflug aus Usbekistan',
     'https://defimedia.info/aviation-maurice-ouvre-une-nouvelle-porte-vers-lasie-centrale'),
]


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Vorschaubild-Grafik: Flugzeug über vier steigenden Säulen."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    c.set_source_rgb(*lv.NAVY)
    c.paint()
    x0, basis = breite - 420, 610
    for i, (wert, farbe) in enumerate([(0.997, WASSER), (1.295, WASSER), (1.382, WASSER), (1.436, ROT)]):
        h = wert * 250
        c.set_source_rgba(*farbe, 0.95)
        runde_box(c, x0 + i * 95, basis - h, 72, h, 10)
        c.fill()
    flugzeug(c, x0 + 170, 150, 230, 1.0, GELB)
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Tourismus:', 'Wie steht die', 'Branche da?'],
           'zahl': '1,44 Mio.', 'zahl_text': 'Gäste im Jahr 2025', 'stand': 'STAND: DEZ. 2026', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Tourism:', 'how is the', 'industry doing?'],
           'zahl': '1.44 m', 'zahl_text': 'visitors in 2025', 'stand': 'AS OF DEC 2026', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Tourisme :', 'où en est', 'le secteur ?'],
           'zahl': '1,44 M', 'zahl_text': 'de visiteurs en 2025', 'stand': 'SITUATION : DÉC. 2026', 'foto': ''},
}

YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Tourismus auf Mauritius: Wie steht die Branche da? (Dez. 2026) | Gazet Morisyen erklärt',
        'text': ('2025 kamen rund 1,44 Millionen Gäste nach Mauritius, die Einnahmen lagen erstmals über 100 '
                 'Milliarden Rupien. Wir erklären, wer vom Tourismus lebt, warum das Geschäft verletzlich ist, wie '
                 '2026 verlaufen ist, was Minister und Hotelverband wollen und welche Fragen offen sind.\n\n'
                 'Stand: Ende Dezember 2026. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (ElevenLabs, Stimme „Helmut“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Tourismus', 'Urlaub', 'Hotels', 'Wirtschaft', 'Erklärvideo', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Tourism in Mauritius: how is the industry doing? (Dec 2026) | Gazet Morisyen explains',
        'text': ('In 2025, around 1.44 million visitors came to Mauritius, and earnings passed 100 billion rupees for '
                 'the first time. We explain who lives off tourism, why the business is vulnerable, how 2026 went, '
                 'what the minister and the hotel association want, and which questions remain open.\n\n'
                 'As of the end of December 2026. All figures, sources and latest news in our explainer:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'tourism', 'holidays', 'hotels', 'economy', 'explainer', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Tourisme à Maurice : où en est le secteur ? (déc. 2026) | Gazet Morisyen explique',
        'text': ("En 2025, environ 1,44 million de visiteurs sont venus à Maurice et les recettes ont dépassé pour la "
                 "première fois 100 milliards de roupies. Nous expliquons qui vit du tourisme, pourquoi le secteur est "
                 "vulnérable, comment s'est passée l'année 2026, ce que veulent le ministre et les hôteliers, et "
                 "quelles questions restent ouvertes.\n\n"
                 'Situation à la fin décembre 2026. Tous les chiffres, les sources et les dernières informations dans '
                 f'notre dossier :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': ('Remarque : la voix du narrateur est synthétique (Piper, voix « Siwis »). Graphismes et animations : '
               'Gazet Morisyen.'),
        'tags': ['Maurice', 'tourisme', 'vacances', 'hôtels', 'économie', 'explication', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
