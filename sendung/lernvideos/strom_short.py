"""
Short „Warum wird der Strom auf Mauritius knapp?“ (Dossier energie-ceb), Hochformat 1080 × 1920, rund eine Minute.
Grundlage sind allein Angaben aus dem Dossier. Zeichenhelfer (Ampel, Kraftwerk usw.) kommen aus lernvideos/strom.py.
Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image, ImageDraw

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import GRAU, HELL, L, NAVY, ROT, Szene, T, WASSER, WEISS, leinwand, phase, runde_box, text, zu_pil
from lernvideos.strom import (GELB, GELB_PIL, MINT_PIL, ROT_PIL, ampel, haken, kasten, klima, kohlehaufen, kraftwerk,
                              kreuz, passend, solarpanel, stern_blitz, tropfen_oel, windrad)

STAMM = 'lernvideo-strom-short'
STAND_DATUM = dt.date(2026, 12, 3)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/energie-ceb#kurz'
HOCHFORMAT = True  # YouTube Short, 1080 × 1920
MITTE = 520  # waagerechte Bildmitte, etwas links: rechts liegen bei Shorts die Bedienknöpfe


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    return zu_pil(fl)


def pz(v) -> str:
    return f'{v}%' if lv.SPRACHE == 'en' else f'{v} %'


def mono_passend(bild, xy, inhalt, breite, groesse, farbe, anker='ma', a=1.0):
    passend(bild, xy, inhalt, breite, groesse, farbe, anker, a, schrift=lambda g: es.mono(g, True))


def kopf(bild: Image.Image, inhalt: str, t: float, start: float, y: int = 230, farbe=es.HELLBLAU) -> None:
    mono_passend(bild, (MITTE, y), L(inhalt), 860, 34, farbe, 'ma', phase(t, start, 0.5))


def saeule(c, werte, starts, t, maximum, x0, x1, basis, hoehe):
    n = len(werte)
    breite = min(220, (x1 - x0) / n * 0.55)
    schritt = (x1 - x0) / n
    c.set_source_rgba(1, 1, 1, 0.6)
    c.set_line_width(3)
    c.move_to(x0 - 30, basis)
    c.line_to(x1 + 30, basis)
    c.stroke()
    lage = []
    for i, (_, wert, hervor) in enumerate(werte):
        p = phase(t, starts[i], 0.9)
        xm = x0 + schritt * (i + 0.5)
        h = hoehe * wert / maximum * p
        c.set_source_rgba(*(ROT if hervor else WASSER), 0.95 if p > 0 else 0)
        runde_box(c, xm - breite / 2, basis - h, breite, h + 0.01, 10)
        c.fill()
        c.rectangle(xm - breite / 2, basis - min(h, 10), breite, min(h, 10))
        c.fill()
        lage.append((xm, basis - h, p))
    return lage


# ----------------------------------------------------------------- Szene 1: Titel

def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, 0, 0.5)
    ampel(c, MITTE, 250 + 30 * (1 - a), 600, {'gelb': phase(t, 0.3, 0.5) * (0.85 + 0.15 * math.sin(t * 4))}, a)
    bild = zu_pil(fl)
    passend(bild, (MITTE, 930), L('Strom auf Mauritius'), 900, 84, es.WEISS, 'ma', phase(t, T(s, 0.5), 0.5))
    passend(bild, (MITTE, 1050), L('wird knapp.'), 900, 132, GELB_PIL, 'ma', phase(t, T(s, 1.7), 0.5))
    text(bild, (MITTE, 1260), '?', es.titel_schrift(190), ROT_PIL, 'ma', phase(t, T(s, 3.1), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 2: Inselnetz

def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    x0, y0, h = 250, 420, 420
    auf = phase(t, T(s, 0.9), 0.7)
    lv.insel_pfad(c, x0, y0, h)
    c.set_source_rgba(1, 1, 1, 0.12 * auf)
    c.fill_preserve()
    c.set_source_rgba(*HELL, 0.55 * auf)
    c.set_line_width(3)
    c.stroke()
    c.new_path()
    for i, (dx, dy) in enumerate(((150, 330), (270, 380), (360, 290))):
        kraftwerk(c, x0 + dx, y0 + dy, 90, phase(t, T(s, 1.6 + i * 0.2), 0.5), t)
    kab = phase(t, T(s, 2.6), 0.6)
    for xa, xb in ((235, 60), (835, 1010)):
        c.set_source_rgba(*HELL, 0.7 * kab)
        c.set_line_width(5)
        c.set_dash([16, 12])
        c.move_to(xa, 800)
        c.line_to(xa + (xb - xa) * kab, 800)
        c.stroke()
        c.set_dash([])
        kreuz(c, (xa + xb) / 2, 800, 50, phase(t, T(s, 3.2), 0.4))
    bild = zu_pil(fl)
    kopf(bild, 'INSELNETZ', t, T(s, 0.5), 260)
    mono_passend(bild, (MITTE, 900), L('kein Kabel zu den Nachbarländern'), 860, 30, es.HELLBLAU, 'ma',
                 phase(t, T(s, 3.2), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 3: Schweröl, Kohle, Erneuerbare

def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    b = 840
    x0 = MITTE - b / 2
    pa, pb, pc = phase(t, T(s, 2.3), 0.5), phase(t, T(s, 3.3), 0.5), phase(t, T(s, 4.6), 0.5)
    kasten(c, x0, 330, b, 290, pa, es_hell())
    kasten(c, x0, 650, b, 290, pb, es_hell())
    kasten(c, x0, 1000, b, 290, pc, WASSER)
    tropfen_oel(c, x0 + 150, 480, 220, pa)
    kohlehaufen(c, x0 + 150, 810, 230, pb)
    solarpanel(c, x0 + 90, 1170, 150, pc)
    windrad(c, x0 + 250, 1180, 170, pc, t)
    kl = phase(t, T(s, 0.8), 0.6)
    if kl > 0:
        c.set_source_rgba(*GELB, 0.9 * kl)
        c.set_line_width(7)
        c.move_to(x0 - 24, 330)
        c.line_to(x0 - 24, 330 + 610 * kl)
        c.stroke()
    bild = zu_pil(fl)
    kopf(bild, 'DEN GROSSTEIL DES STROMS', t, T(s, 0.8), 260, GELB_PIL)
    text(bild, (x0 + 360, 475), L('Schweröl'), es.titel_schrift(72), es.WEISS, 'lm', pa)
    text(bild, (x0 + 360, 795), L('Kohle'), es.titel_schrift(72), es.WEISS, 'lm', pb)
    text(bild, (x0 + 380, 1145), L('Erneuerbare'), es.titel_schrift(56), MINT_PIL, 'lm', pc)
    text(bild, (x0 + 380, 1215), L('tragen weniger bei'), es.text_schrift(34), es.HELLBLAU, 'lm',
         phase(t, T(s, 5.8), 0.5))
    return bild


def es_hell():
    return HELL


# ----------------------------------------------------------------- Szene 4: Reserve im Sommer

def szene_04(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('Verfügbar', 610, False), ('Bedarf', 600, False), ('Reserve', 10, True)]
    starts = [T(s, 1.6), T(s, 4.5), T(s, 7.2)]
    lage = saeule(c, werte, starts, t, 650, 130, 910, 1150, 640)
    bild = zu_pil(fl)
    kopf(bild, 'STROM IM SOMMER', t, T(s, 0.8), 260)
    for (label, wert, hervor), (xm, y, p) in zip(werte, lage):
        if p <= 0:
            continue
        text(bild, (xm, y - 70), f'{wert} MW', es.titel_schrift(50), ROT_PIL if hervor else es.WEISS, 'ma', min(1, p * 2))
        text(bild, (xm, 1175), L(label), es.mono(28, True), es.HELLBLAU, 'ma', min(1, p * 2))
    return bild


# ----------------------------------------------------------------- Szene 5: Abendspitze und Zuwachs

def szene_05(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    klima(c, MITTE, 520, 320, phase(t, T(s, 2.9), 0.6), t)
    x0, skala = 100, 14.0
    for lo, hi, farbe, st, y in ((40, 50, ROT, 5.2, 960), (15, 20, WASSER, 8.8, 1210)):
        p = phase(t, T(s, st), 0.8)
        c.set_source_rgba(*farbe, 0.95 * (p > 0))
        runde_box(c, x0, y, skala * lo * p + 0.01, 80, 12)
        c.fill()
        c.set_source_rgba(*farbe, 0.5 * p)
        c.rectangle(x0 + skala * lo, y, skala * (hi - lo) * p, 80)
        c.fill()
    bild = zu_pil(fl)
    kopf(bild, 'SPITZE AM FRÜHEN ABEND', t, T(s, 0.8), 260)
    for lo, hi, name, farbe, st, y in ((40, 50, 'Zuletzt', ROT_PIL, 5.2, 960), (15, 20, 'Üblich', MINT_PIL, 8.8, 1210)):
        p = phase(t, T(s, st), 0.6)
        text(bild, (x0, y - 22), f'{L(name)}  +{lo}–{hi} MW', es.titel_schrift(48), farbe, 'ld', p)
    return bild


# ----------------------------------------------------------------- Szene 6: Ausfall und gelbe Warnstufe

def szene_06(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    kraftwerk(c, MITTE, 640, 380, phase(t, T(s, 0.5), 0.6), t, rauch=phase(t, T(s, 1.9), 0.3) < 0.1)
    kx = phase(t, T(s, 1.9), 0.4)
    if kx > 0:
        kreuz(c, MITTE - 70, 560, 150, kx)
    ap = phase(t, T(s, 5.4), 0.6)
    ampel(c, MITTE, 740, 400, {'gelb': ap * (0.85 + 0.15 * math.sin(t * 4))}, ap)
    bild = zu_pil(fl)
    kopf(bild, 'GROSSE EINHEIT FÄLLT AUS', t, T(s, 0.5), 230, ROT_PIL if kx > 0 else es.HELLBLAU)
    text(bild, (MITTE, 1200), L('Gelbe Warnstufe'), es.titel_schrift(84), GELB_PIL, 'ma', phase(t, T(s, 5.9), 0.5))
    mono_passend(bild, (MITTE, 1320), L('zuletzt bis Donnerstagabend'), 860, 34, es.HELLBLAU, 'ma',
                 phase(t, T(s, 7.4), 0.5))
    return bild


# ----------------------------------------------------------------- Szene 7: Rot

def szene_07(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, T(s, 0.8), 0.5)
    ampel(c, MITTE, 280, 500, {'rot': a * (0.85 + 0.15 * math.sin(t * 4))}, a)
    ok = phase(t, T(s, 3.3), 0.5)
    haken(c, 190, 1260, 70, ok)
    bild = zu_pil(fl)
    text(bild, (MITTE, 860), L('ROT'), es.titel_schrift(128), ROT_PIL, 'ma', a)
    passend(bild, (MITTE, 1040), L('Abschaltungen drohen'), 880, 64, es.WEISS, 'ma', phase(t, T(s, 1.5), 0.5))
    text(bild, (260, 1260), L('Bisher: keine'), es.titel_schrift(64), MINT_PIL, 'lm', ok)
    return bild


# ----------------------------------------------------------------- Szene 8: Ziele

def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    werte = [('Heute', 610, False), ('Ziel 2027', 675, False)]
    starts = [T(s, 0.8), T(s, 3.2)]
    lage = saeule(c, werte, starts, t, 700, 150, 880, 900, 420)
    x0, x1, y = 100, 980, 1180
    c.set_source_rgba(1, 1, 1, 0.12 * phase(t, T(s, 6.6), 0.5))
    runde_box(c, x0, y, x1 - x0, 90, 14)
    c.fill()
    p = phase(t, T(s, 8.4), 1.0)
    c.set_source_rgba(*WASSER, 0.95 * (p > 0))
    runde_box(c, x0, y, (x1 - x0) * 0.6 * p + 0.01, 90, 14)
    c.fill()
    bild = zu_pil(fl)
    kopf(bild, 'AUSBLICK', t, T(s, 0.5), 260)
    for (label, wert, _), (xm, yy, pp) in zip(werte, lage):
        if pp <= 0:
            continue
        text(bild, (xm, yy - 66), f'{wert} MW', es.titel_schrift(48), MINT_PIL if wert == 675 else es.WEISS, 'ma', min(1, pp * 2))
        text(bild, (xm, 925), L(label), es.mono(28, True), es.HELLBLAU, 'ma', min(1, pp * 2))
    text(bild, (x0, y - 28), L('Erneuerbarer Strom bis 2030'), es.mono(30, True), es.HELLBLAU, 'ld', phase(t, T(s, 6.6), 0.5))
    text(bild, (x0 + 24, y + 45), pz(60), es.titel_schrift(60), NAVY_TEXT, 'lm', p)
    return bild


NAVY_TEXT = (13, 32, 62)


# ----------------------------------------------------------------- Szene 9: Schlusskarte

def szene_09(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    schluss = phase(t, T(s, 0.5), 0.6)
    c.set_source_rgba(*GELB, schluss)
    runde_box(c, MITTE - 60, 1180, 120, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    logo = es.logo_weiss(220, round(schluss, 2))
    bild.paste(logo, (MITTE - 110, 560), logo)
    text(bild, (MITTE, 860), 'gazet.morisyen.de', es.titel_schrift(76), anker='ma', deckkraft=phase(t, T(s, 1.4), 0.6))
    text(bild, (MITTE, 980), L('Dossier Strom und CEB'), es.text_schrift(44), es.HELLBLAU, 'ma', phase(t, T(s, 0.9), 0.6))
    text(bild, (MITTE, 1060), L('Stand: 3.12.2026').upper(), es.mono(28, True), GELB_PIL, 'ma', phase(t, T(s, 2.0), 0.6))
    return bild


SZENEN = [
    Szene(1, 'Strom auf Mauritius wird knapp. Warum?', '', szene_01),
    Szene(2, 'Die Insel hat ein eigenes Netz, ohne Verbindung zu Nachbarländern.', 'Dossier', szene_02),
    Szene(3, 'Den Großteil des Stroms liefern Schweröl und Kohle. Erneuerbare tragen weniger bei.', 'CEB',
          szene_03),
    Szene(4, 'Im Sommer stehen rund 610 Megawatt bereit, gebraucht werden etwa 600. Die Reserve beträgt rund 10 '
             'Megawatt.', 'Newsmoris', szene_04, pause_nach=1.2),
    Szene(5, 'Die Spitze kommt am frühen Abend, wenn Klimaanlagen laufen. Zuletzt stieg der Bedarf um 40 bis 50 '
             'Megawatt, üblich sind 15 bis 20.', 'Newsmoris', szene_05, pause_nach=1.2),
    Szene(6, 'Fällt eine große Einheit aus, wird es eng. Der CEB löste deshalb die gelbe Warnstufe aus, zuletzt bis Donnerstagabend.', "L'Express, Défi Media", szene_06),
    Szene(7, 'Bei Rot drohen Abschaltungen. Bisher gab es keine.', 'Dossier', szene_07,
          pause_nach=1.2),
    Szene(8, 'Für 2027 peilt der CEB 675 Megawatt an. Bis 2030 sollen 60 Prozent des Stroms erneuerbar sein.', 'Newsmoris, EDB', szene_08, pause_nach=1.2),
    Szene(9, 'Mehr im Dossier auf gazet.morisyen.de.', '', szene_09,
          pause_nach=1.4),
]

TEXTE = {
    'en': {
        1: 'Electricity in Mauritius is running short. Why?',
        2: 'The island has its own grid, with no connection to neighbouring countries.',
        3: 'Most of the electricity comes from heavy fuel oil and coal. Renewables contribute less.',
        4: 'In summer, around 610 megawatts are available, and about 600 are needed. The reserve is around 10 '
           'megawatts.',
        5: 'The peak comes in the early evening, when air conditioners are running. Demand recently rose by 40 to '
           '50 megawatts, while 15 to 20 is usual.',
        6: 'If a large unit fails, things get tight. So the CEB triggered the yellow alert, most recently until Thursday evening.',
        7: 'At red, power cuts loom. So far there have been none.',
        8: 'For 2027, the CEB is aiming for 675 megawatts. By 2030, 60 per cent of the electricity is meant to be renewable.',
        9: 'More in our explainer at gazet.morisyen.de.',
    },
    'fr': {
        1: "L'électricité manque à Maurice. Pourquoi ?",
        2: "L'île a son propre réseau, sans liaison avec les pays voisins.",
        3: "L'essentiel de l'électricité vient du fioul lourd et du charbon. Les renouvelables contribuent moins.",
        4: "En été, environ 610 mégawatts sont disponibles, pour un besoin d'environ 600. La réserve est d'environ "
           "10 mégawatts.",
        5: "La pointe arrive en début de soirée, quand les climatiseurs tournent. La demande a récemment progressé "
           "de 40 à 50 mégawatts, contre 15 à 20 habituellement.",
        6: "Si un grand groupe tombe en panne, la situation devient tendue. Le CEB a donc déclenché l'alerte jaune, dernièrement jusqu'à jeudi soir.",
        7: "Au rouge, des coupures menacent. Il n'y en a pas eu jusqu'ici.",
        8: "Pour 2027, le CEB vise 675 mégawatts. D'ici 2030, 60 pour cent de l'électricité doivent être renouvelables.",
        9: "Plus d'informations dans notre dossier sur gazet.morisyen.de.",
    },
}
# Wort-Anker je Szene (deutsches, englisches, französisches Wort); siehe lernvideos/strom.py
ANKER: dict[int, list[tuple[str, str, str]]] = {
    1: [('wird', 'is', 'manque')],
    2: [('eigenes', 'own', 'propre'), ('Netz', 'grid,', 'réseau'), ('Verbindung', 'connection', 'liaison'),
        ('Nachbarländern.', 'neighbouring', 'voisins')],
    3: [('Großteil', 'Most', 'essentiel'), ('Öl', 'oil', 'lourd'), ('Kohle.', 'coal.', 'charbon'),
        ('Erneuerbare', 'Renewables', 'renouvelables')],
    4: [('Sommer', 'summer', 'été'), ('610', '', '610'), ('600.', '600', '600'), ('Reserve', 'reserve', 'réserve'),
        ('10', '10', '10')],
    5: [('Klimaanlagen', 'conditioners', 'climatiseurs'), ('Zuletzt', 'recently', 'récemment'), ('40', '40', '40'),
        ('15', '15', '')],
    6: [('große', 'large', 'grand'), ('aus,', 'fails,', 'panne,'), ('gelbe', 'yellow', 'jaune'),
        ('zuletzt', 'recently', 'dernièrement'), ('Donnerstagabend.', 'Thursday', 'jeudi')],
    7: [('Abschaltungen.', 'cuts', 'coupures')],
    8: [('2027', '2027,', '2027'), ('675', '675', '675'), ('2030', '2030,', '2030'), ('60', '60', '60')],
    9: [],
}

UI_EN: dict[str, str] = {
    'Strom auf Mauritius': 'Electricity in Mauritius', 'wird knapp.': 'is running short.', 'INSELNETZ': 'ISLAND GRID',
    'kein Kabel zu den Nachbarländern': 'no cable to neighbouring countries',
    'DEN GROSSTEIL DES STROMS': 'MOST OF THE ELECTRICITY', 'Schweröl': 'Heavy fuel oil', 'Kohle': 'Coal',
    'Erneuerbare': 'Renewables', 'tragen weniger bei': 'contribute less', 'STROM IM SOMMER': 'ELECTRICITY IN SUMMER',
    'Verfügbar': 'Available', 'Bedarf': 'Demand', 'Reserve': 'Reserve',
    'SPITZE AM FRÜHEN ABEND': 'PEAK IN THE EARLY EVENING', 'Zuletzt': 'Recently', 'Üblich': 'Usual',
    'GROSSE EINHEIT FÄLLT AUS': 'LARGE UNIT FAILS', 'Gelbe Warnstufe': 'Yellow alert',
    'zuletzt bis Donnerstagabend': 'most recently until Thursday evening', 'ROT': 'RED',
    'Abschaltungen drohen': 'Power cuts loom', 'Bisher: keine': 'So far: none', 'AUSBLICK': 'OUTLOOK',
    'Heute': 'Today', 'Ziel 2027': 'Target 2027', 'Erneuerbarer Strom bis 2030': 'Renewable electricity by 2030',
    'Dossier Strom und CEB': 'Explainer: electricity and the CEB', 'Stand: 3.12.2026': 'As of 3 Dec 2026',
    'Dossier': 'Explainer',
}
UI_FR: dict[str, str] = {
    'Strom auf Mauritius': "L'électricité à Maurice", 'wird knapp.': 'se fait rare.', 'INSELNETZ': 'RÉSEAU INSULAIRE',
    'kein Kabel zu den Nachbarländern': 'aucun câble vers les pays voisins',
    'DEN GROSSTEIL DES STROMS': "L'ESSENTIEL DE L'ÉLECTRICITÉ", 'Schweröl': 'Fioul lourd', 'Kohle': 'Charbon',
    'Erneuerbare': 'Renouvelables', 'tragen weniger bei': 'contribuent moins',
    'STROM IM SOMMER': "L'ÉLECTRICITÉ EN ÉTÉ", 'Verfügbar': 'Disponible', 'Bedarf': 'Besoin', 'Reserve': 'Réserve',
    'SPITZE AM FRÜHEN ABEND': 'POINTE EN DÉBUT DE SOIRÉE', 'Zuletzt': 'Récemment', 'Üblich': 'Habituel',
    'GROSSE EINHEIT FÄLLT AUS': 'UN GRAND GROUPE EN PANNE', 'Gelbe Warnstufe': 'Alerte jaune',
    'zuletzt bis Donnerstagabend': "dernièrement jusqu'à jeudi soir", 'ROT': 'ROUGE',
    'Abschaltungen drohen': 'Risque de coupures', 'Bisher: keine': "Jusqu'ici : aucune", 'AUSBLICK': 'PERSPECTIVES',
    'Heute': "Aujourd'hui", 'Ziel 2027': 'Objectif 2027',
    'Erneuerbarer Strom bis 2030': "Électricité renouvelable d'ici 2030",
    'Dossier Strom und CEB': 'Dossier électricité et CEB', 'Stand: 3.12.2026': 'Situation au 3.12.2026',
    'Dossier': 'Dossier',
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
    ('Défi Media – gelbe Alarmstufe bis Donnerstagabend', 'https://defimedia.info/ceb-lalerte-jaune-maintenue-jusqua-ce-jeudi-soir'),
    ('Newsmoris – 10 MW Reserve',
     'https://newsmoris.com/mauritius-grid-faces-tight-10-mw-reserve-margin-as-summer-demand-surges/'),
    ('Newsmoris – 675 MW Ziel', 'https://newsmoris.com/ceb-targets-675-mw-capacity-to-avert-summer-grid-power-cuts/'),
    ('CEB – Production overview', 'https://ceb.mu/our-activities/production-overview'),
    ('EDB Mauritius – Renewable Energy', 'https://edbmauritius.org/renewable-energy'),
]


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Bildteil des Vorschaubilds: gelb leuchtende Ampel mit Blitz."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    verlauf = cairo.LinearGradient(0, 0, 0, hoehe)
    verlauf.add_color_stop_rgb(0, *lv.hex_rgb(es.NAVY))
    verlauf.add_color_stop_rgb(1, *lv.hex_rgb(es.NAVY_TIEF))
    c.set_source(verlauf)
    c.paint()
    ampel(c, breite / 2, 40, hoehe * 0.78, {'gelb': 1.0}, 1.0)
    stern_blitz(c, breite / 2, hoehe * 0.78 + 90, 110, 0.95)
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU_FOTO = None
VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Warum wird', 'der Strom', 'knapp?'], 'zahl': '10 MW',
           'zahl_text': 'Reserve im Sommer', 'stand': 'STAND: DEZ. 2026', 'foto': ''},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Why is the', 'electricity', 'running short?'],
           'zahl': '10 MW', 'zahl_text': 'summer reserve', 'stand': 'AS OF DEC 2026', 'foto': ''},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Pourquoi', "l'électricité", 'manque-t-elle ?'],
           'zahl': '10 MW', 'zahl_text': "de réserve l'été", 'stand': 'SITUATION : DÉC. 2026', 'foto': ''},
}

YOUTUBE = {
    'de': {
        'datei': STAMM,
        'titel': 'Warum wird der Strom auf Mauritius knapp? #Shorts | Gazet Morisyen erklärt',
        'text': ('Warum wird der Strom auf Mauritius knapp? Inselnetz, Brennstoffe, nur rund 10 Megawatt Reserve im '
                 'Sommer, die gelbe Warnstufe des CEB und der Ausblick bis 2030.\n\n'
                 f'Stand: 3. Dezember 2026. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Strom', 'CEB', 'Stromversorgung', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': f'{STAMM}-en',
        'titel': 'Why is electricity running short in Mauritius? #Shorts | Gazet Morisyen explains',
        'text': ('Why is electricity running short in Mauritius? The island grid, fuels, a summer reserve of only '
                 'around 10 megawatts, the CEB yellow alert and the outlook to 2030.\n\n'
                 f'As of 3 December 2026. All figures, sources and latest news in our explainer:\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'electricity', 'CEB', 'power supply', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': f'{STAMM}-fr',
        'titel': "Pourquoi l'électricité manque-t-elle à Maurice ? #Shorts | Gazet Morisyen explique",
        'text': ("Pourquoi l'électricité manque-t-elle à Maurice ? Le réseau insulaire, les combustibles, une réserve "
                 "estivale d'environ 10 mégawatts seulement, l'alerte jaune du CEB et les perspectives jusqu'en "
                 "2030.\n\n"
                 f"Situation au 3 décembre 2026. Chiffres, sources et dernières informations dans notre dossier :\n{DOSSIER_URL}"),
        'quellen': 'Sources',
        'foto': '',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'électricité', 'CEB', 'approvisionnement en électricité', 'Shorts', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
