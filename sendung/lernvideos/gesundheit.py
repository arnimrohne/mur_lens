"""
Lernvideo „Wie funktioniert die Gesundheitsversorgung auf Mauritius?“ (Dossier gesundheit, Stand 21.12.2026).
Grundlage ist allein das Dossier.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import cairo
from PIL import Image

import lernvideo as lv
from PIL import ImageDraw

from lernvideo import B, HELL, L, NAVY, ROT, Szene, WASSER, ueberschrift, runde_box, text, zahl_de, zu_pil, leinwand, phase
import erzeuge_sendung as es
from lernvideos.strom import passend

MINT_PIL = (140, 235, 190)
MINT = (0.55, 0.92, 0.75)
ROT_PIL = (255, 120, 128)

STAMM = 'lernvideo-gesundheit'
STAND_DATUM = dt.date(2026, 12, 21)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/gesundheit'
FOTO_SEITE = ''


def szene_platzhalter(t: float, s: Szene) -> Image.Image:
    """Platzhalter, bis die Animationen nach der Freigabe des Tons gebaut werden."""
    fl, _c = leinwand()
    return zu_pil(fl)


# ----------------------------------------------------------------- Szenen 1–5 (Pilot), Zeiten an den Wörtern

def wz(s: Szene, wort: str, vor: float = 0.25) -> float:
    """Zeit des ersten Wortes in der Szene, das wort enthält (Sekunden ab Szenenbeginn), leicht vorgezogen."""
    for zeit, w in lv.worte_laden('de').get(s.nr, []):
        if wort.lower() in w.lower():
            return lv.T(s, max(0.0, zeit - vor))
    raise KeyError(f'Szene {s.nr}: Wort „{wort}“ nicht gefunden')


def saeule(c, xm: float, basis: float, hoehe: float, p: float, farbe) -> None:
    breite = 200
    h = hoehe * p
    c.set_source_rgba(*farbe, 0.95 if p > 0 else 0)
    runde_box(c, xm - breite / 2, basis - h, breite, h + 0.01, 10)
    c.fill()


def szene_01(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    auf = phase(t, 0.0, 0.7)
    punkt = lv.insel_pfad(c, 230, 260, 520)
    c.set_source_rgba(1, 1, 1, 0.12 * auf)
    c.fill_preserve()
    c.set_source_rgba(*HELL, 0.5 * auf)
    c.set_line_width(3)
    c.stroke()
    c.new_path()
    bild = zu_pil(fl)
    text(bild, (1000, 330), L('Staatliches Krankenhaus'), es.titel_schrift(64), es.WEISS, 'la',
         phase(t, wz(s, 'Krankenhaus'), 0.5))
    text(bild, (1000, 430), L('Grundversorgung'), es.titel_schrift(64), MINT_PIL, 'la',
         phase(t, wz(s, 'Grundversorgung'), 0.5))
    text(bild, (1000, 530), L('weitgehend kostenlos'), es.titel_schrift(64), MINT_PIL, 'la',
         phase(t, wz(s, 'kostenlos'), 0.5))
    lv.rahmen(bild, s.quelle, '')
    return bild


def szene_02(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    karten = [(wz(s, 'Privat'), 'Privatklinik', 'Für Menschen mit eigenem Budget oder Versicherung'),
              (wz(s, 'staatlichen'), 'Staatliche Einrichtung', 'Für die Grundversorgung der Mehrheit')]
    for i, (zeit, _, _) in enumerate(karten):
        p = phase(t, zeit, 0.5)
        c.set_source_rgba(1, 1, 1, 0.1 * p)
        runde_box(c, 300 + i * 540, 300 + 40 * (1 - p), 480, 460, 20)
        c.fill()
        c.set_source_rgba(*WASSER, p)
        runde_box(c, 300 + i * 540, 300 + 40 * (1 - p), 480, 12, 6)
        c.fill()
    bild = zu_pil(fl)
    ueberschrift(bild, L('Zwei Wege'), t)
    z = ImageDraw.Draw(bild)
    for i, (zeit, kopf, zeile) in enumerate(karten):
        p = phase(t, zeit, 0.5)
        x = 300 + i * 540 + 240
        text(bild, (x, 360), L(kopf), es.titel_schrift(44), anker='ma', deckkraft=p)
        for k, zl in enumerate(es.umbrechen(z, L(zeile), es.text_schrift(34), 420)):
            text(bild, (x, 450 + k * 46), zl, es.text_schrift(34), es.HELLBLAU, 'ma', p)
    lv.rahmen(bild, s.quelle, '')
    return bild


def szene_03(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    ebenen = [('Gesundheitszentren', 'Gesundheitszentren'), ('Area Health Centres', 'Health'),
              ('Regional- und Bezirkskrankenhäuser', 'Darüber'), ('Fachkliniken', 'Fachkliniken')]
    zeiten = [wz(s, 'Gesundheitszentren'), wz(s, 'Gesundheitszentren'), wz(s, 'Darüber'), wz(s, 'Darüber', 0.0)]
    for i in range(4):
        p = phase(t, zeiten[i], 0.6)
        y = 760 - i * 150
        c.set_source_rgba(*(WASSER if i < 2 else HELL), 0.35 * p)
        runde_box(c, 380 + i * 60, y, 1160 - i * 120, 110, 16)
        c.fill()
    bild = zu_pil(fl)
    ueberschrift(bild, L('Das System ist in Stufen aufgebaut'), t)
    for i, (name, _) in enumerate(ebenen):
        p = phase(t, zeiten[i], 0.6)
        y = 760 - i * 150
        text(bild, (B / 2, y + 55), L(name), es.titel_schrift(48), es.WEISS, 'mm', p)
    lv.rahmen(bild, s.quelle, '')
    return bild


def szene_04(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    basis, hoehe, maximum = 820, 520, 4000
    saeulen = [(wz(s, '3604'), 'Juni 2024', 3604, False, 700), (wz(s, '3831'), 'Juni 2025', 3831, True, 1200)]
    for zeit, _, wert, hervor, xm in saeulen:
        p = phase(t, zeit, 0.9)
        saeule(c, xm, basis, hoehe * wert / maximum, p, ROT if hervor else WASSER)
    c.set_source_rgba(1, 1, 1, 0.6)
    c.set_line_width(3)
    c.move_to(520, basis)
    c.line_to(1400, basis)
    c.stroke()
    bild = zu_pil(fl)
    for zeit, label, wert, hervor, xm in saeulen:
        p = phase(t, zeit, 0.9)
        kopf = (255, 120, 128) if hervor else es.WEISS
        text(bild, (xm, basis - hoehe * wert / maximum - 74), zahl_de(wert * p, 0), es.titel_schrift(56), kopf,
             'ma', min(1.0, p * 2))
        text(bild, (xm, basis + 22), L(label), es.mono(26, True), es.HELLBLAU, 'ma', min(1.0, p * 2))
    text(bild, (B / 2, 900), L('176 Stationen'), es.titel_schrift(44), MINT_PIL, 'ma', phase(t, wz(s, '176'), 0.5))
    ueberschrift(bild, L('Verfügbare Betten'), t)
    lv.rahmen(bild, s.quelle, '')
    return bild


def szene_05(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    auf = phase(t, wz(s, 'rund'), 0.6)
    c.set_source_rgba(1, 1, 1, 0.08 * auf)
    runde_box(c, 460, 320, 1000, 400, 24)
    c.fill()
    c.set_source_rgba(*ROT, 0.9 * auf)
    runde_box(c, 460, 320, 1000, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    ueberschrift(bild, L('Kostenlose Gesundheitsversorgung'), t)
    text(bild, (B / 2, 400), zahl_de(19.8 * auf, 1) + ' ' + L('Mrd.'), es.titel_schrift(130), ROT_PIL, 'ma', auf)
    text(bild, (B / 2, 590), L('Rupien'), es.titel_schrift(48), es.WEISS, 'ma', auf)
    text(bild, (B / 2, 780), L('Haushalt 2026/27'), es.mono(30, True), es.HELLBLAU, 'ma', phase(t, wz(s, 'Haushalt'), 0.5))
    lv.rahmen(bild, s.quelle, '')
    return bild


def wz_fb(s: Szene, wort: str, fallback: float, vor: float = 0.25) -> float:
    """Wie wz, nimmt aber fallback, wenn das Wort nicht erkannt wurde."""
    try:
        return wz(s, wort, vor)
    except KeyError:
        return fallback


def szene_06(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    auf = phase(t, wz(s, 'Rupi'), 0.6)
    c.set_source_rgba(1, 1, 1, 0.08 * auf)
    runde_box(c, 180, 300, 700, 360, 24)
    c.fill()
    c.set_source_rgba(*MINT, 0.9 * auf)
    runde_box(c, 180, 300, 700, 10, 5)
    c.fill()
    bild = zu_pil(fl)
    text(bild, (530, 420), zahl_de(1.5 * auf, 1) + ' ' + L('Mrd.'), es.titel_schrift(120), MINT_PIL, 'ma', auf)
    text(bild, (530, 580), L('Rupien'), es.titel_schrift(48), es.WEISS, 'ma', auf)
    zeilen = [('Modernisierung', wz(s, 'Modern')), ('Ausbau', wz(s, 'Ausbau')),
              ('SSRN-Krankenhaus', wz_fb(s, 'SSR', 8.0))]
    for k, (wort, zeit) in enumerate(zeilen):
        p = phase(t, zeit, 0.5)
        text(bild, (1000, 380 + k * 120), L(wort), es.titel_schrift(56), es.WEISS, 'la', p)
        c2 = ImageDraw.Draw(bild)
        c2.ellipse((940, 400 + k * 120, 960, 420 + k * 120), fill=MINT_PIL) if p > 0.5 else None
    lv.rahmen(bild, s.quelle, '')
    return bild


def szene_07(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    karten = [(wz(s, 'Betten'), 'Betten'), (wz(s, 'Personal'), 'Personal')]
    for i, (zeit, _) in enumerate(karten):
        p = phase(t, zeit, 0.5)
        c.set_source_rgba(1, 1, 1, 0.1 * p)
        runde_box(c, 300 + i * 700, 320, 620, 240, 20)
        c.fill()
        c.set_source_rgba(*ROT, p)
        runde_box(c, 300 + i * 700, 320, 620, 12, 6)
        c.fill()
    bild = zu_pil(fl)
    ueberschrift(bild, L('Was knapp bleibt'), t)
    for i, (zeit, wort) in enumerate(karten):
        p = phase(t, zeit, 0.5)
        text(bild, (610 + i * 700, 380), L(wort), es.titel_schrift(64), es.WEISS, 'ma', p)
        text(bild, (610 + i * 700, 480), L('bleiben knapp'), es.text_schrift(36), es.HELLBLAU, 'ma', p)
    text(bild, (B / 2, 660), L('Wartezeiten'), es.titel_schrift(52), ROT_PIL, 'ma', phase(t, wz(s, 'Wartezeiten'), 0.5))
    text(bild, (B / 2, 760), L('Volle Stationen'), es.titel_schrift(52), ROT_PIL, 'ma', phase(t, wz(s, 'volle'), 0.5))
    lv.rahmen(bild, s.quelle, '')
    return bild


def szene_08(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    fragen = [(wz(s, 'Wartezeiten'), 'Wartezeit für Operationen', 'keine aktuellen Zahlen'),
              (wz(s, 'SSR', 1.2), 'Neues SSRN-Krankenhaus', 'Wann fertig? Was kostet es?')]
    for i, (zeit, _, _) in enumerate(fragen):
        p = phase(t, zeit, 0.6)
        c.set_source_rgba(1, 1, 1, 0.1 * p)
        runde_box(c, 240 + i * 740, 320, 700, 440, 24)
        c.fill()
    bild = zu_pil(fl)
    ueberschrift(bild, L('Offen bleibt'), t)
    z = ImageDraw.Draw(bild)
    for i, (zeit, kopf, zeile) in enumerate(fragen):
        p = phase(t, zeit, 0.6)
        x = 590 + i * 740
        text(bild, (x, 350), '?', es.titel_schrift(110), ROT_PIL, 'ma', p)
        for k, zl in enumerate(es.umbrechen(z, L(kopf), es.titel_schrift(46), 620)):
            text(bild, (x, 510 + k * 58), zl, es.titel_schrift(46), es.WEISS, 'ma', p)
        text(bild, (x, 660), L(zeile), es.text_schrift(34), MINT_PIL, 'ma', p)
    lv.rahmen(bild, s.quelle, '')
    return bild


def szene_09(t: float, s: Szene) -> Image.Image:
    fl, _c = leinwand()
    bild = zu_pil(fl)
    a = phase(t, 0.5, 0.6)
    if a > 0:
        logo = es.logo_weiss(150)
        logo.putalpha(logo.getchannel('A').point(lambda v: round(v * a)))
        bild.paste(logo, (260, 300), logo)
    text(bild, (440, 330), 'gazet.morisyen.de', es.titel_schrift(96), deckkraft=a)
    passend(bild, (444, 470), L('DOSSIER: GESUNDHEIT · STAND 21.12.2026'), 880, 30, es.HELLBLAU, 'la', a,
            schrift=lambda g: es.mono(g, True))
    passend(bild, (444, 530), L('Alle Zahlen, Quellen und neue Meldungen'), 880, 38, es.WEISS, 'la',
            phase(t, lv.T(s, 0.9), 0.5), schrift=es.text_schrift)
    q = phase(t, lv.T(s, 3.7), 0.5)
    if q > 0:
        qr = lv.qr_bild(300, DOSSIER_URL)
        bild.paste(Image.blend(Image.new('RGB', qr.size, es.NAVY), qr, q), (1380, 280))
        text(bild, (1530, 600), L('ZUM DOSSIER'), es.mono(26, True), es.HELLBLAU, 'ma', q)
    lv.rahmen(bild, s.quelle, '')
    return bild


SZENEN = [
    Szene(1, 'Die meisten Menschen auf Mauritius gehen zuerst ins staatliche Krankenhaus. Die Grundversorgung ist '
             'für sie weitgehend kostenlos.', 'Dossier', szene_01),
    Szene(2, 'Wer sich eine Privatklinik leisten kann, hat eine Alternative. Wer nicht, ist auf die staatlichen '
             'Einrichtungen angewiesen. Stand: Ende Dezember 2026.', 'Dossier', szene_02, pause_nach=1.4),
    Szene(3, 'Das System ist in Stufen aufgebaut. Es gibt Gesundheitszentren und größere Gebietszentren. Darüber stehen Regional- '
             'und Bezirkskrankenhäuser sowie Fachkliniken.', 'Jahresbericht 2024/25', szene_03),
    Szene(4, 'Im Juni 2024 standen 3.604 Betten zur Verfügung. Im Juni 2025 waren es 3.831, verteilt auf 176 Stationen.',
          'Jahresbericht 2024/25', szene_04),
    Szene(5, 'Für kostenlose Gesundheitsversorgung sieht der Haushalt 2026 bis 2027 rund 19,8 Milliarden Rupien vor.',
          'UN-Policy-Brief', szene_05),
    Szene(6, 'Rund 1,5 Milliarden Rupien fließen in Modernisierung und Ausbau. Darin enthalten ist der Neubau des '
             'SSRN-Krankenhauses.', 'EY-Synopsis', szene_06),
    Szene(7, 'Trotzdem bleiben Betten und Personal knapp. Wartezeiten und volle Stationen sind in den staatlichen '
             'Häusern ein wiederkehrendes Thema.', 'Dossier', szene_07),
    Szene(8, 'Offen bleibt, wie lang die Wartezeiten für Operationen sind. Dazu gibt es bisher keine aktuellen Zahlen. '
             'Offen ist auch, wann das neue SSRN-Krankenhaus fertig wird und was es kostet.',
          'Dossier', szene_08, pause_nach=1.4),
    Szene(9, 'Alle Zahlen, Quellen und neue Meldungen finden Sie im Dossier auf gazet.morisyen.de.', '', szene_09,
          pause_nach=2.5),
]

UI = {
    'en': {
        'Staatliches Krankenhaus': 'State hospital', 'Grundversorgung': 'Basic care',
        'weitgehend kostenlos': 'largely free', 'Zwei Wege': 'Two options', 'Privatklinik': 'Private clinic',
        'Für Menschen mit eigenem Budget oder Versicherung': 'For people with their own budget or insurance',
        'Staatliche Einrichtung': 'Public facility', 'Für die Grundversorgung der Mehrheit': 'For basic care for most people',
        'Das System ist in Stufen aufgebaut': 'The system is organised in tiers',
        'Gesundheitszentren': 'Health centres', 'Regional- und Bezirkskrankenhäuser': 'Regional and district hospitals',
        'Fachkliniken': 'Specialist clinics', 'Verfügbare Betten': 'Available beds', '176 Stationen': '176 wards', 'Juni 2024': 'June 2024',
        'Juni 2025': 'June 2025', 'Haushalt 2025/26': 'Budget 2025/26', 'Haushalt 2026/27': 'Budget 2026/27',
        'Kostenlose Gesundheitsversorgung': 'Free healthcare', 'Mrd.': 'bn', 'Rupien': 'rupees',
        'Modernisierung': 'Modernisation', 'Ausbau': 'Expansion', 'SSRN-Krankenhaus': 'SSRN Hospital',
        'Was knapp bleibt': 'What remains scarce', 'Betten': 'Beds', 'Personal': 'Staff', 'bleiben knapp': 'remain scarce',
        'Wartezeiten': 'Waiting times', 'Volle Stationen': 'Full wards', 'Offen bleibt': 'Still open',
        'Neues SSRN-Krankenhaus': 'New SSRN Hospital', 'Wann fertig? Was kostet es?': 'Ready when? At what cost?',
        'DOSSIER: GESUNDHEIT · STAND 21.12.2026': 'EXPLAINER: HEALTHCARE · AS OF 21 DEC 2026',
        'Alle Zahlen, Quellen und neue Meldungen': 'All figures, sources and the latest news', 'ZUM DOSSIER': 'TO THE EXPLAINER',
        'Wartezeit für Operationen': 'Surgery waiting times',
        'keine aktuellen Zahlen': 'no current figures', 'Mehr im Dossier': 'More in the dossier',
        'Dossier': 'Dossier', 'Jahresbericht 2024/25': 'Annual report 2024/25', 'UN-Policy-Brief': 'UN policy brief',
        'EY-Synopsis': 'EY synopsis', 'Trade.gov': 'Trade.gov', 'offen': 'open question',
    },
    'fr': {
        'Staatliches Krankenhaus': 'Hôpital public', 'Grundversorgung': 'Soins de base',
        'weitgehend kostenlos': 'en grande partie gratuits', 'Zwei Wege': 'Deux options',
        'Privatklinik': 'Clinique privée',
        'Für Menschen mit eigenem Budget oder Versicherung': 'Pour les personnes disposant d’un budget ou d’une assurance',
        'Staatliche Einrichtung': 'Établissement public', 'Für die Grundversorgung der Mehrheit': 'Pour les soins de base de la majorité',
        'Das System ist in Stufen aufgebaut': 'Le système est organisé à plusieurs niveaux',
        'Gesundheitszentren': 'Centres de santé', 'Regional- und Bezirkskrankenhäuser': 'Hôpitaux régionaux et de district',
        'Fachkliniken': 'Cliniques spécialisées', 'Verfügbare Betten': 'Lits disponibles', '176 Stationen': '176 services', 'Juni 2024': 'juin 2024',
        'Juni 2025': 'juin 2025', 'Haushalt 2025/26': 'Budget 2025/26', 'Haushalt 2026/27': 'Budget 2026/27',
        'Kostenlose Gesundheitsversorgung': 'Soins de santé gratuits', 'Mrd.': 'Md', 'Rupien': 'roupies',
        'Modernisierung': 'Modernisation', 'Ausbau': 'Développement', 'SSRN-Krankenhaus': 'Hôpital SSRN',
        'Was knapp bleibt': 'Ce qui reste insuffisant', 'Betten': 'Lits', 'Personal': 'Personnel', 'bleiben knapp': 'restent insuffisants',
        'Wartezeiten': "Délais d'attente", 'Volle Stationen': 'Services saturés', 'Offen bleibt': 'Ce qui reste ouvert',
        'Neues SSRN-Krankenhaus': 'Nouvel hôpital SSRN', 'Wann fertig? Was kostet es?': 'Quand ? À quel coût ?',
        'DOSSIER: GESUNDHEIT · STAND 21.12.2026': 'DOSSIER : SANTÉ · SITUATION AU 21.12.2026',
        'Alle Zahlen, Quellen und neue Meldungen': 'Tous les chiffres, les sources et les dernières informations', 'ZUM DOSSIER': 'VERS LE DOSSIER',
        'Wartezeit für Operationen': 'Attente pour les opérations',
        'keine aktuellen Zahlen': 'pas de chiffres actuels', 'Mehr im Dossier': 'Plus dans le dossier',
        'Dossier': 'Dossier', 'Jahresbericht 2024/25': 'Rapport annuel 2024/25', 'UN-Policy-Brief': 'Note politique de l’ONU',
        'EY-Synopsis': 'Synthèse EY', 'Trade.gov': 'Trade.gov', 'offen': 'question ouverte',
    },
}

TEXTE: dict[str, dict[int, str]] = {
    'en': {
        1: 'Most people in Mauritius go to a state hospital first. Basic care is largely free for them.',
        2: 'If you can afford a private clinic, you have an alternative. If not, you depend on state facilities. '
           'As of the end of December 2026.',
        3: 'The system is organised in tiers. There are health centres and Area Health Centres. Above them are '
           'regional and district hospitals, as well as specialist clinics.',
        4: 'In June 2024, 3,604 beds were available. In June 2025, there were 3,831, spread across 176 wards.',
        5: 'For free healthcare, the 2026 to 2027 budget provides about 19.8 billion rupees.',
        6: 'About 1.5 billion rupees go into modernisation and expansion. This includes the new SSRN Hospital.',
        7: 'Even so, hospital beds and staff are still in short supply. Waiting times and full wards are a recurring issue in state '
           'hospitals.',
        8: 'What remains open is how long the waiting times for surgery are. There are no current figures yet. '
           'It is also open when the new SSRN Hospital will be finished and what it will cost.',
        9: 'You will find all figures, sources and the latest news in our explainer at gazet.morisyen.de.',
    },
    'fr': {
        1: "La plupart des habitants de Maurice se rendent d'abord à l'hôpital public. Les soins de base y sont en "
           "grande partie gratuits.",
        2: "Si l'on peut payer une clinique privée, on a une alternative. Sinon, on dépend des établissements publics. "
           "État : fin décembre 2026.",
        3: "Le système est organisé à plusieurs niveaux. Il y a des centres de santé et des Area Health Centres. "
           "Au-dessus se trouvent les hôpitaux régionaux et de district, ainsi que les cliniques spécialisées.",
        4: "En juin 2024, il y avait 3 604 lits disponibles. En juin 2025, il y en avait 3 831, répartis dans 176 services.",
        5: "Pour les soins de santé gratuits, le budget 2026-2027 prévoit environ 19,8 milliards de roupies.",
        6: "Environ 1,5 milliard de roupies sont consacrés à la modernisation et au développement. Cela comprend le "
           "nouvel hôpital SSRN.",
        7: "Pourtant, le personnel et les lits restent insuffisants. Les délais d'attente et les services "
           "saturés sont un sujet récurrent dans les hôpitaux publics.",
        8: "Reste ouverte la question de la durée des délais d'attente pour les opérations. Il n'existe pas encore de "
           "chiffres actuels. On ignore aussi quand le nouvel hôpital SSRN sera terminé et ce qu'il coûtera.",
        9: "Vous trouverez tous les chiffres, les sources et les dernières informations dans notre dossier sur "
           "gazet.morisyen.de.",
    },
}
ANKER: dict[int, list[tuple[str, str, str]]] = {}


# ----------------------------------------------------------------- Vorschaubild, Quellen, YouTube

def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Vorschaubild-Grafik: vier Ebenen übereinander und ein Kreuz (Gesundheitssystem in Stufen)."""
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    c.set_source_rgb(*NAVY)
    c.paint()
    x0 = breite - 520
    for i, (farbe, b) in enumerate([(WASSER, 420), (WASSER, 360), (HELL, 300), (HELL, 240)]):
        y = 340 + i * 90
        c.set_source_rgba(*farbe, 0.45 if i < 2 else 0.25)
        runde_box(c, x0 + (420 - b) / 2, y, b, 70, 18)
        c.fill()
    # rotes Kreuz über der untersten Ebene
    c.set_source_rgb(*ROT)
    c.rectangle(x0 + 180, 60, 60, 220)
    c.rectangle(x0 + 100, 120, 220, 60)
    c.fill()
    bild = Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')
    return bild


VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Gesundheits-', 'versorgung', 'auf Mauritius'],
           'zahl': '3.831', 'zahl_text': 'Betten, Juni 2025', 'stand': 'STAND: DEZ. 2026', 'foto': ''},
}
VORSCHAU['en'] = {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Healthcare', 'in Mauritius'],
                  'zahl': '3,831', 'zahl_text': 'beds, June 2025', 'stand': 'AS OF DEC 2026', 'foto': ''}
VORSCHAU['fr'] = {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['Le système', 'de santé à', 'Maurice ?'],
                  'zahl': '3 831', 'zahl_text': 'lits, juin 2025', 'stand': 'SITUATION : DÉC. 2026', 'foto': ''}


QUELLEN = [
    ('Ministry of Health and Wellness – Annual Report 2024–25',
     'https://health.govmu.org/health/wp-content/uploads/2025/10/Final-MOHW-Annual-Report-on-Performance-FY-2024-2025.pdf'),
    ('Ministry of Health – Government Health Services Statistics 2023',
     'https://health.govmu.org/health/wp-content/uploads/2025/04/Government-Health-Services-Statistics-Report-2023.pdf'),
    ('UN Policy Brief – Budget 2026–2027 Mauritius',
     'https://mauritius.un.org/sites/default/files/2026-09/UN%20Policy%20Brief%202026%202027%20Budget%20Mauritius%20Version%20Final_0.pdf'),
    ('EY Mauritius – Budget 2026/27 Synopsis',
     'https://www.ey.com/content/dam/ey-unified-site/ey-com/en-mu/documents/ey-mauritius-budget-2026-27-synopsis.pdf'),
]

YOUTUBE = {
    'de': {
        'datei': 'lernvideo-gesundheit',
        'titel': 'Gesundheitsversorgung auf Mauritius: Wie das System aufgebaut ist (Dez. 2026) | Gazet Morisyen erklärt',
        'text': ('Die meisten Menschen auf Mauritius gehen zuerst ins staatliche Krankenhaus. Wir erklären, wie das '
                 'Gesundheitssystem aufgebaut ist, wie viele Betten zur Verfügung stehen, was der Staat für kostenlose '
                 'Versorgung ausgibt und welche Fragen offen sind, etwa die Wartezeiten für Operationen.\n\n'
                 'Stand: Ende Dezember 2026. Alle Zahlen, Quellen und neue Meldungen im Dossier:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'foto': '',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Gesundheit', 'Krankenhaus', 'Betten', 'Gesundheitssystem', 'Erklärvideo',
                 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': 'lernvideo-gesundheit-en',
        'titel': 'Healthcare in Mauritius: how the system is organised (Dec 2026) | Gazet Morisyen explains',
        'text': ('Most people in Mauritius go to a state hospital first. We explain how the health system is organised, '
                 'how many beds are available, what the state spends on free care, and which questions remain open, '
                 'such as waiting times for surgery.\n\n'
                 'As of: end of December 2026. All figures, sources and new reports are in the dossier:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': ('Note: The narrator voice is synthetic (Piper, voice “Cori”). Graphics and animations: Gazet Morisyen.'),
        'tags': ['Mauritius', 'healthcare', 'hospital', 'beds', 'health system', 'explainer', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': 'lernvideo-gesundheit-fr',
        'titel': 'Santé à Maurice : comment le système est organisé (déc. 2026) | Gazet Morisyen explique',
        'text': ("La plupart des habitants de Maurice se rendent d'abord à l'hôpital public. Nous expliquons comment le "
                 "système de santé est organisé, combien de lits sont disponibles, ce que l'État consacre aux soins "
                 "gratuits et quelles questions restent ouvertes, comme les délais d'attente pour les opérations.\n\n"
                 'Situation au : fin décembre 2026. Tous les chiffres, sources et nouvelles informations sont dans le '
                 f'dossier :\n{DOSSIER_URL}'),
        'quellen': 'Sources',
        'foto': '',
        'ki': ('Remarque : la voix du narrateur est synthétique (Piper, voix « SIWIS »). Graphismes et animations : '
               'Gazet Morisyen.'),
        'tags': ['Maurice', 'santé', 'hôpital', 'lits', 'système de santé', 'explication', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}
