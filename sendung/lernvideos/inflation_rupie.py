"""
Lernvideo „Warum steigen die Preise auf Mauritius wieder schneller?“ (Dossier inflation-rupie, Stand 25.12.2026).
Grundlage ist allein das Dossier. Gebaut mit dem Baukasten lernvideo.py; Zeichenhelfer teils aus lernvideos/strom.py
und lernvideos/dorfratswahlen.py.
"""

from __future__ import annotations

import datetime as dt

import cairo
from PIL import Image

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import B, HELL, L, ROT, Szene, T, WASSER, leinwand, phase, runde_box, text, zahl_de, zu_pil
from lernvideos.dorfratswahlen import pfeil
from lernvideos.strom import (GELB, GELB_PIL, MINT_PIL, ROT_PIL, absatz, etikett, kasten, passend, saeulen,
                              zwei_karten)

STAMM = 'lernvideo-inflation-rupie'
STAND_DATUM = dt.date(2026, 12, 25)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/inflation-rupie'

# Einsatzzeiten der Grafiken je Szene (Sekunden ab Szenenbeginn, an der deutschen Tonspur); lernvideo.T bildet sie über
# ANKER auf EN/FR ab.
CUES: dict[int, list[float]] = {
    1: [0.5, 8.1, 11.4, 15.0],
    2: [0.5, 3.6, 7.7, 9.8, 11.7],
    3: [0.5, 2.7, 8.6, 12.0, 14.7],
    4: [0.5, 0.6, 4.1, 7.0, 9.3],
    5: [0.5, 4.3, 9.7, 13.8, 16.0],
    6: [0.5, 6.9, 11.9],
    7: [0.5, 5.2, 5.9, 7.0, 9.7],
    8: [0.5, 2.0, 8.1, 11.2],
    9: [0.5, 2.5, 8.0],
    10: [0.5, 6.2, 11.9],
    11: [0.5, 3.0, 10.0],
    12: [0.5, 2.4, 7.9],
    14: [0.5, 3.7, 0.9, 4.4],
}


def Z(s: Szene, i: int) -> float:
    return T(s, CUES[s.nr][i])


def titel(bild: Image.Image, inhalt: str, t: float, start: float, y: int = 150, farbe=es.WEISS) -> None:
    passend(bild, (B / 2, y), L(inhalt), 1700, 64, farbe, 'ma', phase(t, start, 0.5))


def pz1(wert: float, vorzeichen: str = '') -> str:
    zahl = zahl_de(wert, 1)
    return f'{vorzeichen}{zahl}%' if lv.SPRACHE == 'en' else f'{vorzeichen}{zahl} %'


def mrd(wert: float) -> str:
    stellen = 2 if round(wert * 100) % 10 else 1
    zahl = zahl_de(wert, stellen)
    if lv.SPRACHE == 'en':
        return f'Rs {zahl} bn'
    return f'{zahl} {"Md Rs" if lv.SPRACHE == "fr" else "Mrd. Rupien"}'


def zahl_karte(c: cairo.Context, bild_teile: list, xm: float, y: float, b: float, h: float, p: float, akzent,
               zahl: str, zeile: str, farbe) -> None:
    """Kasten mit großer Zahl und Zeile darunter; die Texte werden gesammelt und nach zu_pil gezeichnet."""
    kasten(c, xm - b / 2, y, b, h, p, akzent)
    bild_teile.append((xm, y, b, p, zahl, zeile, farbe))


def zahl_karten_texte(bild: Image.Image, teile: list, zahl_groesse: int = 104) -> None:
    for xm, y, b, p, zahl, zeile, farbe in teile:
        passend(bild, (xm, y + 60), zahl, b - 80, zahl_groesse, farbe, 'ma', p)
        absatz(bild, xm, y + 60 + zahl_groesse + 50, L(zeile), b - 80, 36, es.HELLBLAU, p, 48)


# ----------------------------------------------------------------- Szene 1: Titel

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, Z(s, 0), 0.6)
    p = phase(t, Z(s, 1), 0.6)
    kasten(c, 240, 330, 560, 400, p, ROT)
    bild = zu_pil(fl)
    passend(bild, (520, 400), pz1(6.5 * p if p < 1 else 6.5), 480, 150, ROT_PIL, 'ma', p)
    passend(bild, (520, 620), L('Teuerung im November 2026'), 480, 36, es.HELLBLAU, 'ma', p, schrift=es.text_schrift)
    passend(bild, (900, 340), L('Preise, Inflation und Rupie'), 800, 84, es.WEISS, 'la', a)
    passend(bild, (900, 470), L('Warum steigen die Preise wieder schneller?'), 800, 48, GELB_PIL, 'la', a)
    passend(bild, (904, 590), f'{L("Ein Jahr zuvor:")} {pz1(4.0)}', 800, 44, es.WEISS, 'la', phase(t, Z(s, 2), 0.5),
            schrift=es.text_schrift)
    etikett(bild, (904, 700), 'STAND: 25. DEZEMBER 2026', 26, es.HELLBLAU, phase(t, Z(s, 3), 0.6), 'la')
    return bild


# ----------------------------------------------------------------- Szene 2: Warum trifft es die Insel?

def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    links = [('Öl und Fracht teurer', Z(s, 2)), ('Rupie verliert an Wert', Z(s, 3))]
    rechts = ['Treibstoff', 'Transport', 'Lebensmittel']
    for i, (_w, zeit) in enumerate(links):
        kasten(c, 200, 330 + i * 230, 620, 180, phase(t, zeit, 0.5), GELB)
    pr = phase(t, Z(s, 4), 0.6)
    pfeil(c, 860, 535, 1040, pr)
    for i in range(3):
        kasten(c, 1090, 300 + i * 160, 620, 130, phase(t, Z(s, 4) + i * 0.35, 0.5), ROT)
    bild = zu_pil(fl)
    titel(bild, 'Eine Insel, die viel einführt', t, Z(s, 0))
    etikett(bild, (B / 2, 240), 'WAREN UND ENERGIE KOMMEN VON AUSSEN', 26, es.HELLBLAU, phase(t, Z(s, 1), 0.5))
    for i, (wort, zeit) in enumerate(links):
        passend(bild, (510, 420 + i * 230), L(wort), 560, 46, es.WEISS, 'mm', phase(t, zeit, 0.5))
    for i, wort in enumerate(rechts):
        passend(bild, (1400, 365 + i * 160), L(wort), 560, 46, es.WEISS, 'mm', phase(t, Z(s, 4) + i * 0.35, 0.5))
    return bild


# ----------------------------------------------------------------- Szene 3: Inflation nach Kalenderjahr

def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('2022', 10.8, True), ('2023', 7.0, False), ('2024', 3.6, False), ('2025', 3.7, False)]
    lage = saeulen(c, werte, [Z(s, 1), Z(s, 2), Z(s, 3), Z(s, 4)], t, 12.5, 360, 1560, 800, 480)
    bild = zu_pil(fl)
    titel(bild, 'Inflation nach Kalenderjahr', t, Z(s, 0))
    for (label, wert, hervor), (xm, yy, p) in zip(werte, lage):
        if p <= 0:
            continue
        text(bild, (xm, yy - 80), pz1(wert), es.titel_schrift(60), ROT_PIL if hervor else es.WEISS, 'ma', min(1, p * 2))
        text(bild, (xm, 830), label, es.mono(34, True), es.HELLBLAU, 'ma', min(1, p * 2))
    etikett(bild, (lage[0][0], 880), 'HÖCHSTWERT', 22, GELB_PIL, phase(t, Z(s, 1) + 0.8, 0.5))
    return bild


# ----------------------------------------------------------------- Szene 4: Teuerung im Jahresvergleich 2026

def szene_04(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('Nov. 2025', 4.0, False), ('Aug. 2026', 4.9, False), ('Okt. 2026', 6.4, False), ('Nov. 2026', 6.5, True)]
    lage = saeulen(c, werte, [Z(s, 1), Z(s, 2), Z(s, 3), Z(s, 4)], t, 8.0, 360, 1560, 800, 480)
    bild = zu_pil(fl)
    titel(bild, '2026 zieht die Teuerung wieder an', t, Z(s, 0))
    for (label, wert, hervor), (xm, yy, p) in zip(werte, lage):
        if p <= 0:
            continue
        text(bild, (xm, yy - 80), pz1(wert), es.titel_schrift(60), ROT_PIL if hervor else es.WEISS, 'ma', min(1, p * 2))
        text(bild, (xm, 830), L(label), es.mono(30, True), es.HELLBLAU, 'ma', min(1, p * 2))
    etikett(bild, (360, 250), 'IM JAHRESVERGLEICH', 26, es.HELLBLAU, phase(t, Z(s, 1), 0.5), 'la')
    return bild


# ----------------------------------------------------------------- Szene 5: Ursachen

def szene_05(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    teile: list = []
    zahl_karte(c, teile, 560, 380, 660, 360, phase(t, Z(s, 2), 0.5), ROT, pz1(17.5, '+ '), 'Treibstoffe, Oktober 2026',
               ROT_PIL)
    zahl_karte(c, teile, 1360, 380, 660, 360, phase(t, Z(s, 3), 0.5), GELB, pz1(5.5, '+ '),
               'Lebensmittel, Oktober 2026', GELB_PIL)
    bild = zu_pil(fl)
    titel(bild, 'Die Ursachen liegen vor allem im Ausland', t, Z(s, 0))
    passend(bild, (B / 2, 270), L('Konflikte im Nahen Osten: Öl und Fracht teurer'), 1600, 42, es.HELLBLAU, 'ma',
            phase(t, Z(s, 1), 0.5), schrift=es.text_schrift)
    zahl_karten_texte(bild, teile)
    passend(bild, (B / 2, 820), L('Gemüse: teurer wegen der Dürre'), 1500, 40, MINT_PIL, 'ma', phase(t, Z(s, 4), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 6: Rupie

def szene_06(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    p = phase(t, Z(s, 1), 0.6)
    kasten(c, 460, 320, 1000, 400, p, ROT)
    bild = zu_pil(fl)
    titel(bild, 'Auch die Währung spielt eine Rolle', t, Z(s, 0))
    passend(bild, (B / 2, 380), pz1(3.4, '− '), 900, 150, ROT_PIL, 'ma', p)
    passend(bild, (B / 2, 600), L('Rupie zum US-Dollar, Januar bis November 2026'), 900, 38, es.HELLBLAU, 'ma', p,
            schrift=es.text_schrift)
    passend(bild, (B / 2, 800), L('Einfuhren werden zusätzlich teurer'), 1500, 46, GELB_PIL, 'ma',
            phase(t, Z(s, 2), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 7: Leitzins

def szene_07(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    p1, p2, p3, p4 = (phase(t, Z(s, i), 0.5) for i in (1, 2, 3, 4))
    kasten(c, 240, 340, 420, 300, p1, WASSER)
    pfeil(c, 690, 490, 790, p2)
    kasten(c, 820, 340, 420, 300, p2, WASSER)
    pfeil(c, 1270, 490, 1370, p3)
    kasten(c, 1400, 300, 420, 380, p3, ROT)
    bild = zu_pil(fl)
    titel(bild, 'Die Notenbank erhöht die Zinsen', t, Z(s, 0))
    for xm, p, kopf, zeile in ((450, p1, 'Mai 2026', '+ 0,25 Punkte'), (1030, p2, 'November 2026', 'weitere Erhöhung')):
        passend(bild, (xm, 400), L(kopf), 360, 44, es.WEISS, 'ma', p)
        passend(bild, (xm, 510), L(zeile), 360, 36, es.HELLBLAU, 'ma', p, schrift=es.text_schrift)
    passend(bild, (1610, 350), pz1(5.0).replace(',0', '').replace('.0', ''), 360, 120, ROT_PIL, 'ma', p3)
    passend(bild, (1610, 560), L('Leitzins'), 360, 40, es.HELLBLAU, 'ma', p3, schrift=es.text_schrift)
    passend(bild, (B / 2, 800), L('Banken verteuern ihre Kredite'), 1500, 46, GELB_PIL, 'ma', p4)
    return bild


# ----------------------------------------------------------------- Szene 8: Ziel und Prognose

def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, x1, y = 320, 1600, 560
    def xpos(v: float) -> float:
        return x0 + (x1 - x0) * v / 8.0
    a = phase(t, Z(s, 0), 0.5)
    pz_, pa, pb = phase(t, Z(s, 1), 0.6), phase(t, Z(s, 2), 0.5), phase(t, Z(s, 3), 0.5)
    c.set_source_rgba(1, 1, 1, 0.5 * a)
    c.set_line_width(4)
    c.move_to(x0, y)
    c.line_to(x1, y)
    c.stroke()
    if pz_ > 0:
        c.set_source_rgba(*WASSER, 0.45 * pz_)
        runde_box(c, xpos(2), y - 70, (xpos(5) - xpos(2)) * pz_, 140, 16)
        c.fill()
    for v, p, farbe in ((4.7, pa, GELB), (5.5, pb, ROT)):
        if p > 0:
            c.set_source_rgba(*farbe, p)
            c.set_line_width(10)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(xpos(v), y - 110 * p)
            c.line_to(xpos(v), y + 110 * p)
            c.stroke()
    bild = zu_pil(fl)
    titel(bild, 'Ziel und Prognose der Notenbank', t, Z(s, 0))
    for v in range(0, 9, 2):
        text(bild, (xpos(v), y + 130), pz1(v).replace(',0', '').replace('.0', ''), es.mono(26, True), es.HELLBLAU, 'ma', a)
    passend(bild, ((xpos(2) + xpos(5)) / 2 - 60, y - 26), L('Ziel: 2 bis 5 %'), 380, 40, es.WEISS, 'ma', pz_)
    passend(bild, (xpos(4.7) - 30, y - 250), f'2026: {pz1(4.7)}', 420, 52, GELB_PIL, 'ra', pa)
    passend(bild, (xpos(5.5) + 30, y - 250), f'2027: {L("rund")} {pz1(5.5)}', 520, 52, ROT_PIL, 'la', pb)
    etikett(bild, (B / 2, 800), 'ERWARTETE INFLATION IM KALENDERJAHR', 26, es.HELLBLAU, pa)
    return bild


# ----------------------------------------------------------------- Szene 9: Regierung

def szene_09(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Was die Regierung tut',
                       [('Subventionen', 'Für ausgewählte Grundprodukte, etwa Reis, Mehl und Flüssiggas.'),
                        ('Keine Obergrenze für Hypothekenzinsen',
                         'Sie könne den Wettbewerb und die Geldpolitik stören.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


# ----------------------------------------------------------------- Szene 10: Steuern und Subventionen

def szene_10(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    teile: list = []
    zahl_karte(c, teile, 560, 340, 700, 400, phase(t, Z(s, 1), 0.5), GELB, mrd(3.3),
               'Steuern auf Diesel und Benzin', GELB_PIL)
    zahl_karte(c, teile, 1360, 340, 700, 400, phase(t, Z(s, 2), 0.5), WASSER, mrd(1.06),
               'Subventionen, unter anderem für Reis, Mehl und Flüssiggas', MINT_PIL)
    bild = zu_pil(fl)
    titel(bild, 'Zwei Zahlen dazu', t, Z(s, 0))
    etikett(bild, (B / 2, 250), 'JULI BIS SEPTEMBER 2026', 26, es.HELLBLAU, phase(t, Z(s, 1), 0.5))
    zahl_karten_texte(bild, teile, 84)
    return bild


# ----------------------------------------------------------------- Szene 11: Streit um die Wirkung

def szene_11(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Kommen die Subventionen an?',
                       [('Handelsministerium', 'Die Preisbeobachtung zeige, dass die Subventionen bei den '
                                               'Verbrauchern ankommen.'),
                        ('Verbraucherverband APEC', 'Die Entlastung sei zu gering. Er verlangt einen Preisvergleich '
                                                    'in Echtzeit.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


# ----------------------------------------------------------------- Szene 12: Opposition

def szene_12(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    p, q = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5)
    kasten(c, 360, 320, 1200, 420, p, GELB)
    bild = zu_pil(fl)
    titel(bild, 'Die Forderung der Opposition', t, Z(s, 0))
    passend(bild, (B / 2, 370), L('PMSD (Opposition)'), 1100, 48, es.WEISS, 'ma', p)
    absatz(bild, B / 2, 480, L('Mehr Wettbewerb, vor allem durch Parallelimporte von Konsumgütern.'), 1080, 40,
           es.HELLBLAU, p, 54)
    passend(bild, (B / 2, 640), L('Vorwurf: Die Regierung bleibe untätig.'), 1080, 40, GELB_PIL, 'ma', q,
            schrift=es.text_schrift)
    return bild


# ----------------------------------------------------------------- Szene 13: offene Fragen

def szene_13(t: float, s: Szene) -> Image.Image:
    return lv.karten(t, s, [('Dezember', 'Wie hoch fällt die Teuerung aus?'),
                            ('Leitzins', 'Hebt die Notenbank ihn weiter an?'),
                            ('Subventionen', 'Ausweiten oder anders ausrichten?')],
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
    passend(bild, (444, 460), L('DOSSIER: INFLATION UND RUPIE · STAND 25.12.2026'), 880, 30, es.HELLBLAU, 'la',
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
    Szene(1, 'Auf Mauritius steigen die Preise wieder schneller. Im November 2026 lag die Teuerung bei 6,5 Prozent im '
             'Jahresvergleich. Ein Jahr zuvor waren es 4,0 Prozent. Stand: 25. Dezember 2026.',
          'ION News', szene_01, pause_nach=1.4),
    Szene(2, 'Warum trifft das die Insel so direkt? Mauritius führt viele Waren und seine Energie ein. Steigen '
             'Ölpreise und Frachtkosten, oder verliert die Rupie an Wert, kommt das bei Treibstoff, Transport und '
             'Lebensmitteln an.', 'Dossier', szene_02),
    Szene(3, 'Ein Blick zurück. 2022 erreichte die Inflation mit 10,8 Prozent einen Höhepunkt. 2023 waren es 7,0 '
             'Prozent, 2024 dann 3,6 und 2025 3,7 Prozent.', 'Statistics Mauritius', szene_03),
    Szene(4, 'In diesem Jahr zog die Teuerung wieder an. Im August lag sie bei 4,9 Prozent, im Oktober bei 6,4 und im '
             'November bei 6,5 Prozent.', 'Statistics Mauritius (ION News, L’Express)', szene_04),
    Szene(5, 'Die Notenbank sieht die Ursachen vor allem im Ausland. Die Konflikte im Nahen Osten haben Öl und Fracht '
             'verteuert. Im Oktober waren Treibstoffe 17,5 Prozent teurer als ein Jahr zuvor, Lebensmittel 5,5 '
             'Prozent. Dazu trug auch Gemüse bei, das wegen der Dürre teurer wurde.', 'ION News', szene_05),
    Szene(6, 'Auch die Währung spielt eine Rolle. Von Januar bis November 2026 verlor die Rupie 3,4 Prozent an Wert '
             'gegenüber dem amerikanischen Dollar. Das verteuert Einfuhren zusätzlich.', 'Défi Media', szene_06),
    Szene(7, 'Die Notenbank reagiert mit höheren Zinsen. Sie hob den Leitzins im Mai und im November an, zuletzt auf '
             '5 Prozent. Danach haben die Banken ihre Kredite verteuert.', 'ION News, L’Express', szene_07),
    Szene(8, 'Ihr Ziel ist eine Inflation zwischen 2 und 5 Prozent. Für das ganze Jahr 2026 erwartet sie 4,7 Prozent, '
             'für 2027 rund 5,5 Prozent.', 'ION News', szene_08),
    Szene(9, 'Die Regierung setzt zusätzlich auf Subventionen für ausgewählte Grundprodukte, etwa Reis, Mehl und '
             'Flüssiggas. Eine Obergrenze für Hypothekenzinsen lehnt sie ab. Sie könne den Wettbewerb und die '
             'Geldpolitik stören.', 'L’Express, Dossier', szene_09),
    Szene(10, 'Zwei Zahlen dazu. Von Juli bis September 2026 nahm der Staat rund 3,3 Milliarden Rupien an Steuern auf '
              'Diesel und Benzin ein. Für Subventionen zahlte er rund 1,06 Milliarden.', 'Défi Media', szene_10),
    Szene(11, 'Über die Wirkung wird gestritten. Das Handelsministerium erklärt, seine Preisbeobachtung zeige, dass '
              'die Subventionen bei den Verbrauchern ankommen. Ein Verbraucherverband hält die Entlastung für zu '
              'gering. Er verlangt einen Preisvergleich in Echtzeit.', 'Le Mauricien', szene_11),
    Szene(12, 'Aus der Opposition kommt die Forderung nach mehr Wettbewerb, vor allem durch Parallelimporte von '
              'Konsumgütern. Sie wirft der Regierung Untätigkeit vor.', 'L’Express', szene_12),
    Szene(13, 'Wie hoch fällt die Teuerung im Dezember aus? Hebt die Notenbank den Leitzins weiter an? Und werden die '
              'Subventionen ausgeweitet oder anders ausgerichtet?', 'Dossier', szene_13, pause_nach=1.4),
    Szene(14, 'Alle Zahlen, Quellen und neue Meldungen finden Sie im Dossier auf gazet.morisyen.de.', '', szene_14,
          pause_nach=2.5),
]

TEXT_EN: dict[int, str] = {
    1: 'In Mauritius, prices are rising faster again. In November 2026, inflation stood at 6.5 percent year on year. '
       'A year earlier, it was 4.0 percent. As of the 25th of December 2026.',
    2: 'Why does this hit the island so directly? Mauritius imports many of its goods and its energy. When oil prices '
       'and freight costs go up, or the rupee loses value, fuel, transport and food become more expensive.',
    3: 'First, a look back. In 2022, inflation peaked at 10.8 percent. In 2023, it was 7.0 percent, then 3.6 in 2024 and '
       '3.7 percent in 2025.',
    4: 'This year, inflation picked up again. In August, it stood at 4.9 percent, in October at 6.4 and in November '
       'at 6.5 percent.',
    5: 'The central bank sees the causes mainly abroad. The conflicts in the Middle East have made oil and freight '
       'more expensive. In October, fuel cost 17.5 percent more than a year earlier, and food 5.5 percent more. '
       'Vegetables also played a part, as drought pushed their prices up.',
    6: 'The currency plays a role too. From January to November 2026, the rupee lost 3.4 percent of its value against '
       'the US dollar. That makes imports even more expensive.',
    7: 'The central bank is responding with higher interest rates. It raised its key rate in May and in November, '
       'most recently to 5 percent. After that, the banks made their loans more expensive.',
    8: 'Its target is inflation between 2 and 5 percent. For the whole of 2026 it expects 4.7 percent, and for 2027 '
       'around 5.5 percent.',
    9: 'The government is also relying on subsidies for selected basic products, such as rice, flour and cooking gas. '
       'It rejects a cap on mortgage rates. It says a cap could disrupt competition and monetary policy.',
    10: 'Two figures on this. From July to September 2026, the state collected around 3.3 billion rupees in taxes on '
        'diesel and petrol. It paid out around 1.06 billion in subsidies.',
    11: 'Whether this works is disputed. The commerce ministry says its price monitoring shows that the subsidies do '
        'reach consumers. A consumer association says the relief is too small. It is calling for a real-time price '
        'comparison.',
    12: 'The opposition is calling for more competition, above all through parallel imports of consumer goods. '
        'It accuses the government of inaction.',
    13: 'How high will inflation be in December? Will the central bank raise its key rate further? And will the '
        'subsidies be extended or redesigned?',
    14: 'You will find all figures, sources and the latest news in our explainer at gazet.morisyen.de.',
}

TEXT_FR: dict[int, str] = {
    1: "À Maurice, les prix augmentent de nouveau plus vite. En novembre 2026, l'inflation était de 6,5 pour cent sur "
       "un an. Un an plus tôt, elle était de 4,0 pour cent. Situation au 25 décembre 2026.",
    2: "Pourquoi l'île est-elle touchée si directement ? Maurice importe une grande partie de ses marchandises et son "
       "énergie. Quand le pétrole et le fret coûtent plus cher, ou quand la roupie perd de sa valeur, le carburant, "
       "le transport et l'alimentation deviennent plus chers.",
    3: "Un retour en arrière. En 2022, l'inflation a atteint un sommet de 10,8 pour cent. En 2023, elle était de 7,0 "
       "pour cent, puis de 3,6 en 2024 et de 3,7 pour cent en 2025.",
    4: "Cette année, l'inflation est repartie à la hausse. En août, elle était de 4,9 pour cent, en octobre de 6,4 "
       "et en novembre de 6,5 pour cent.",
    5: "La banque centrale voit les causes surtout à l'étranger. Les conflits au Moyen-Orient ont renchéri le pétrole "
       "et le fret. En octobre, les carburants coûtaient 17,5 pour cent de plus qu'un an plus tôt, et l'alimentation "
       "5,5 pour cent de plus. Les légumes y ont aussi contribué, car la sécheresse a fait monter leurs prix.",
    6: "La monnaie joue aussi un rôle. De janvier à novembre 2026, la roupie a perdu 3,4 pour cent de sa valeur face "
       "au dollar américain. Cela renchérit encore les importations.",
    7: "La banque centrale réagit par des taux plus élevés. Elle a relevé son taux directeur en mai et en novembre, "
       "en dernier lieu à 5 pour cent. Ensuite, les banques ont augmenté le coût de leurs prêts.",
    8: "Son objectif est une inflation comprise entre 2 et 5 pour cent. Pour l'ensemble de 2026, elle prévoit 4,7 "
       "pour cent, et pour 2027 environ 5,5 pour cent.",
    9: "Le gouvernement mise en plus sur des subventions pour certains produits de base, comme le riz, la farine et "
       "le gaz ménager. Il refuse de plafonner les taux des prêts immobiliers. Selon lui, un plafond pourrait "
       "perturber la concurrence et la politique monétaire.",
    10: "Deux chiffres à ce sujet. De juillet à septembre 2026, l'État a perçu environ 3,3 milliards de roupies de "
        "taxes sur le diesel et l'essence. Il a versé environ 1,06 milliard de subventions.",
    11: "L'effet de ces mesures est contesté. Le ministère du Commerce affirme que son suivi des prix montre que les "
        "subventions profitent bien aux consommateurs. Une association de consommateurs juge l'allègement "
        "insuffisant. Elle réclame un comparateur de prix en temps réel.",
    12: "L'opposition réclame davantage de concurrence, surtout grâce aux importations parallèles de biens de "
        "consommation. Elle reproche au gouvernement son inaction.",
    13: "Quel sera le niveau de l'inflation en décembre ? La banque centrale relèvera-t-elle encore son taux "
        "directeur ? Et les subventions seront-elles étendues ou réorientées ?",
    14: "Vous trouverez tous les chiffres, les sources et les dernières informations dans notre dossier sur "
        "gazet.morisyen.de.",
}

TEXTE: dict[str, dict[int, str]] = {'en': TEXT_EN, 'fr': TEXT_FR}

ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('6', '6', '6')],
    2: [('Ölpreise', 'oil', 'pétrole'), ('verliert', 'rupee', 'roupie'), ('kommt', 'fuel', 'carburant')],
    3: [('2024', '2024', '2024'), ('2025', '2025', '2025')],
    4: [('Oktober', 'October', 'octobre'), ('November', 'November', 'novembre')],
    5: [('Treibstoffe', 'fuel', 'carburants'), ('Lebensmittel', 'food', 'alimentation')],
    6: [('Rupie', 'rupee', 'roupie')],
    7: [('Mai', 'May', 'mai'), ('November', 'November', 'novembre'), ('zuletzt', 'recently', 'lieu')],
    8: [('zwischen', 'between', 'entre'), ('4', '4', '4'), ('rund', 'around', 'environ')],
    9: [('Subventionen', 'subsidies', 'subventions')],
    10: [('rund', 'around', 'environ')],
    12: [('Forderung', 'calling', 'réclame')],
    14: [('im', 'in', 'dans')],
}

UI_EN: dict[str, str] = {
    'Teuerung im November 2026': 'Inflation in November 2026',
    'Preise, Inflation und Rupie': 'Prices, inflation and the rupee',
    'Warum steigen die Preise wieder schneller?': 'Why are prices rising faster again?',
    'Ein Jahr zuvor:': 'A year earlier:',
    'STAND: 25. DEZEMBER 2026': 'AS OF 25 DECEMBER 2026',
    'Öl und Fracht teurer': 'Oil and freight cost more',
    'Rupie verliert an Wert': 'The rupee loses value',
    'Treibstoff': 'Fuel', 'Transport': 'Transport', 'Lebensmittel': 'Food',
    'Eine Insel, die viel einführt': 'An island that imports a lot',
    'WAREN UND ENERGIE KOMMEN VON AUSSEN': 'GOODS AND ENERGY COME FROM ABROAD',
    'Inflation nach Kalenderjahr': 'Inflation by calendar year',
    'HÖCHSTWERT': 'PEAK',
    'Nov. 2025': 'Nov 2025', 'Aug. 2026': 'Aug 2026', 'Okt. 2026': 'Oct 2026', 'Nov. 2026': 'Nov 2026',
    '2026 zieht die Teuerung wieder an': 'In 2026, inflation picks up again',
    'IM JAHRESVERGLEICH': 'YEAR ON YEAR',
    'Treibstoffe, Oktober 2026': 'Fuel, October 2026',
    'Lebensmittel, Oktober 2026': 'Food, October 2026',
    'Die Ursachen liegen vor allem im Ausland': 'The causes lie mainly abroad',
    'Konflikte im Nahen Osten: Öl und Fracht teurer': 'Conflicts in the Middle East: oil and freight cost more',
    'Gemüse: teurer wegen der Dürre': 'Vegetables: dearer because of drought',
    'Auch die Währung spielt eine Rolle': 'The currency plays a role too',
    'Rupie zum US-Dollar, Januar bis November 2026': 'Rupee against the US dollar, January to November 2026',
    'Einfuhren werden zusätzlich teurer': 'Imports become even more expensive',
    'Die Notenbank erhöht die Zinsen': 'The central bank raises interest rates',
    'Mai 2026': 'May 2026', '+ 0,25 Punkte': '+ 0.25 points', 'November 2026': 'November 2026',
    'weitere Erhöhung': 'another increase', 'Leitzins': 'Key rate',
    'Banken verteuern ihre Kredite': 'Banks make their loans more expensive',
    'Ziel und Prognose der Notenbank': "The central bank's target and forecast",
    'Ziel: 2 bis 5 %': 'Target: 2 to 5%', 'rund': 'around',
    'ERWARTETE INFLATION IM KALENDERJAHR': 'EXPECTED INFLATION FOR THE CALENDAR YEAR',
    'Was die Regierung tut': 'What the government is doing',
    'Subventionen': 'Subsidies',
    'Für ausgewählte Grundprodukte, etwa Reis, Mehl und Flüssiggas.':
        'For selected basic products, such as rice, flour and cooking gas.',
    'Keine Obergrenze für Hypothekenzinsen': 'No cap on mortgage rates',
    'Sie könne den Wettbewerb und die Geldpolitik stören.': 'It says a cap could disrupt competition and monetary policy.',
    'Steuern auf Diesel und Benzin': 'Taxes on diesel and petrol',
    'Subventionen, unter anderem für Reis, Mehl und Flüssiggas': 'Subsidies, including for rice, flour and cooking gas',
    'Zwei Zahlen dazu': 'Two figures on this',
    'JULI BIS SEPTEMBER 2026': 'JULY TO SEPTEMBER 2026',
    'Kommen die Subventionen an?': 'Do the subsidies reach consumers?',
    'Handelsministerium': 'Commerce ministry',
    'Die Preisbeobachtung zeige, dass die Subventionen bei den Verbrauchern ankommen.':
        'Says its price monitoring shows that the subsidies do reach consumers.',
    'Verbraucherverband APEC': 'Consumer association APEC',
    'Die Entlastung sei zu gering. Er verlangt einen Preisvergleich in Echtzeit.':
        'Says the relief is too small. It calls for a real-time price comparison.',
    'Die Forderung der Opposition': 'What the opposition wants',
    'PMSD (Opposition)': 'PMSD (opposition)',
    'Mehr Wettbewerb, vor allem durch Parallelimporte von Konsumgütern.':
        'More competition, above all through parallel imports of consumer goods.',
    'Vorwurf: Die Regierung bleibe untätig.': 'Its charge: the government is not acting.',
    'Dezember': 'December', 'Wie hoch fällt die Teuerung aus?': 'How high will inflation be?',
    'Hebt die Notenbank ihn weiter an?': 'Will the central bank raise it further?',
    'Ausweiten oder anders ausrichten?': 'Extend or redesign them?',
    'Offen bleibt': 'Still open',
    'DOSSIER: INFLATION UND RUPIE · STAND 25.12.2026': 'EXPLAINER: INFLATION AND THE RUPEE · AS OF 25 DEC 2026',
    'Alle Zahlen, Quellen und neue Meldungen': 'All figures, sources and the latest news',
    'ZUM DOSSIER': 'TO THE EXPLAINER',
    'Dossier': 'Explainer', 'L’Express, Dossier': 'L’Express, explainer',
}

UI_FR: dict[str, str] = {
    'Teuerung im November 2026': 'Inflation en novembre 2026',
    'Preise, Inflation und Rupie': 'Prix, inflation et roupie',
    'Warum steigen die Preise wieder schneller?': 'Pourquoi les prix montent-ils plus vite ?',
    'Ein Jahr zuvor:': 'Un an plus tôt :',
    'STAND: 25. DEZEMBER 2026': 'SITUATION AU 25 DÉCEMBRE 2026',
    'Öl und Fracht teurer': 'Pétrole et fret plus chers',
    'Rupie verliert an Wert': 'La roupie perd de sa valeur',
    'Treibstoff': 'Carburant', 'Transport': 'Transport', 'Lebensmittel': 'Alimentation',
    'Eine Insel, die viel einführt': 'Une île qui importe beaucoup',
    'WAREN UND ENERGIE KOMMEN VON AUSSEN': "MARCHANDISES ET ÉNERGIE VIENNENT DE L'EXTÉRIEUR",
    'Inflation nach Kalenderjahr': 'Inflation par année civile',
    'HÖCHSTWERT': 'SOMMET',
    'Nov. 2025': 'nov. 2025', 'Aug. 2026': 'août 2026', 'Okt. 2026': 'oct. 2026', 'Nov. 2026': 'nov. 2026',
    '2026 zieht die Teuerung wieder an': "En 2026, l'inflation repart à la hausse",
    'IM JAHRESVERGLEICH': 'SUR UN AN',
    'Treibstoffe, Oktober 2026': 'Carburants, octobre 2026',
    'Lebensmittel, Oktober 2026': 'Alimentation, octobre 2026',
    'Die Ursachen liegen vor allem im Ausland': "Les causes sont surtout à l'étranger",
    'Konflikte im Nahen Osten: Öl und Fracht teurer': 'Conflits au Moyen-Orient : pétrole et fret plus chers',
    'Gemüse: teurer wegen der Dürre': 'Légumes : plus chers à cause de la sécheresse',
    'Auch die Währung spielt eine Rolle': 'La monnaie joue aussi un rôle',
    'Rupie zum US-Dollar, Januar bis November 2026': 'Roupie face au dollar américain, janvier à novembre 2026',
    'Einfuhren werden zusätzlich teurer': 'Les importations coûtent encore plus cher',
    'Die Notenbank erhöht die Zinsen': 'La banque centrale relève ses taux',
    'Mai 2026': 'mai 2026', '+ 0,25 Punkte': '+ 0,25 point', 'November 2026': 'novembre 2026',
    'weitere Erhöhung': 'nouvelle hausse', 'Leitzins': 'Taux directeur',
    'Banken verteuern ihre Kredite': 'Les banques renchérissent leurs prêts',
    'Ziel und Prognose der Notenbank': 'Objectif et prévision de la banque centrale',
    'Ziel: 2 bis 5 %': 'Objectif : 2 à 5 %', 'rund': 'environ',
    'ERWARTETE INFLATION IM KALENDERJAHR': "INFLATION ATTENDUE SUR L'ANNÉE CIVILE",
    'Was die Regierung tut': 'Ce que fait le gouvernement',
    'Subventionen': 'Subventions',
    'Für ausgewählte Grundprodukte, etwa Reis, Mehl und Flüssiggas.':
        'Pour certains produits de base, comme le riz, la farine et le gaz ménager.',
    'Keine Obergrenze für Hypothekenzinsen': 'Pas de plafond pour les prêts immobiliers',
    'Sie könne den Wettbewerb und die Geldpolitik stören.':
        'Selon lui, un plafond pourrait perturber la concurrence et la politique monétaire.',
    'Steuern auf Diesel und Benzin': "Taxes sur le diesel et l'essence",
    'Subventionen, unter anderem für Reis, Mehl und Flüssiggas':
        'Subventions, notamment pour le riz, la farine et le gaz ménager',
    'Zwei Zahlen dazu': 'Deux chiffres à ce sujet',
    'JULI BIS SEPTEMBER 2026': 'JUILLET À SEPTEMBRE 2026',
    'Kommen die Subventionen an?': 'Les subventions profitent-elles aux consommateurs ?',
    'Handelsministerium': 'Ministère du Commerce',
    'Die Preisbeobachtung zeige, dass die Subventionen bei den Verbrauchern ankommen.':
        'Son suivi des prix montrerait que les subventions profitent aux consommateurs.',
    'Verbraucherverband APEC': 'Association de consommateurs APEC',
    'Die Entlastung sei zu gering. Er verlangt einen Preisvergleich in Echtzeit.':
        "Juge l'allègement insuffisant. Elle réclame un comparateur de prix en temps réel.",
    'Die Forderung der Opposition': "Ce que demande l'opposition",
    'PMSD (Opposition)': 'PMSD (opposition)',
    'Mehr Wettbewerb, vor allem durch Parallelimporte von Konsumgütern.':
        'Davantage de concurrence, surtout grâce aux importations parallèles de biens de consommation.',
    'Vorwurf: Die Regierung bleibe untätig.': "Reproche : l'inaction du gouvernement.",
    'Dezember': 'Décembre', 'Wie hoch fällt die Teuerung aus?': 'Quelle inflation ?',
    'Hebt die Notenbank ihn weiter an?': 'La banque centrale le relèvera-t-elle encore ?',
    'Ausweiten oder anders ausrichten?': 'Étendre ou réorienter ?',
    'Offen bleibt': 'Ce qui reste ouvert',
    'DOSSIER: INFLATION UND RUPIE · STAND 25.12.2026': 'DOSSIER : INFLATION ET ROUPIE · SITUATION AU 25.12.2026',
    'Alle Zahlen, Quellen und neue Meldungen': 'Tous les chiffres, les sources et les dernières informations',
    'ZUM DOSSIER': 'VERS LE DOSSIER',
    'Dossier': 'Dossier', 'L’Express, Dossier': 'L’Express, dossier',
}
UI: dict[str, dict[str, str]] = {'en': UI_EN, 'fr': UI_FR}

QUELLEN = [
    ('Statistics Mauritius – CPI 2025',
     'https://statsmauritius.govmu.org/Documents/Statistics/ESI/2026/EI1906/CPI_Year%2025_160126.pdf'),
    ('ION News – Preise November 2026',
     'https://ionnews.mu/inflation-lipc-grimpe-en-novembre-la-biere-et-les-credits-immobiliers-pesent-davantage/'),
    ('ION News – Geldpolitik-Bericht',
     'https://ionnews.mu/rapport-sur-la-politique-monetaire-la-bom-prevoit-une-inflation-globale-de-55-en-2027/'),
    ('ION News – Bankzinsen',
     'https://ionnews.mu/les-clients-ressentiront-la-hausse-du-taux-dinteret-sur-les-prets-bancaires-a-la-fin-du-mois-de-novembre/'),
    ('allAfrica / L’Express – Hypothekenzinsen', 'https://fr.allafrica.com/stories/202611250719.html'),
    ('allAfrica / L’Express – PMSD', 'https://fr.allafrica.com/stories/202612070468.html'),
    ('Le Mauricien – APEC',
     'https://www.lemauricien.com/le-mauricien/apec-des-milliards-en-subventions-mais-les-consommateurs-continuent-de-souffrir/726393/'),
    ('Le Mauricien – Price Stabilisation Fund',
     'https://www.lemauricien.com/actualites/societe/pnq-subventions-sur-les-produits-essentiels-plus-de-rs-710-millions-deja-decaissees-rs-366-m-en-attente-de-paiement/712011/'),
    ('Défi Media – Treibstoffsteuern',
     'https://defimedia.info/carburants-letat-encaisse-rs-33-milliards-de-taxes-et-debourse-plus-dun-milliard-en-subventions'),
    ('Défi Media – Rupie und Börse',
     'https://defimedia.info/face-ses-pairs-africains-maurice-sa-monnaie-plie-sa-bourse-en-recul'),
]


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Vorschaubild-Grafik: vier steigende Säulen, die letzte rot."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    c.set_source_rgb(*lv.NAVY)
    c.paint()
    x0, basis = breite - 420, 600
    for i, (wert, farbe) in enumerate([(4.0, WASSER), (4.9, WASSER), (6.4, WASSER), (6.5, ROT)]):
        h = wert * 68
        c.set_source_rgba(*farbe, 0.95)
        runde_box(c, x0 + i * 95, basis - h, 72, h, 10)
        c.fill()
    c.set_source_rgba(*HELL, 0.7)
    c.set_line_width(4)
    c.move_to(x0 - 20, basis + 2)
    c.line_to(x0 + 375, basis + 2)
    c.stroke()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Warum steigen', 'die Preise', 'wieder schneller?'],
           'zahl': '6,5 %', 'zahl_text': 'Teuerung im November', 'stand': 'STAND: DEZ. 2026', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Why are prices', 'rising faster', 'again?'],
           'zahl': '6.5%', 'zahl_text': 'inflation in November', 'stand': 'AS OF DEC 2026', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Pourquoi les', 'prix montent', 'plus vite ?'],
           'zahl': '6,5 %', 'zahl_text': "d'inflation en novembre", 'stand': 'SITUATION : DÉC. 2026', 'foto': ''},
}

YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Inflation auf Mauritius: Warum die Preise schneller steigen (Dez. 2026) | Gazet Morisyen erklärt',
        'text': ('Im November 2026 lag die Teuerung auf Mauritius bei 6,5 Prozent im Jahresvergleich, nach 4,0 Prozent '
                 'ein Jahr zuvor. Wir erklären, warum die Insel so stark von Ölpreis, Fracht und Wechselkurs abhängt, '
                 'wie sich die Inflation seit 2022 entwickelt hat, was die Notenbank mit dem Leitzins tut, welche '
                 'Rolle Subventionen und Treibstoffsteuern spielen und worüber gestritten wird.\n\n'
                 'Stand: 25. Dezember 2026. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Inflation', 'Teuerung', 'Rupie', 'Leitzins', 'Subventionen', 'Preise', 'Erklärvideo',
                 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Inflation in Mauritius: why prices are rising faster again (Dec 2026) | Gazet Morisyen explains',
        'text': ('In November 2026, inflation in Mauritius stood at 6.5 percent year on year, up from 4.0 percent a '
                 'year earlier. We explain why the island depends so much on oil prices, freight and the exchange '
                 'rate, how inflation has moved since 2022, what the central bank is doing with its key rate, what '
                 'role subsidies and fuel taxes play, and what the debate is about.\n\n'
                 'As of 25 December 2026. All figures, sources and latest news in our explainer:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'inflation', 'cost of living', 'rupee', 'key rate', 'subsidies', 'prices', 'explainer',
                 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Inflation à Maurice : pourquoi les prix montent plus vite (déc. 2026) | Gazet Morisyen explique',
        'text': ("En novembre 2026, l'inflation à Maurice était de 6,5 pour cent sur un an, contre 4,0 pour cent un an "
                 "plus tôt. Nous expliquons pourquoi l'île dépend autant du pétrole, du fret et du taux de change, "
                 "comment l'inflation a évolué depuis 2022, ce que fait la banque centrale avec son taux directeur, "
                 "quel rôle jouent les subventions et les taxes sur les carburants, et ce qui fait débat.\n\n"
                 'Situation au 25 décembre 2026. Tous les chiffres, les sources et les dernières informations dans '
                 f'notre dossier :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': ('Remarque : la voix du narrateur est synthétique (Piper, voix « Siwis »). Graphismes et animations : '
               'Gazet Morisyen.'),
        'tags': ['Maurice', 'inflation', 'vie chère', 'roupie', 'taux directeur', 'subventions', 'prix',
                 'explication', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
