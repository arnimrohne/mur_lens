"""
Lernvideo „Schulprüfungen auf Mauritius: Was PSAC, NCE, SC und HSC bedeuten“ (Dossier pruefungsergebnisse,
Stand 31.12.2026). Grundlage ist allein das Dossier. Gebaut mit dem Baukasten lernvideo.py; Zeichenhelfer teils aus
lernvideos/strom.py und lernvideos/inflation_rupie.py.
"""

from __future__ import annotations

import datetime as dt

from num2words import num2words
from PIL import Image

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import B, L, ROT, Szene, T, WASSER, leinwand, phase, runde_box, text, zahl_de, zu_pil
from lernvideos.inflation_rupie import titel, zahl_karte, zahl_karten_texte
from lernvideos.strom import (GELB, GELB_PIL, MINT_PIL, ROT_PIL, absatz, etikett, kasten, passend, saeulen,
                              zwei_karten)

STAMM = 'lernvideo-pruefungsergebnisse'
STAND_DATUM = dt.date(2026, 12, 31)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/pruefungsergebnisse'

_ZIFFERN = ('null', 'eins', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun')


def _dezimal(zahl: str) -> str:
    ganz, nach = zahl.split(',')
    return f"{num2words(int(ganz), lang='de')} Komma {' '.join(_ZIFFERN[int(z)] for z in nach)}"


# Helmut (ElevenLabs) verkürzt Jahreszahlen, Tausender und Dezimalzahlen mit zwei Nachkommastellen: ausgeschrieben
# übergeben. Abkürzungen buchstabiert er nur mit Bindestrichen. Bild und Untertitel behalten die Schreibweise.
ELEVENLABS_SPRECHEN = {'de': {
    **{z: _dezimal(z) for z in ('74,22', '77,42', '71,06', '81,71', '73,68')},
    '10.163': 'zehntausend einhundert dreiundsechzig', '13.693': 'dreizehntausend sechshundert dreiundneunzig',
    '3.072': 'dreitausend zweiundsiebzig', '10.225': 'zehntausend zweihundert fünfundzwanzig',
    **{j: num2words(int(j), lang='de') for j in ('2023', '2024', '2025', '2026', '2027')},
    'PSAC': 'P-S-A-C', 'NCE': 'N-C-E',
}}

# Einsatzzeiten der Grafiken je Szene (Sekunden ab Szenenbeginn, an der deutschen Tonspur); lernvideo.T bildet sie über
# ANKER auf EN/FR ab.
CUES: dict[int, list[float]] = {
    1: [0.5, 0.9, 4.8, 9.0, 13.0],
    2: [0.5, 0.8, 4.0, 8.2, 11.2, 13.2],
    3: [0.5, 2.0, 7.6],
    4: [0.5, 9.3, 9.9, 5.2, 14.5],
    5: [0.5, 3.3, 7.2, 8.7],
    6: [0.5, 3.1, 5.9, 9.9, 14.3],
    7: [0.5, 3.5, 4.9, 9.5],
    8: [0.5, 3.1, 5.4],
    9: [0.5, 4.6, 8.9, 13.2, 17.9],
    10: [0.5, 3.4, 7.9, 10.5],
    11: [0.5, 3.3, 7.5],
    12: [0.5, 4.1, 10.5, 13.7],
    13: [0.5, 4.5, 9.8],
    14: [0.5, 6.1, 8.0],
    16: [0.5, 3.3, 0.9, 4.1],
}


def Z(s: Szene, i: int) -> float:
    return T(s, CUES[s.nr][i])


def pz(wert: float, stellen: int = 1) -> str:
    zahl = zahl_de(wert, stellen)
    return f'{zahl}%' if lv.SPRACHE == 'en' else f'{zahl} %'


def ganz(wert: float) -> str:
    return zahl_de(wert, 0)


def drei_karten(t: float, s: Szene, kopfzeile: str, eintraege: list[tuple[str, str]], akzent=WASSER) -> Image.Image:
    """Drei Karten nebeneinander mit eigenen Einsatzzeiten (CUES 1 bis 3)."""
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
    return bild


def quoten(t: float, s: Szene, kopfzeile: str, werte: list[tuple[str, float, bool]], stellen: int, fuss: str = '',
           fuss_cue: int = 0, marke: str = '') -> Image.Image:
    """Säulen mit Bestehensquoten (Skala bis 100 %); Einsätze über CUES 1 bis n, optional eine Zeile darunter."""
    fl, c = leinwand()
    n = len(werte)
    lage = saeulen(c, werte, [Z(s, i + 1) for i in range(n)], t, 100, 360, 1560, 780, 460)
    bild = zu_pil(fl)
    titel(bild, kopfzeile, t, Z(s, 0))
    for (label, wert, hervor), (xm, yy, p) in zip(werte, lage):
        if p <= 0:
            continue
        text(bild, (xm, yy - 76), pz(wert, stellen), es.titel_schrift(54), ROT_PIL if hervor else es.WEISS, 'ma',
             min(1, p * 2))
        passend(bild, (xm, 800), L(label), 280, 34, es.HELLBLAU, 'ma', min(1, p * 2), schrift=lambda g: es.mono(g, True))
    if marke:
        etikett(bild, (360, 250), marke, 26, es.HELLBLAU, phase(t, Z(s, 1), 0.5), 'la')
    if fuss:
        passend(bild, (B / 2, 890), L(fuss), 1600, 40, GELB_PIL, 'ma', phase(t, Z(s, fuss_cue), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 1: Titel

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    namen = ['PSAC', 'NCE', 'SC', 'HSC']
    b, abstand = 320, 40
    x0 = (B - (4 * b + 3 * abstand)) / 2
    ps = [phase(t, Z(s, 1) + i * 0.3, 0.5) for i in range(4)]
    for i, p in enumerate(ps):
        kasten(c, x0 + i * (b + abstand), 470, b, 200, p, WASSER if i < 2 else GELB)
    bild = zu_pil(fl)
    a = phase(t, Z(s, 0), 0.6)
    passend(bild, (B / 2, 220), L('Schulprüfungen auf Mauritius'), 1600, 90, es.WEISS, 'ma', a)
    passend(bild, (B / 2, 350), L('Vier Prüfungen entscheiden über den Schulweg'), 1600, 48, es.HELLBLAU, 'ma', a,
            schrift=es.text_schrift)
    for i, (name, p) in enumerate(zip(namen, ps)):
        passend(bild, (x0 + i * (b + abstand) + b / 2, 570), name, b - 40, 84, es.WEISS, 'mm', p)
    passend(bild, (B / 2, 750), L('Was wird geprüft, und wie fallen die Ergebnisse aus?'), 1600, 48, GELB_PIL, 'ma',
            phase(t, Z(s, 3), 0.5))
    etikett(bild, (B / 2, 870), 'STAND: ANFANG JANUAR 2027', 26, es.HELLBLAU, phase(t, Z(s, 4), 0.6))
    return bild


# ----------------------------------------------------------------- Szene 2: die vier Prüfungen als Stufen

def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    stufen = [('PSAC', 'Ende der Grundschule', 1), ('NCE', 'nach Grade 9', 2), ('SC', 'School Certificate', 4),
              ('HSC', 'Higher School Certificate', 5)]
    b, h = 400, 130
    x0 = (B - 4 * b - 3 * 20) / 2
    ps = []
    for i, (_k, _z, cue) in enumerate(stufen):
        p = phase(t, Z(s, cue), 0.5)
        ps.append(p)
        kasten(c, x0 + i * (b + 20), 680 - i * 110, b, h + i * 110, p, WASSER if i < 2 else GELB)
    bild = zu_pil(fl)
    titel(bild, 'Vier Prüfungen, vier Stufen', t, Z(s, 0))
    for i, ((kurz, zeile, _c), p) in enumerate(zip(stufen, ps)):
        xm = x0 + i * (b + 20) + b / 2
        passend(bild, (xm, 700 - i * 110), kurz, b - 40, 64, es.WEISS, 'ma', p)
        passend(bild, (xm, 860), L(zeile), b - 30, 30, es.HELLBLAU, 'ma', p, schrift=es.text_schrift)
    etikett(bild, (x0 + 3 * (b + 20), 300), 'CAMBRIDGE-ABSCHLÜSSE DER SEKUNDARSCHULE', 24, GELB_PIL,
            phase(t, Z(s, 3), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 3: warum die Ergebnisse zählen

def szene_03(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Warum die Ergebnisse zählen',
                       [('Für die Kinder', 'Sie bestimmen Klasse, Akademie oder Ausbildungsweg.'),
                        ('Für die Schulen', 'Die Quoten gelten als Gradmesser.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


# ----------------------------------------------------------------- Szene 4: PSAC 2024 bis 2026

def szene_04(t: float, s: Szene) -> Image.Image:
    return quoten(t, s, 'PSAC: bestanden im ersten Durchgang',
                  [('2024', 76.66, False), ('2025', 76.90, False), ('2026', 74.22, True)], 2,
                  '2026: 10.163 von 13.693 Kindern', 4)


# ----------------------------------------------------------------- Szene 5: Einschränkung beim Vergleich

def szene_05(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    p, p1, p2 = phase(t, Z(s, 1), 0.5), phase(t, Z(s, 2), 0.5), phase(t, Z(s, 3), 0.5)
    kasten(c, 360, 320, 1200, 200, p, GELB)
    kasten(c, 360, 580, 580, 200, p1, WASSER)
    kasten(c, 980, 580, 580, 200, p2, WASSER)
    bild = zu_pil(fl)
    titel(bild, 'Der Vergleich hat eine Einschränkung', t, Z(s, 0))
    passend(bild, (B / 2, 420), L('Seit 2026 ohne die Modulprüfungen'), 1100, 52, GELB_PIL, 'mm', p)
    passend(bild, (650, 680), L('Naturwissenschaft'), 520, 46, es.WEISS, 'mm', p1)
    passend(bild, (1270, 680), L('Geschichte und Geografie'), 520, 46, es.WEISS, 'mm', p2)
    return bild


# ----------------------------------------------------------------- Szene 6: Mädchen, Jungen, Rodrigues, Mauritius

def szene_06(t: float, s: Szene) -> Image.Image:
    return quoten(t, s, 'PSAC 2026: Wer besser abschnitt',
                  [('Mädchen', 77.42, False), ('Jungen', 71.06, False), ('Rodrigues', 81.71, True),
                   ('Insel Mauritius', 73.68, False)], 2)


# ----------------------------------------------------------------- Szene 7: nicht bestanden

def szene_07(t: float, s: Szene) -> Image.Image:
    return drei_karten(t, s, 'Wer das PSAC nicht besteht',
                       [('Wiederholen', 'Die Prüfung kann noch einmal abgelegt werden.'),
                        ('Förderprogramm', 'Für Lesen und Schreiben.'),
                        ('Nachprüfung', '3.072 Kinder nahmen teil. Ergebnisse am 6. Januar 2027.')], WASSER)


# ----------------------------------------------------------------- Szene 8: NCE

def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    p, q = phase(t, Z(s, 1), 0.6), phase(t, Z(s, 2), 0.5)
    kasten(c, 460, 320, 1000, 400, p, WASSER)
    bild = zu_pil(fl)
    titel(bild, 'NCE 2026', t, Z(s, 0))
    passend(bild, (B / 2, 380), pz(70.2, 1), 900, 150, MINT_PIL, 'ma', p)
    passend(bild, (B / 2, 600), L('bestanden'), 900, 44, es.WEISS, 'ma', p, schrift=es.text_schrift)
    passend(bild, (B / 2, 800), f'{L("Vorjahr:")} {pz(70.43, 2)}', 1500, 46, es.HELLBLAU, 'ma', q)
    return bild


# ----------------------------------------------------------------- Szenen 9 und 10: SC und HSC

def szene_09(t: float, s: Szene) -> Image.Image:
    return quoten(t, s, 'School Certificate: Die Quote sinkt',
                  [('2023', 73.7, False), ('2024', 72.7, False), ('2025', 69.3, True)], 1,
                  'Ergebnisse für 2026: angekündigt für den 14. Januar 2027', 4)


def szene_10(t: float, s: Szene) -> Image.Image:
    return quoten(t, s, 'Higher School Certificate',
                  [('2023', 84.4, False), ('2024', 78.9, False), ('2025', 79.0, True)], 1)


# ----------------------------------------------------------------- Szene 11: annullierte Prüfungen

def szene_11(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    teile: list = []
    zahl_karte(c, teile, B / 2, 400, 1000, 400, phase(t, Z(s, 2), 0.5), ROT, ganz(10225),
               'Kandidaten erhalten ersatzweise ermittelte Noten', ROT_PIL)
    bild = zu_pil(fl)
    titel(bild, 'Oktober 2026: Prüfungen annulliert', t, Z(s, 0))
    passend(bild, (B / 2, 270), L('Einzelne Prüfungen von SC und HSC'), 1500, 44, es.HELLBLAU, 'ma',
            phase(t, Z(s, 1), 0.5), schrift=es.text_schrift)
    zahl_karten_texte(bild, teile, 120)
    return bild


# ----------------------------------------------------------------- Szenen 12 bis 14: Minister, Reform, Gewerkschaften

def szene_12(t: float, s: Szene) -> Image.Image:
    return drei_karten(t, s, 'Was die Politik sagt und plant',
                       [('Rund 30 %', 'der PSAC-Kandidaten ohne sicheres Lesen und Schreiben, laut Minister.'),
                        ('Reformplan', 'Die Regierung arbeitet daran. Im Dezember war er noch in der Beratung.'),
                        ('Zur Debatte', 'Die Zukunft des NCE und eine neue Notenskala für das PSAC.')], ROT)


def szene_13(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Was die Lehrergewerkschaften sagen',
                       [('GTU', 'Der Lehrplan sei veraltet. Sie fordert frühe, individuelle Förderung.'),
                        ('GHTU', 'Verlangt Ergebnisse je Schule und Fach, einen Förderplan und die Ablösung des '
                                 'Ministers.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


def szene_14(t: float, s: Szene) -> Image.Image:
    return zwei_karten(t, s, 'Schwerpunkte des Ministers für 2027',
                       [('Mobbing', 'Vorbeugung an den Schulen.'),
                        ('Mathematik', 'Ein besserer Zugang zum Fach.')],
                       [Z(s, 1), Z(s, 2)], Z(s, 0))


# ----------------------------------------------------------------- Szene 15: offene Fragen

def szene_15(t: float, s: Szene) -> Image.Image:
    return lv.karten(t, s, [('PSAC', 'Wie hoch ist die Quote nach der Nachprüfung?'),
                            ('School Certificate', 'Dreht sich der Abwärtstrend?'),
                            ('Reformplan', 'Wann liegt er fertig vor?')],
                     L('Offen bleibt'), fragen=True)


# ----------------------------------------------------------------- Szene 16: Abspann

def szene_16(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    bild = zu_pil(fl)
    a = phase(t, Z(s, 0), 0.6)
    if a > 0:
        logo = es.logo_weiss(150)
        logo.putalpha(logo.getchannel('A').point(lambda v: round(v * a)))
        bild.paste(logo, (260, 300), logo)
    text(bild, (440, 330), 'gazet.morisyen.de', es.titel_schrift(96), deckkraft=a)
    passend(bild, (444, 460), L('DOSSIER: SCHULPRÜFUNGEN · STAND 31.12.2026'), 880, 30, es.HELLBLAU, 'la',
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
    Szene(1, 'Vier Prüfungen entscheiden auf Mauritius über den Schulweg. Ihre Ergebnisse beschäftigen jedes Jahr '
             'viele Familien. Was wird geprüft, und wie fallen die Ergebnisse aus? Stand: Anfang Januar 2027.',
          'Dossier', szene_01, pause_nach=1.4),
    Szene(2, 'Das PSAC schließt die Grundschule ab. Das NCE folgt nach dem neunten Schuljahr. Danach kommen zwei '
             'Cambridge-Abschlüsse der Sekundarschule, das School Certificate und das Higher School Certificate.',
          'Dossier', szene_02),
    Szene(3, 'Die Ergebnisse bestimmen, wer in welche Klasse, welche Akademie oder welchen Ausbildungsweg wechselt. '
             'Die Quoten sind zugleich ein Gradmesser für die Schulen.', 'Dossier', szene_03, pause_nach=1.4),
    Szene(4, 'Beim PSAC bestanden 2026 im ersten Durchgang 74,22 Prozent. In den beiden Jahren davor lag die Quote '
             'bei knapp 77 Prozent. 2026 waren es 10.163 von 13.693 Kindern.', 'Défi Media', szene_04),
    Szene(5, 'Der Vergleich hat eine Einschränkung. Seit 2026 gehören die Modulprüfungen in Naturwissenschaft sowie '
             'Geschichte und Geografie nicht mehr dazu.', 'Dossier', szene_05),
    Szene(6, 'Mädchen schnitten besser ab als Jungen, mit 77,42 gegenüber 71,06 Prozent. Auf Rodrigues bestanden '
             '81,71 Prozent, auf der Insel Mauritius 73,68 Prozent.', 'Le Mauricien', szene_06),
    Szene(7, 'Wer das PSAC nicht besteht, kann es wiederholen oder in ein Förderprogramm für Lesen und Schreiben '
             'wechseln. An der Nachprüfung nahmen 3.072 Kinder teil. Ihre Ergebnisse sind für den 6. Januar '
             'angekündigt.', 'Défi Media', szene_07, pause_nach=1.4),
    Szene(8, 'Das NCE bestanden 2026 70,2 Prozent. Das sind fast so viele wie im Vorjahr.', 'Défi Media', szene_08),
    Szene(9, 'Beim School Certificate sinkt die Quote seit Jahren. 2023 bestanden 73,7 Prozent, 2024 waren es 72,7 '
             'und 2025 noch 69,3 Prozent. Die Ergebnisse für 2026 sind für den 14. Januar angekündigt.',
          'Statistics Mauritius', szene_09),
    Szene(10, 'Beim Higher School Certificate fiel die Quote von 84,4 Prozent im Jahr 2023 auf 78,9 Prozent. 2025 lag '
              'sie bei 79,0 Prozent.', 'Statistics Mauritius', szene_10),
    Szene(11, 'Im Oktober 2026 wurden einzelne Prüfungen beider Abschlüsse annulliert. Für 10.225 Kandidaten gelten '
              'ersatzweise ermittelte Noten.', 'L’Express', szene_11, pause_nach=1.4),
    Szene(12, 'Der Bildungsminister räumte im Parlament ein, dass rund 30 Prozent der Kinder die Grundschule ohne '
              'sicheres Lesen und Schreiben verlassen. Die Regierung arbeitet an einem Reformplan. Zur Debatte stehen '
              'die Zukunft des NCE und eine neue Notenskala für das PSAC.', 'L’Express', szene_12),
    Szene(13, 'Die Lehrergewerkschaften sehen die Ursachen im System. Eine hält den Lehrplan für veraltet und fordert '
              'frühe, individuelle Förderung. Eine andere verlangt Ergebnisse je Schule und Fach, einen Förderplan und '
              'die Ablösung des Ministers.', 'L’Express, Défi Media', szene_13),
    Szene(14, 'Der Minister nennt für 2027 zwei Schwerpunkte. Es sind die Vorbeugung gegen Mobbing und ein besserer '
              'Zugang zur Mathematik.', 'Le Mauricien', szene_14),
    Szene(15, 'Wie hoch ist die Quote beim PSAC nach der Nachprüfung? Dreht sich beim School Certificate der '
              'Abwärtstrend? Und wann liegt der fertige Reformplan vor?', 'Dossier', szene_15, pause_nach=1.4),
    Szene(16, 'Alle Zahlen, Quellen und neue Meldungen finden Sie im Dossier auf gazet.morisyen.de.', '', szene_16,
          pause_nach=2.5),
]

TEXT_EN: dict[int, str] = {
    1: 'In Mauritius, four exams decide which path a child takes through school. The results occupy many families '
       'every year. What is tested, and how do the results turn out? As of early January 2027.',
    2: 'The PSAC marks the end of primary school. The NCE follows after Grade 9. Then come two Cambridge '
       'qualifications in secondary school, the School Certificate and the Higher School Certificate.',
    3: 'The results determine who moves on to which class, which academy or which training route. The pass rates '
       'also serve as a yardstick for schools.',
    4: 'In the 2026 PSAC, 74.22 percent passed at the first sitting. In the two previous years, the rate was just '
       'under 77 percent. In 2026, that meant 10,163 out of 13,693 children.',
    5: 'The comparison comes with a caveat. Since 2026, the modular assessments in science and in history and '
       'geography no longer count.',
    6: 'Girls did better than boys, with 77.42 against 71.06 percent. In Rodrigues, 81.71 percent passed, and on the '
       'island of Mauritius 73.68 percent.',
    7: 'Those who fail the PSAC can take it again or move to a support programme for reading and writing. 3,072 '
       'children took the second sitting. The results have been announced for the 6th of January.',
    8: 'In the 2026 NCE, 70.2 percent passed. That is almost as many as the year before.',
    9: 'For the School Certificate, the pass rate has been falling for years. In 2023, 73.7 percent passed, in 2024 it '
       'was 72.7, and in 2025 only 69.3 percent. The results for 2026 have been announced for the 14th of January.',
    10: 'For the Higher School Certificate, the rate fell from 84.4 percent in 2023 to 78.9 percent. In 2025, it '
        'stood at 79.0 percent.',
    11: 'In October 2026, some papers for both qualifications were cancelled. For 10,225 candidates, assessed marks '
        'are being used instead.',
    12: 'The education minister admitted in parliament that around 30 percent of children leave primary school '
        'without secure reading and writing. The government is working on a reform plan. The future of the NCE and a new '
        'grading scale for the PSAC are under discussion.',
    13: 'The teachers\' unions see the causes in the system. One considers the curriculum outdated and calls for '
        'early, individual support. Another is demanding results by school and subject, a support plan, and the '
        'replacement of the minister.',
    14: 'The minister names two priorities for 2027. They are preventing bullying and better access to mathematics.',
    15: 'How high will the PSAC pass rate be after the second sitting? Will the downward trend in the School Certificate '
        'turn around? And when will the finished reform plan be ready?',
    16: 'You will find all figures, sources and the latest news in our explainer at gazet.morisyen.de.',
}

TEXT_FR: dict[int, str] = {
    1: "À Maurice, quatre examens déterminent le parcours scolaire. Leurs résultats occupent chaque année de nombreuses "
       "familles. Que mesurent-ils, et quels sont les résultats ? Situation au début janvier 2027.",
    2: "Le PSAC marque la fin de l'école primaire. Le NCE suit après la Grade 9. Viennent ensuite deux diplômes de Cambridge au "
       "secondaire, le School Certificate et le Higher School Certificate.",
    3: "Les résultats déterminent qui passe dans quelle classe, quelle académie ou quelle filière de formation. Les "
       "taux de réussite servent aussi de baromètre pour les écoles.",
    4: "Au PSAC 2026, 74,22 pour cent des élèves ont réussi au premier passage. Les deux années précédentes, le taux "
       "était d'un peu moins de 77 pour cent. En 2026, cela représente 10 163 enfants sur 13 693.",
    5: "La comparaison a une limite. Depuis 2026, les évaluations modulaires en sciences et en histoire-géographie ne "
       "sont plus prises en compte.",
    6: "Les filles ont mieux réussi que les garçons, avec 77,42 contre 71,06 pour cent. À Rodrigues, 81,71 pour cent "
       "ont réussi, et sur l'île Maurice 73,68 pour cent.",
    7: "Ceux qui échouent au PSAC peuvent le repasser ou rejoindre un programme de soutien en lecture et en écriture. "
       "Plus de 3 000 enfants ont participé à la session de rattrapage. Leurs résultats sont annoncés pour le 6 janvier.",
    8: "Au NCE 2026, 70,2 pour cent ont réussi. C'est presque autant que l'année précédente.",
    9: "Au School Certificate, le taux baisse depuis des années. En 2023, 73,7 pour cent ont réussi, en 2024 près "
       "de 73 pour cent et en 2025 seulement 69,3 pour cent. Les résultats de 2026 sont annoncés pour le 14 janvier.",
    10: "Au Higher School Certificate, le taux est passé de 84,4 pour cent en 2023 à 78,9 pour cent. En 2025, il "
        "était de 79,0 pour cent.",
    11: "En octobre 2026, certaines épreuves des deux diplômes ont été annulées. Pour 10 225 candidats, des notes "
        "évaluées s'appliquent à la place.",
    12: "Le ministre de l'Éducation a reconnu au Parlement qu'environ 30 pour cent des enfants quittent le primaire "
        "sans maîtriser la lecture et l'écriture. Le gouvernement travaille à un plan de réforme. L'avenir du NCE et "
        "un nouveau barème de notation pour le PSAC sont en discussion.",
    13: "Les syndicats d'enseignants voient les causes dans le système. L'un juge le programme dépassé et réclame un "
        "soutien précoce et individuel. Un autre exige des résultats par école et par matière, un plan de soutien et "
        "le remplacement du ministre.",
    14: "Le ministre cite deux priorités pour 2027. Ce sont la prévention du harcèlement et un meilleur accès aux "
        "mathématiques.",
    15: "Quel sera le taux au PSAC après le rattrapage ? La tendance à la baisse au School Certificate va-t-elle "
        "s'inverser ? Et quand le plan de réforme définitif sera-t-il prêt ?",
    16: "Vous trouverez tous les chiffres, les sources et les dernières informations dans notre dossier sur "
        "gazet.morisyen.de.",
}

TEXTE: dict[str, dict[int, str]] = {'en': TEXT_EN, 'fr': TEXT_FR}

ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('Prüfungen', 'exams', 'examens')],
    2: [('Cambridge', 'Cambridge', ''), ('School', 'School', ''), ('Higher', 'Higher', 'Higher')],
    3: [('wer', 'who', 'qui')],
    4: [('74', '74', '74')],
    5: [('Naturwissenschaft', 'science', 'sciences'), ('Geschichte', 'history', 'histoire')],
    6: [('77', '77', ''), ('71', '71', ''), ('Insel', 'island', 'île')],
    7: [('wiederholen', 'again', 'repasser'), ('Förderprogramm', 'support', 'soutien')],
    9: [('2024', '2024', '2024'), ('2025', '2025', '2025')],
    10: [('84', '84', '84'), ('78', '78', '78')],
    11: [('einzelne', 'some', 'certaines'), ('10', '10', '10')],
    12: [('rund', 'around', 'environ')],
    14: [('Vorbeugung', 'preventing', 'prévention'), ('besserer', 'better', 'meilleur')],
    16: [('im', 'in', 'dans')],
}

UI_EN: dict[str, str] = {
    'Schulprüfungen auf Mauritius': 'School exams in Mauritius',
    'Vier Prüfungen entscheiden über den Schulweg': 'Four exams decide the path through school',
    'Was wird geprüft, und wie fallen die Ergebnisse aus?': 'What is tested, and how do the results turn out?',
    'STAND: ANFANG JANUAR 2027': 'AS OF EARLY JANUARY 2027',
    'Ende der Grundschule': 'End of primary school', 'nach Grade 9': 'after Grade 9',
    'School Certificate': 'School Certificate', 'Higher School Certificate': 'Higher School Certificate',
    'Vier Prüfungen, vier Stufen': 'Four exams, four stages',
    'CAMBRIDGE-ABSCHLÜSSE DER SEKUNDARSCHULE': 'CAMBRIDGE QUALIFICATIONS IN SECONDARY SCHOOL',
    'Warum die Ergebnisse zählen': 'Why the results matter',
    'Für die Kinder': 'For the children',
    'Sie bestimmen Klasse, Akademie oder Ausbildungsweg.': 'They determine the class, academy or training route.',
    'Für die Schulen': 'For the schools', 'Die Quoten gelten als Gradmesser.': 'The pass rates serve as a yardstick.',
    'PSAC: bestanden im ersten Durchgang': 'PSAC: passed at the first sitting',
    '2026: 10.163 von 13.693 Kindern': '2026: 10,163 out of 13,693 children',
    'Der Vergleich hat eine Einschränkung': 'The comparison comes with a caveat',
    'Seit 2026 ohne die Modulprüfungen': 'Since 2026 without the modular assessments',
    'Naturwissenschaft': 'Science', 'Geschichte und Geografie': 'History and geography',
    'PSAC 2026: Wer besser abschnitt': 'PSAC 2026: who did better',
    'Mädchen': 'Girls', 'Jungen': 'Boys', 'Rodrigues': 'Rodrigues', 'Insel Mauritius': 'Island of Mauritius',
    'Wer das PSAC nicht besteht': 'Those who fail the PSAC',
    'Wiederholen': 'Resit', 'Die Prüfung kann noch einmal abgelegt werden.': 'The exam can be taken again.',
    'Förderprogramm': 'Support programme', 'Für Lesen und Schreiben.': 'For reading and writing.',
    'Nachprüfung': 'The resit', '3.072 Kinder nahmen teil. Ergebnisse am 6. Januar 2027.':
        '3,072 children took part. Results on 6 January 2027.',
    'NCE 2026': 'NCE 2026', 'bestanden': 'passed', 'Vorjahr:': 'Previous year:',
    'School Certificate: Die Quote sinkt': 'School Certificate: the pass rate is falling',
    'Ergebnisse für 2026: angekündigt für den 14. Januar 2027': 'Results for 2026: announced for 14 January 2027',
    'Oktober 2026: Prüfungen annulliert': 'October 2026: papers cancelled',
    'Einzelne Prüfungen von SC und HSC': 'Some SC and HSC papers',
    'Kandidaten erhalten ersatzweise ermittelte Noten': 'candidates receive assessed marks instead',
    'Was die Politik sagt und plant': 'What policymakers say and plan',
    'Rund 30 %': 'Around 30%',
    'der PSAC-Kandidaten ohne sicheres Lesen und Schreiben, laut Minister.':
        'of PSAC candidates lack secure reading and writing, the minister says.',
    'Reformplan': 'Reform plan',
    'Die Regierung arbeitet daran. Im Dezember war er noch in der Beratung.':
        'The government is working on it. In December it was still under discussion.',
    'Zur Debatte': 'Under discussion',
    'Die Zukunft des NCE und eine neue Notenskala für das PSAC.':
        'The future of the NCE and a new grading scale for the PSAC.',
    'Was die Lehrergewerkschaften sagen': "What the teachers' unions say",
    'Der Lehrplan sei veraltet. Sie fordert frühe, individuelle Förderung.':
        'Says the curriculum is outdated. It calls for early, individual support.',
    'Verlangt Ergebnisse je Schule und Fach, einen Förderplan und die Ablösung des Ministers.':
        'Demands results by school and subject, a support plan and the replacement of the minister.',
    'Schwerpunkte des Ministers für 2027': "The minister's priorities for 2027",
    'Mobbing': 'Bullying', 'Vorbeugung an den Schulen.': 'Prevention in schools.',
    'Mathematik': 'Mathematics', 'Ein besserer Zugang zum Fach.': 'Better access to the subject.',
    'Wie hoch ist die Quote nach der Nachprüfung?': 'How high is the rate after the resit?',
    'Dreht sich der Abwärtstrend?': 'Will the downward trend turn around?',
    'Wann liegt er fertig vor?': 'When will it be ready?', 'Offen bleibt': 'Still open',
    'DOSSIER: SCHULPRÜFUNGEN · STAND 31.12.2026': 'EXPLAINER: SCHOOL EXAMS · AS OF 31 DEC 2026',
    'Alle Zahlen, Quellen und neue Meldungen': 'All figures, sources and the latest news',
    'ZUM DOSSIER': 'TO THE EXPLAINER', 'Dossier': 'Explainer',
}

UI_FR: dict[str, str] = {
    'Schulprüfungen auf Mauritius': 'Les examens scolaires à Maurice',
    'Vier Prüfungen entscheiden über den Schulweg': 'Quatre examens décident du parcours scolaire',
    'Was wird geprüft, und wie fallen die Ergebnisse aus?': 'Que mesurent-ils, et quels sont les résultats ?',
    'STAND: ANFANG JANUAR 2027': 'SITUATION AU DÉBUT JANVIER 2027',
    'Ende der Grundschule': "Fin de l'école primaire", 'nach Grade 9': 'après la Grade 9',
    'School Certificate': 'School Certificate', 'Higher School Certificate': 'Higher School Certificate',
    'Vier Prüfungen, vier Stufen': 'Quatre examens, quatre étapes',
    'CAMBRIDGE-ABSCHLÜSSE DER SEKUNDARSCHULE': 'DIPLÔMES DE CAMBRIDGE AU SECONDAIRE',
    'Warum die Ergebnisse zählen': 'Pourquoi les résultats comptent',
    'Für die Kinder': 'Pour les enfants',
    'Sie bestimmen Klasse, Akademie oder Ausbildungsweg.': 'Ils déterminent la classe, l’académie ou la filière.',
    'Für die Schulen': 'Pour les écoles', 'Die Quoten gelten als Gradmesser.': 'Les taux servent de baromètre.',
    'PSAC: bestanden im ersten Durchgang': 'PSAC : réussite au premier passage',
    '2026: 10.163 von 13.693 Kindern': '2026 : 10 163 enfants sur 13 693',
    'Der Vergleich hat eine Einschränkung': 'La comparaison a une limite',
    'Seit 2026 ohne die Modulprüfungen': 'Depuis 2026 sans les évaluations modulaires',
    'Naturwissenschaft': 'Sciences', 'Geschichte und Geografie': 'Histoire-géographie',
    'PSAC 2026: Wer besser abschnitt': 'PSAC 2026 : qui a mieux réussi',
    'Mädchen': 'Filles', 'Jungen': 'Garçons', 'Rodrigues': 'Rodrigues', 'Insel Mauritius': 'Île Maurice',
    'Wer das PSAC nicht besteht': 'En cas d’échec au PSAC',
    'Wiederholen': 'Repasser', 'Die Prüfung kann noch einmal abgelegt werden.': "L'examen peut être repassé.",
    'Förderprogramm': 'Programme de soutien', 'Für Lesen und Schreiben.': 'En lecture et en écriture.',
    'Nachprüfung': 'Rattrapage', '3.072 Kinder nahmen teil. Ergebnisse am 6. Januar 2027.':
        '3 072 enfants y ont pris part. Résultats le 6 janvier 2027.',
    'NCE 2026': 'NCE 2026', 'bestanden': 'de réussite', 'Vorjahr:': 'Année précédente :',
    'School Certificate: Die Quote sinkt': 'School Certificate : le taux baisse',
    'Ergebnisse für 2026: angekündigt für den 14. Januar 2027': 'Résultats 2026 : annoncés pour le 14 janvier 2027',
    'Oktober 2026: Prüfungen annulliert': 'Octobre 2026 : des épreuves annulées',
    'Einzelne Prüfungen von SC und HSC': 'Certaines épreuves du SC et du HSC',
    'Kandidaten erhalten ersatzweise ermittelte Noten': 'candidats reçoivent des notes évaluées à la place',
    'Was die Politik sagt und plant': 'Ce que disent et prévoient les responsables',
    'Rund 30 %': 'Environ 30 %',
    'der PSAC-Kandidaten ohne sicheres Lesen und Schreiben, laut Minister.':
        'des candidats au PSAC ne maîtrisent pas la lecture et l’écriture, selon le ministre.',
    'Reformplan': 'Plan de réforme',
    'Die Regierung arbeitet daran. Im Dezember war er noch in der Beratung.':
        'Le gouvernement y travaille. En décembre, il était encore en discussion.',
    'Zur Debatte': 'En discussion',
    'Die Zukunft des NCE und eine neue Notenskala für das PSAC.':
        "L'avenir du NCE et un nouveau barème de notation pour le PSAC.",
    'Was die Lehrergewerkschaften sagen': "Ce que disent les syndicats d'enseignants",
    'Der Lehrplan sei veraltet. Sie fordert frühe, individuelle Förderung.':
        'Juge le programme dépassé. Elle réclame un soutien précoce et individuel.',
    'Verlangt Ergebnisse je Schule und Fach, einen Förderplan und die Ablösung des Ministers.':
        'Exige des résultats par école et par matière, un plan de soutien et le remplacement du ministre.',
    'Schwerpunkte des Ministers für 2027': 'Les priorités du ministre pour 2027',
    'Mobbing': 'Harcèlement', 'Vorbeugung an den Schulen.': 'Prévention dans les écoles.',
    'Mathematik': 'Mathématiques', 'Ein besserer Zugang zum Fach.': 'Un meilleur accès à la matière.',
    'Wie hoch ist die Quote nach der Nachprüfung?': 'Quel taux après le rattrapage ?',
    'Dreht sich der Abwärtstrend?': 'La baisse va-t-elle cesser ?',
    'Wann liegt er fertig vor?': 'Quand sera-t-il prêt ?', 'Offen bleibt': 'Ce qui reste ouvert',
    'DOSSIER: SCHULPRÜFUNGEN · STAND 31.12.2026': 'DOSSIER : EXAMENS SCOLAIRES · SITUATION AU 31.12.2026',
    'Alle Zahlen, Quellen und neue Meldungen': 'Tous les chiffres, les sources et les dernières informations',
    'ZUM DOSSIER': 'VERS LE DOSSIER', 'Dossier': 'Dossier',
}
UI: dict[str, dict[str, str]] = {'en': UI_EN, 'fr': UI_FR}

QUELLEN = [
    ('Statistics Mauritius – Education Statistics 2026',
     'https://statsmauritius.govmu.org/Documents/Statistics/ESI/2026/EI1953/Edu_Yr26_230926.pdf'),
    ('Défi Media – PSAC 2026, Bestehensquote',
     'https://defimedia.info/psac-2026-le-taux-de-reussite-recule-7422-contre-7690-en-2025'),
    ('Défi Media – PSAC 2026, Ergebnisse der Nachprüfung am 6. Januar',
     'https://defimedia.info/psac-2026-les-resultats-du-resit-attendus-le-6-janvier'),
    ('Le Mauricien – PSAC 2026',
     'https://www.lemauricien.com/actualites/societe/education-fin-de-cycle-primaire-psac-2026-taux-de-reussite-de-7422/725489/'),
    ('Défi Media – NCE 2026', 'https://defimedia.info/nce-2026-un-taux-de-reussite-de-702'),
    ('Défi Media – Ergebnisse des SC am 14. Januar 2027',
     'https://defimedia.info/examens-du-sc-les-candidats-fixes-sur-leur-sort-le-14-janvier-2027'),
    ('Défi Media – PSAC 2026, die Schule auf dem Prüfstand',
     'https://defimedia.info/psac-2026-derriere-le-recul-lecole-lepreuve-de-ses-priorites'),
    ('L’Express (über allAfrica) – ein System auf dem Prüfstand', 'https://fr.allafrica.com/stories/202612140489.html'),
    ('L’Express (über allAfrica) – Bilanz des Bildungsministers', 'https://fr.allafrica.com/stories/202612180461.html'),
    ('Le Mauricien – Schulbeginn 2027, Schwerpunkte des Ministers',
     'https://www.lemauricien.com/actualites/societe/education-rentree-scolaire-gungapersad-le-bullying-et-les-maths-2-priorites-pour-2027/726498/'),
]


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Vorschaubild-Grafik: vier Stufen (die vier Prüfungen), die letzte gelb."""
    import cairo

    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    c.set_source_rgb(*lv.NAVY)
    c.paint()
    x0, basis = breite - 410, 620
    for i, farbe in enumerate([WASSER, WASSER, GELB, GELB]):
        h = 150 + i * 105
        c.set_source_rgba(*farbe, 0.95)
        runde_box(c, x0 + i * 100, basis - h, 84, h, 10)
        c.fill()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Schulprüfungen:', 'Was PSAC, NCE,', 'SC und HSC sind'],
           'zahl': '74,22 %', 'zahl_text': 'beim PSAC 2026', 'stand': 'STAND: JAN. 2027', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['School exams:', 'PSAC, NCE,', 'SC and HSC'],
           'zahl': '74.22%', 'zahl_text': 'in the 2026 PSAC', 'stand': 'AS OF JAN 2027', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Examens :', 'PSAC, NCE,', 'SC et HSC'],
           'zahl': '74,22 %', 'zahl_text': 'au PSAC 2026', 'stand': 'SITUATION : JANV. 2027', 'foto': ''},
}

YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Schulprüfungen auf Mauritius: PSAC, NCE, SC und HSC erklärt (Jan. 2027) | Gazet Morisyen erklärt',
        'text': ('PSAC, NCE, School Certificate und Higher School Certificate entscheiden auf Mauritius über den '
                 'Schulweg. Wir erklären, was geprüft wird, wie die Bestehensquoten zuletzt ausfielen, was bei einem '
                 'Misserfolg geschieht, was Minister und Lehrergewerkschaften sagen und welche Ergebnisse noch '
                 'ausstehen.\n\n'
                 'Stand: Anfang Januar 2027. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (ElevenLabs, Stimme „Helmut“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Schule', 'Prüfungen', 'PSAC', 'NCE', 'School Certificate', 'HSC', 'Erklärvideo',
                 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'School exams in Mauritius: PSAC, NCE, SC and HSC explained (Jan 2027) | Gazet Morisyen explains',
        'text': ('The PSAC, the NCE, the School Certificate and the Higher School Certificate decide which path '
                 'children take through school in Mauritius. We explain what is tested, what the latest pass rates '
                 'were, what happens after a fail, what the minister and the teachers\' unions say, and which results '
                 'are still to come.\n\n'
                 'As of early January 2027. All figures, sources and latest news in our explainer:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'school', 'exams', 'PSAC', 'NCE', 'School Certificate', 'HSC', 'explainer',
                 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': 'Examens scolaires à Maurice : PSAC, NCE, SC et HSC expliqués (janv. 2027) | Gazet Morisyen explique',
        'text': ("Le PSAC, le NCE, le School Certificate et le Higher School Certificate décident du parcours scolaire "
                 "à Maurice. Nous expliquons ce qu'ils mesurent, quels ont été les derniers taux de réussite, ce qui "
                 "se passe en cas d'échec, ce que disent le ministre et les syndicats d'enseignants, et quels "
                 "résultats sont encore attendus.\n\n"
                 'Situation au début janvier 2027. Tous les chiffres, les sources et les dernières informations dans '
                 f'notre dossier :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': ('Remarque : la voix du narrateur est synthétique (Piper, voix « Siwis »). Graphismes et animations : '
               'Gazet Morisyen.'),
        'tags': ['Maurice', 'école', 'examens', 'PSAC', 'NCE', 'School Certificate', 'HSC', 'explication',
                 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
