"""
Lernvideo „Wem gehört das Chagos-Archipel?“ (Dossier Chagos): Szenen, Texte je Sprache,
Vorschaubild-Texte und YouTube-Metadaten. Gebaut mit dem Baukasten lernvideo.py.
"""

from __future__ import annotations

import datetime as dt
import math

import cairo
from PIL import Image, ImageDraw

import erzeuge_sendung as es
import lernvideo as lv
from lernvideo import (B, GRAU, H, HELL, L, NAVY, ROT, Szene, WASSER, WEISS, glatt, leinwand, phase, qr_bild,
                       regionalkarte, runde_box, text, ueberschrift, zahl_de, zu_pil)

STAMM = 'lernvideo-chagos'  # Dateinamen: lernvideo-chagos.mp4, lernvideo-chagos-en.mp4, …
STAND_DATUM = dt.date(2026, 11, 28)
DOSSIER_URL = 'https://gazet.morisyen.de/dossier/chagos'

STAND = {'de': 'Stand: 28. November 2026', 'en': 'As of 28 November 2026', 'fr': 'Situation au 28 novembre 2026'}

UI_EN: dict[str, str] = {
    'VERTRAG': 'TREATY', 'Mauritius · Vereinigtes Königreich': 'Mauritius · United Kingdom',
    'Unterzeichnet am 22. Mai 2025': 'Signed on 22 May 2025', 'Mauritius': 'Mauritius',
    'Vereinigtes Königreich': 'United Kingdom', 'NICHT IN KRAFT': 'NOT IN FORCE',
    'Wem gehört das': 'Who owns the', 'Chagos-Archipel?': 'Chagos Archipelago?',
    'Madagaskar': 'Madagascar', 'Malediven': 'Maldives', 'Seychellen': 'Seychelles', 'La Réunion': 'Réunion',
    'Chagos-Archipel': 'Chagos Archipelago', 'Diego Garcia': 'Diego Garcia', 'Rodrigues': 'Rodrigues',
    'ENTFERNUNG': 'DISTANCE', 'Militärbasis': 'Military base', 'Vereinigtes Königreich und USA':
    'United Kingdom and USA',
    'Sept. 1965': 'Sept 1965', 'Nov. 1965': 'Nov 1965', 'Dez. 1965': 'Dec 1965', 'März 1968': 'March 1968',
    'bis 1973': 'by 1973',
    'Lancaster House: Zustimmung zur Abtrennung': 'Lancaster House: separation agreed',
    'Britisches Territorium im Indischen Ozean': 'British Indian Ocean Territory',
    'UN-Resolution 2066': 'UN Resolution 2066', 'Abkommen UK–USA zu Diego Garcia': 'UK–US agreement on Diego Garcia',
    'Unabhängigkeit ohne Chagos': 'Independence without Chagos', 'Vertreibung der Chagossen': 'Chagossians removed',
    'Kolonie Mauritius': 'Colony of Mauritius', 'Britisches Territorium': 'British territory',
    'IGH 2019': 'ICJ 2019', 'Die Vertreter waren nicht befugt': 'The representatives had no authority',
    '+40': '+40',
    '+40 Jahre Verlängerung möglich': '+40-year extension possible',
    '1 dagegen': '1 against',
    '13 dafür': '13 in favour',
    '1966': '1966',
    '22. MAI 2025': '22 MAY 2025',
    '99 Jahre': '99 years',
    '> Rs 25 Mio.?': '> Rs 25m?',
    'APRIL 2026': 'APRIL 2026',
    'Alle Quellen, Hintergründe und neue Meldungen': 'All sources, background and latest news',
    'Analyse eines Londoner Instituts für internationale Politik': 'Analysis by a London international affairs think tank',
    'Angabe der Regierung, April 2026': 'Government figure, April 2026',
    'Anspruch Malediven': 'Maldives claim',
    'Anspruch Mauritius': 'Mauritius claim',
    'BEHAUPTUNG': 'CLAIM',
    'BERATUNG DURCH AUSLÄNDISCHE ANWÄLTE SEIT NOV. 2024': 'ADVICE FROM FOREIGN LAWYERS SINCE NOV 2024',
    'Bei der Umsiedlung zusammenarbeiten, auch von Chagossen': 'Cooperate in resettlement, including of Chagossians',
    'CHAGOSSEN 1965 (SCHÄTZUNG HRW)': 'CHAGOSSIANS IN 1965 (HRW ESTIMATE)',
    'CHATHAM HOUSE · JANUAR 2026': 'CHATHAM HOUSE · JANUARY 2026',
    'Chagossen': 'Chagossians',
    'DEZEMBER 2026': 'DECEMBER 2026',
    'DOSSIER: CHAGOS-ARCHIPEL · STAND 28.11.2026': 'EXPLAINER: CHAGOS ARCHIPELAGO · AS OF 28 NOV 2026',
    'Die Beteiligten': 'The main players',
    'Entkolonialisierung 1968 nicht rechtmäßig abgeschlossen': 'Decolonisation not lawfully completed in 1968',
    'FEBRUAR 2026': 'FEBRUARY 2026',
    'Fahrplan': 'Roadmap',
    'Fahrplan zur Ratifizierung bis Dezember': 'A roadmap to ratification by December',
    'GUTACHTEN 2019': 'ADVISORY OPINION 2019',
    'Ganzes Archipel an Mauritius': 'Entire archipelago to Mauritius',
    'Grenze durch das umstrittene Gebiet gezogen': 'Boundary drawn through the disputed area',
    'Internationaler Gerichtshof': 'International Court of Justice',
    'Kurz gesagt': 'In short',
    'Legt London bis Dezember einen vor?': 'Will London present one by December?',
    'London legt das Ratifizierungsgesetz auf Eis': 'London shelves the ratification bill',
    'Malediven erkennen die Souveränität von Mauritius nicht mehr an': 'Maldives no longer recognise Mauritian sovereignty',
    'Mauritius setzt die diplomatischen Beziehungen aus': 'Mauritius suspends diplomatic relations',
    'Offen bleibt': 'Still open',
    'Opposition (MSM)': 'Opposition (MSM)',
    'Oppositionsführer (MSM)': 'Leader of the Opposition (MSM)',
    'PACHT DIEGO GARCIA': 'DIEGO GARCIA LEASE',
    'Premierminister, 17. November 2026': 'Prime Minister, 17 November 2026',
    'Präsident Trump lehnt den Vertrag laut Berichten ab: Ist die Basis sicher genug?': 'According to reports, President Trump opposes the treaty: is the base secure enough?',
    'Ratifizierung durch London verstößt nicht gegen Völkerrecht': 'British ratification does not breach international law',
    'Rechtliche Schritte': 'Legal action',
    'Regierung Mauritius': 'Government of Mauritius',
    'Rückgabe': 'Return',
    'SEEGERICHTSHOF 2023': 'LAW OF THE SEA TRIBUNAL 2023',
    'SOUVERÄNITÄT': 'SOVEREIGNTY',
    'Schematische Darstellung': 'Schematic illustration',
    'Sonst rechtliche Schritte im neuen Jahr': 'Otherwise legal action in the new year',
    'Streit in Mauritius': 'Dispute in Mauritius',
    'UK · USA': 'UK · USA',
    'UMSETZUNG': 'IMPLEMENTATION',
    'UN-Generalversammlung 2019': 'UN General Assembly 2019',
    'UN: nicht zerstückeln': 'UN: do not dismember',
    'USA': 'USA',
    'Vertrag unterzeichnet': 'Treaty signed',
    'Verwaltung der Inseln abziehen': 'Withdraw administration of the islands',
    'Was Mauritius verlangt': 'What Mauritius wants',
    'Welche Rechte auf Rückkehr?': 'What rights of return?',
    'Welche folgen sonst?': 'What follows otherwise?',
    'Wie geht der Streit weiter?': 'How will the dispute develop?',
    'ZUM DOSSIER': 'TO THE EXPLAINER',
    'andere Angaben: bis zu 2.000': 'other estimates: up to 2,000',
    'erkennen Mauritius nicht mehr an': 'no longer recognise Mauritius',
    'fordert Erklärungen': 'demands explanations',
    'für Sir Geoffrey Cox?': 'for Sir Geoffrey Cox?',
    'gespalten: Unterstützung und Ablehnung': 'divided: support and opposition',
    'hat unterzeichnet, wartet auf die USA': 'has signed, waits for the USA',
    'laut Défi Media, 27.11.2026': 'according to Défi Media, 27 Nov 2026',
    'unabhängig': 'independent',
    'verpachtet': 'leased',
    'will die Ratifizierung': 'wants ratification',
    'zweifeln am Vertrag': 'doubt the treaty',
    'Über die Souveränität entschied das Gericht nicht': 'The court did not rule on sovereignty',
    'Überschneidende Ansprüche': 'Overlapping claims',
    '≈ Rs 25 Mio.': '≈ Rs 25m',
    'Staatsgebiet': 'Territory',
    'Meeresflächen': 'Maritime areas',
    'Rückkehr der Chagossen': 'Return of the Chagossians',
    'Unterschrieben': 'Signed',
    'Nicht in Kraft': 'Not in force',
    'Frist im Dezember': 'Deadline in December',
    'IGH-Gutachten 2019': 'ICJ advisory opinion 2019',
    'IGH, House of Lords': 'ICJ, House of Lords',
    'IGH, Dossier': 'ICJ, explainer',
    'Natural Earth, Dossier': 'Natural Earth, explainer',
    'Dossier': 'Explainer',
    'NICHT BELEGT': 'UNPROVEN',
}
UI_FR: dict[str, str] = {
    'VERTRAG': 'TRAITÉ', 'Mauritius · Vereinigtes Königreich': 'Maurice · Royaume-Uni',
    'Unterzeichnet am 22. Mai 2025': 'Signé le 22 mai 2025', 'Mauritius': 'Maurice',
    'Vereinigtes Königreich': 'Royaume-Uni', 'NICHT IN KRAFT': 'PAS EN VIGUEUR',
    'Wem gehört das': 'À qui appartient', 'Chagos-Archipel?': "l'archipel des Chagos ?",
    'Madagaskar': 'Madagascar', 'Malediven': 'Maldives', 'Seychellen': 'Seychelles', 'La Réunion': 'La Réunion',
    'Chagos-Archipel': 'Archipel des Chagos', 'Diego Garcia': 'Diego Garcia', 'Rodrigues': 'Rodrigues',
    'ENTFERNUNG': 'DISTANCE', 'Militärbasis': 'Base militaire', 'Vereinigtes Königreich und USA':
    'Royaume-Uni et États-Unis',
    'Sept. 1965': 'Sept. 1965', 'Nov. 1965': 'Nov. 1965', 'Dez. 1965': 'Déc. 1965', 'März 1968': 'Mars 1968',
    'bis 1973': "jusqu'en 1973",
    'Lancaster House: Zustimmung zur Abtrennung': 'Lancaster House : séparation acceptée',
    'Britisches Territorium im Indischen Ozean': "Territoire britannique de l'océan Indien",
    'UN-Resolution 2066': 'Résolution 2066 de l’ONU', 'Abkommen UK–USA zu Diego Garcia':
    'Accord Royaume-Uni–États-Unis sur Diego Garcia',
    'Unabhängigkeit ohne Chagos': 'Indépendance sans les Chagos', 'Vertreibung der Chagossen':
    'Expulsion des Chagossiens',
    'Kolonie Mauritius': 'Colonie de Maurice', 'Britisches Territorium': 'Territoire britannique',
    'IGH 2019': 'CIJ 2019', 'Die Vertreter waren nicht befugt': "Les représentants n'étaient pas habilités",
    '+40': '+40',
    '+40 Jahre Verlängerung möglich': 'Prolongation de 40 ans possible',
    '1 dagegen': '1 contre',
    '13 dafür': '13 pour',
    '1966': '1966',
    '22. MAI 2025': '22 MAI 2025',
    '99 Jahre': '99 ans',
    '> Rs 25 Mio.?': '> Rs 25 M ?',
    'APRIL 2026': 'AVRIL 2026',
    'Alle Quellen, Hintergründe und neue Meldungen': 'Sources, contexte et dernières informations',
    'Analyse eines Londoner Instituts für internationale Politik': "Analyse d'un institut londonien de politique internationale",
    'Angabe der Regierung, April 2026': 'Chiffre du gouvernement, avril 2026',
    'Anspruch Malediven': 'Revendication des Maldives',
    'Anspruch Mauritius': 'Revendication de Maurice',
    'BEHAUPTUNG': 'AFFIRMATION',
    'BERATUNG DURCH AUSLÄNDISCHE ANWÄLTE SEIT NOV. 2024': 'CONSEILS D’AVOCATS ÉTRANGERS DEPUIS NOV. 2024',
    'Bei der Umsiedlung zusammenarbeiten, auch von Chagossen': 'Coopérer à la réinstallation, y compris des Chagossiens',
    'CHAGOSSEN 1965 (SCHÄTZUNG HRW)': 'CHAGOSSIENS EN 1965 (ESTIMATION HRW)',
    'CHATHAM HOUSE · JANUAR 2026': 'CHATHAM HOUSE · JANVIER 2026',
    'Chagossen': 'Chagossiens',
    'DEZEMBER 2026': 'DÉCEMBRE 2026',
    'DOSSIER: CHAGOS-ARCHIPEL · STAND 28.11.2026': 'DOSSIER : ARCHIPEL DES CHAGOS · AU 28/11/2026',
    'Die Beteiligten': 'Les acteurs',
    'Entkolonialisierung 1968 nicht rechtmäßig abgeschlossen': 'Décolonisation non menée à bien de manière licite en 1968',
    'FEBRUAR 2026': 'FÉVRIER 2026',
    'Fahrplan': 'Feuille de route',
    'Fahrplan zur Ratifizierung bis Dezember': "Une feuille de route pour la ratification d'ici décembre",
    'GUTACHTEN 2019': 'AVIS CONSULTATIF 2019',
    'Ganzes Archipel an Mauritius': "Tout l'archipel à Maurice",
    'Grenze durch das umstrittene Gebiet gezogen': 'Frontière tracée dans la zone disputée',
    'Internationaler Gerichtshof': 'Cour internationale de justice',
    'Kurz gesagt': 'En bref',
    'Legt London bis Dezember einen vor?': "Londres en présentera-t-il une d'ici décembre ?",
    'London legt das Ratifizierungsgesetz auf Eis': 'Londres gèle la loi de ratification',
    'Malediven erkennen die Souveränität von Mauritius nicht mehr an': 'Les Maldives ne reconnaissent plus la souveraineté de Maurice',
    'Mauritius setzt die diplomatischen Beziehungen aus': 'Maurice suspend ses relations diplomatiques',
    'NICHT BELEGT': 'NON ÉTAYÉ',
    'Offen bleibt': 'Reste à savoir',
    'Opposition (MSM)': 'Opposition (MSM)',
    'Oppositionsführer (MSM)': "Leader de l'opposition (MSM)",
    'PACHT DIEGO GARCIA': 'BAIL DE DIEGO GARCIA',
    'Premierminister, 17. November 2026': 'Premier ministre, 17 novembre 2026',
    'Präsident Trump lehnt den Vertrag laut Berichten ab: Ist die Basis sicher genug?': 'Selon des médias, le président Trump rejette le traité : la base est-elle assez protégée ?',
    'Ratifizierung durch London verstößt nicht gegen Völkerrecht': 'Une ratification britannique ne viole pas le droit international',
    'Rechtliche Schritte': 'Démarches juridiques',
    'Regierung Mauritius': 'Gouvernement mauricien',
    'Rückgabe': 'Restitution',
    'SEEGERICHTSHOF 2023': 'TRIBUNAL DU DROIT DE LA MER 2023',
    'SOUVERÄNITÄT': 'SOUVERAINETÉ',
    'Schematische Darstellung': 'Représentation schématique',
    'Sonst rechtliche Schritte im neuen Jahr': "Sinon, démarches juridiques l'an prochain",
    'Streit in Mauritius': 'Débat à Maurice',
    'UK · USA': 'R.-U. · É.-U.',
    'UMSETZUNG': 'MISE EN ŒUVRE',
    'UN-Generalversammlung 2019': "Assemblée générale de l'ONU 2019",
    'UN: nicht zerstückeln': 'ONU : ne pas démembrer',
    'USA': 'États-Unis',
    'Vertrag unterzeichnet': 'Traité signé',
    'Verwaltung der Inseln abziehen': "Retirer l'administration des îles",
    'Was Mauritius verlangt': 'Ce que Maurice réclame',
    'Welche Rechte auf Rückkehr?': 'Quels droits au retour ?',
    'Welche folgen sonst?': 'Lesquelles, sinon ?',
    'Wie geht der Streit weiter?': 'Quelle suite au différend ?',
    'ZUM DOSSIER': 'VERS LE DOSSIER',
    'andere Angaben: bis zu 2.000': "d'autres estimations : jusqu'à 2 000",
    'erkennen Mauritius nicht mehr an': 'ne reconnaissent plus Maurice',
    'fordert Erklärungen': 'demande des explications',
    'für Sir Geoffrey Cox?': 'pour Sir Geoffrey Cox ?',
    'gespalten: Unterstützung und Ablehnung': 'divisés : soutien et rejet',
    'hat unterzeichnet, wartet auf die USA': 'a signé, attend les États-Unis',
    'laut Défi Media, 27.11.2026': 'selon Défi Media, 27/11/2026',
    'unabhängig': 'indépendante',
    'verpachtet': 'louée',
    'will die Ratifizierung': 'veut la ratification',
    'zweifeln am Vertrag': 'doutent du traité',
    'Über die Souveränität entschied das Gericht nicht': "La Cour ne s'est pas prononcée sur la souveraineté",
    'Überschneidende Ansprüche': 'Revendications qui se chevauchent',
    '≈ Rs 25 Mio.': '≈ Rs 25 M',
    'Staatsgebiet': 'Territoire',
    'Meeresflächen': 'Espaces maritimes',
    'Rückkehr der Chagossen': 'Retour des Chagossiens',
    'Unterschrieben': 'Signé',
    'Nicht in Kraft': 'Pas en vigueur',
    'Frist im Dezember': 'Délai en décembre',
    'IGH-Gutachten 2019': 'Avis de la CIJ 2019',
    'IGH, House of Lords': 'CIJ, House of Lords',
    'IGH, Dossier': 'CIJ, dossier',
    'Natural Earth, Dossier': 'Natural Earth, dossier',
    'Dossier': 'Dossier',
}
UI = {'en': UI_EN, 'fr': UI_FR}

PAPIER = (232 / 255, 238 / 255, 246 / 255)
TINTE = (13, 32, 62)
ROT_HELL = (255, 120, 128)


# ----------------------------------------------------------------- Szene 1: der Vertrag

def unterschrift(c: cairo.Context, x: float, y: float, breite: float, p: float) -> None:
    """Handschriftlicher Schwung, der sich mit p (0–1) von links nach rechts zeichnet."""
    if p <= 0:
        return
    n = 80
    c.set_source_rgb(*NAVY)
    c.set_line_width(4)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(int(n * p) + 1):
        u = i / n
        px = x + breite * u
        py = y - 22 * math.sin(u * 9.5) * (1 - 0.6 * u) - 10 * math.sin(u * 23)
        (c.move_to if i == 0 else c.line_to)(px, py)
    c.stroke()


def stempel(bild: Image.Image, mitte: tuple[float, float], inhalt: str, p: float) -> None:
    if p <= 0:
        return
    f = es.titel_schrift(78)
    z = ImageDraw.Draw(bild)
    b = int(z.textlength(inhalt, font=f)) + 90
    ebene = Image.new('RGBA', (b, 170), (0, 0, 0, 0))
    ze = ImageDraw.Draw(ebene)
    farbe = (210, 46, 58, round(235 * min(1.0, p * 1.5)))
    ze.rounded_rectangle([6, 6, b - 6, 164], radius=18, outline=farbe, width=9)
    ze.text((b / 2, 88), inhalt, font=f, fill=farbe, anchor='mm')
    groesse = 1.5 - 0.5 * glatt(p)
    ebene = ebene.resize((round(b * groesse), round(170 * groesse)))
    ebene = ebene.rotate(11, expand=True, resample=Image.BICUBIC)
    bild.paste(ebene, (round(mitte[0] - ebene.width / 2), round(mitte[1] - ebene.height / 2)), ebene)


def szene_vertrag(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, 0, 0.6)
    x0, y0, b, h = 560, 170 + 30 * (1 - a), 800, 760
    c.set_source_rgba(0, 0, 0, 0.25 * a)
    runde_box(c, x0 + 14, y0 + 18, b, h, 18)
    c.fill()
    c.set_source_rgba(*PAPIER, a)
    runde_box(c, x0, y0, b, h, 18)
    c.fill()
    for i in range(7):  # Textzeilen des Vertrags
        lang = b - 160 - (90 if i % 3 == 2 else 0)
        c.set_source_rgba(*GRAU, 0.45 * a)
        runde_box(c, x0 + 80, y0 + 250 + i * 40, lang, 12, 6)
        c.fill()
    bis = s.satz_start(1) - 0.3
    unterschrift(c, x0 + 80, y0 + 610, 260, phase(t, 0.8, min(1.2, (bis - 0.8) / 2)))
    unterschrift(c, x0 + 460, y0 + 610, 260, phase(t, 0.8 + min(1.2, (bis - 0.8) / 2), min(1.2, (bis - 0.8) / 2)))
    c.set_source_rgba(*NAVY, 0.7 * a)
    c.set_line_width(2)
    for x in (x0 + 80, x0 + 460):
        c.move_to(x, y0 + 640)
        c.line_to(x + 260, y0 + 640)
    c.stroke()
    bild = zu_pil(fl)
    text(bild, (x0 + b / 2, y0 + 70), L('VERTRAG'), es.titel_schrift(64), TINTE, 'ma', a)
    text(bild, (x0 + b / 2, y0 + 155), L('Mauritius · Vereinigtes Königreich'), es.text_schrift(36), TINTE, 'ma', a)
    text(bild, (x0 + 80, y0 + 660), L('Mauritius'), es.mono(24, True), TINTE, 'la', a)
    text(bild, (x0 + 460, y0 + 660), L('Vereinigtes Königreich'), es.mono(24, True), TINTE, 'la', a)
    text(bild, (x0 + b / 2, y0 + h + 40), L('Unterzeichnet am 22. Mai 2025'), es.mono(28, True), es.HELLBLAU, 'ma',
         phase(t, 1.0, 0.5))
    stempel(bild, (x0 + b / 2 + 40, y0 + 330), L('NICHT IN KRAFT'), phase(t, s.satz_start(1) + 0.2, 0.45))
    return bild


# ----------------------------------------------------------------- Szene 2: Titel

def atoll(c: cairo.Context, x: float, y: float, r: float, a: float) -> None:
    """Stilisiertes Atoll wie Diego Garcia: Ring aus Land, im Norden offen, Lagune innen."""
    c.set_source_rgba(*WASSER, 0.28 * a)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(*HELL, a)
    c.set_line_width(r * 0.24)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(x, y, r, -math.pi / 2 + 0.55, 3 * math.pi / 2 - 0.25)
    c.stroke()


def wellen(c: cairo.Context, t: float, y: float, a: float) -> None:
    c.set_line_width(3)
    for k in range(3):
        c.set_source_rgba(*WASSER, (0.5 - k * 0.13) * a)
        for i in range(0, B + 20, 20):
            yy = y + k * 34 + 9 * math.sin(i / 70 + t * 1.6 + k)
            (c.move_to if i == 0 else c.line_to)(i, yy)
        c.stroke()


def szene_titel(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    auf = phase(t, 0.1, 1.0)
    atoll(c, B / 2, 300 + 50 * (1 - auf), 105, auf)
    wellen(c, t, 395, phase(t, 0, 0.6))
    bild = zu_pil(fl)
    a = phase(t, 0.7, 0.7)
    text(bild, (B / 2, 500), L('Wem gehört das'), es.titel_schrift(104), anker='ma', deckkraft=a)
    text(bild, (B / 2, 620), L('Chagos-Archipel?'), es.titel_schrift(104), anker='ma', deckkraft=a)
    text(bild, (B / 2, 790), STAND[lv.SPRACHE].upper(), es.mono(30, True), es.HELLBLAU, 'ma',
         phase(t, s.satz_start(1) if len(s.saetze) > 1 else 1.6, 0.6))
    return bild


# ----------------------------------------------------------------- Karte (Szenen 3 ff.)

AUSSCHNITT = (42, -25, 80, 7)  # wie die Dossier-Karte
KARTE_X, KARTE_Y, KARTE_H = 80, 150, 860
# Name, lat, lon, Versatz der Beschriftung (dx, dy), Anker
ORTE = {
    'Mauritius': (-20.2, 57.55, (6, 22), 'la'),
    'Diego Garcia': (-7.31, 72.41, (24, 14), 'lm'),
    'Chagos-Archipel': (-5.6, 72.0, (0, -30), 'md'),
    'Malediven': (4.18, 73.51, (-22, 0), 'rm'),
    'Seychellen': (-4.68, 55.48, (22, 0), 'lm'),
    'Rodrigues': (-19.72, 63.42, (22, 0), 'lm'),
    'La Réunion': (-21.11, 55.53, (-18, 26), 'rm'),
    'Madagaskar': (-18.9, 47.5, (0, -12), 'md'),
}
CHAGOS_RAHMEN = (70.2, -8.4, 73.6, -4.4)  # W, S, O, N um die Atolle


def karte_grund(c: cairo.Context, a: float = 1.0):
    return regionalkarte(c, AUSSCHNITT, KARTE_X, KARTE_Y, KARTE_H, a)


def ort_punkt(c: cairo.Context, punkt, name: str, a: float, farbe=WEISS, puls_t: float | None = None) -> None:
    if a <= 0:
        return
    lat, lon, _, _ = ORTE[name]
    x, y = punkt(lon, lat)
    if puls_t is not None:
        w = (puls_t % 1.6) / 1.6
        c.set_source_rgba(*farbe, 0.4 * (1 - w) * a)
        c.arc(x, y, 12 + 30 * w, 0, 2 * math.pi)
        c.fill()
    c.set_source_rgba(*farbe, a)
    c.arc(x, y, 8, 0, 2 * math.pi)
    c.fill()


def ort_name(bild: Image.Image, punkt, name: str, a: float, farbe=es.WEISS, groesse: int = 32) -> None:
    lat, lon, (dx, dy), anker = ORTE[name]
    x, y = punkt(lon, lat)
    text(bild, (x + dx, y + dy), L(name), es.titel_schrift(groesse), farbe, anker, a)


def gestrichelt(c: cairo.Context, p0, p1, p: float, farbe, a: float, breite: float = 4) -> None:
    if p <= 0:
        return
    c.set_source_rgba(*farbe, a)
    c.set_line_width(breite)
    c.set_dash([14, 10])
    c.move_to(*p0)
    c.line_to(p0[0] + (p1[0] - p0[0]) * p, p0[1] + (p1[1] - p0[1]) * p)
    c.stroke()
    c.set_dash([])


def chagos_rahmen(c: cairo.Context, punkt, p: float, farbe=WEISS) -> tuple[float, float, float, float]:
    w, s, o, n = CHAGOS_RAHMEN
    x0, y0 = punkt(w, n)
    x1, y1 = punkt(o, s)
    if p > 0:
        c.set_source_rgba(*farbe, 0.08 * p)
        runde_box(c, x0, y0, x1 - x0, y1 - y0, 16)
        c.fill()
        c.set_source_rgba(*farbe, 0.9 * p)
        c.set_line_width(3)
        c.set_dash([12, 9], 0)
        runde_box(c, x0, y0, x1 - x0, y1 - y0, 16)
        c.stroke()
        c.set_dash([])
    return x0, y0, x1, y1


def pista(c: cairo.Context, x: float, y: float, a: float) -> None:
    """Start- und Landebahn als Zeichen für die Militärbasis."""
    c.set_source_rgba(*HELL, 0.9 * a)
    runde_box(c, x, y, 360, 54, 8)
    c.fill()
    c.set_source_rgba(*NAVY, a)
    for i in range(7):
        c.rectangle(x + 24 + i * 48, y + 23, 26, 8)
    c.fill()


RECHTS = 1180  # linker Rand der Textspalte neben der Karte


def szene_karte(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, 0, 0.6)
    punkt = karte_grund(c, a)
    namen = ['Madagaskar', 'La Réunion', 'Mauritius', 'Rodrigues', 'Seychellen', 'Malediven', 'Chagos-Archipel']
    for i, name in enumerate(namen):
        ort_punkt(c, punkt, name, phase(t, 0.4 + i * 0.25, 0.3), WASSER if name == 'Mauritius' else WEISS)
    t2 = s.satz_start(1)
    linie = phase(t, 2.3, 1.2)
    mx, my = punkt(57.55, -20.2)
    dx, dy = punkt(72.41, -7.31)
    gestrichelt(c, (mx, my), (dx, dy), linie, HELL, 0.9)
    hervor = phase(t, t2, 0.5)
    ort_punkt(c, punkt, 'Diego Garcia', max(linie if linie >= 1 else 0, hervor), ROT if hervor > 0 else WEISS,
              t - t2 if hervor > 0 else None)
    pista(c, RECHTS, 650, phase(t, t2 + 0.5, 0.5))
    bild = zu_pil(fl)
    for i, name in enumerate(namen):
        ort_name(bild, punkt, name, phase(t, 0.5 + i * 0.25, 0.3), groesse=30)
    ort_name(bild, punkt, 'Diego Garcia', max(phase(t, 3.3, 0.4), hervor), ROT_HELL if hervor > 0 else es.WEISS, 30)
    km = phase(t, 2.6, 0.8)
    text(bild, (RECHTS, 260), L('ENTFERNUNG'), es.mono(28, True), es.HELLBLAU, 'la', km)
    text(bild, (RECHTS, 300), f'≈ {zahl_de(2150 * glatt(km), 0)} km', es.titel_schrift(110), anker='la',
         deckkraft=km)
    text(bild, (RECHTS, 440), 'Mauritius → Diego Garcia' if lv.SPRACHE != 'fr' else 'Maurice → Diego Garcia',
         es.text_schrift(36), es.HELLBLAU, 'la', km)
    text(bild, (RECHTS, 560), L('Militärbasis'), es.titel_schrift(56), ROT_HELL, 'la', phase(t, t2 + 0.3, 0.5))
    text(bild, (RECHTS, 740), L('Vereinigtes Königreich und USA'), es.text_schrift(38), es.WEISS, 'la',
         phase(t, t2 + 0.8, 0.5))
    return bild


# ----------------------------------------------------------------- Zeitstrahl 1965–1973 (Szenen 4–8)

ZEITSTRAHL = [
    ('Sept. 1965', 'Lancaster House: Zustimmung zur Abtrennung'),
    ('Nov. 1965', 'Britisches Territorium im Indischen Ozean'),
    ('Dez. 1965', 'UN-Resolution 2066'),
    ('1966', 'Abkommen UK–USA zu Diego Garcia'),
    ('März 1968', 'Unabhängigkeit ohne Chagos'),
    ('bis 1973', 'Vertreibung der Chagossen'),
]
ZS_Y0, ZS_ABSTAND = 190, 134


def zeitstrahl(c: cairo.Context | None, bild: Image.Image | None, t: float, starts: dict[int, float]) -> None:
    """Rechte Spalte: senkrechter Zeitstrahl. starts: Eintrag → Zeitpunkt, ab dem er erscheint (frühere stehen)."""
    letzter = max(starts)
    for i in range(letzter + 1):
        p = phase(t, starts.get(i, -1), 0.5)
        if p <= 0:
            continue
        neu = i in starts and starts[i] >= 0
        y = ZS_Y0 + i * ZS_ABSTAND
        if c is not None:
            c.set_source_rgba(*HELL, 0.35 * p)
            c.set_line_width(3)
            if i < letzter:
                c.move_to(RECHTS + 12, y + 14)
                c.line_to(RECHTS + 12, y + ZS_ABSTAND + 14)
                c.stroke()
            c.set_source_rgba(*(WASSER if neu else HELL), p)
            c.arc(RECHTS + 12, y + 14, 11 if neu else 8, 0, 2 * math.pi)
            c.fill()
        if bild is not None:
            datum, inhalt = ZEITSTRAHL[i]
            text(bild, (RECHTS + 44, y), L(datum).upper(), es.mono(26, True), es.HELLBLAU, 'la', p)
            z = ImageDraw.Draw(bild)
            for k, zl in enumerate(es.umbrechen(z, L(inhalt), es.text_schrift(34), 640)[:2]):
                text(bild, (RECHTS + 44, y + 36 + k * 42), zl, es.text_schrift(34),
                     es.WEISS if neu else (170, 186, 210), 'la', p)


def karte_kolonie(c: cairo.Context, bild_namen: list, punkt, t: float, trennung: float, territorium: float) -> None:
    """Mauritius und Chagos als eine Kolonie (Linie), die bei der Trennung reißt; danach Rahmen um Chagos."""
    mx, my = punkt(57.55, -20.2)
    cx, cy = punkt(72.0, -6.3)
    if trennung < 1:
        gestrichelt(c, (mx, my), (cx, cy), 1, WASSER, 0.85 * (1 - trennung))
    else:
        pass
    if trennung > 0:  # Lücke in der Mitte, rote Markierung
        qx, qy = (mx + cx) / 2, (my + cy) / 2
        c.set_source_rgba(*ROT, trennung)
        c.set_line_width(6)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for sx in (-1, 1):
            c.move_to(qx - 22, qy - 22 * sx)
            c.line_to(qx + 22, qy + 22 * sx)
        c.stroke()
    for name in ('Madagaskar', 'Seychellen', 'Malediven'):
        ort_punkt(c, punkt, name, 1)
    ort_punkt(c, punkt, 'Mauritius', 1, WASSER)
    ort_punkt(c, punkt, 'Chagos-Archipel', 1, WASSER if trennung < 0.5 else HELL)
    ort_punkt(c, punkt, 'Diego Garcia', 1, WASSER if trennung < 0.5 else HELL)
    chagos_rahmen(c, punkt, territorium)


def szene_1965(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    punkt = karte_grund(c, 1)
    t2 = s.satz_start(1)
    trennung = phase(t, t2 - 1.3, 0.8)  # am Ende des ersten Satzes („abzutrennen“)
    territorium = phase(t, t2 + 0.3, 0.7)
    karte_kolonie(c, [], punkt, t, trennung, territorium)
    starts = {0: 0.3, 1: t2}
    zeitstrahl(c, None, t, starts)
    bild = zu_pil(fl)
    for name in ('Mauritius', 'Chagos-Archipel', 'Madagaskar', 'Seychellen', 'Malediven'):
        ort_name(bild, punkt, name, 1, groesse=30)
    mx, my = punkt(57.55, -20.2)
    cx, cy = punkt(72.0, -6.3)
    text(bild, ((mx + cx) / 2 - 30, (my + cy) / 2 + 20), L('Kolonie Mauritius'), es.mono(24, True), (150, 230, 205),
         'ra', phase(t, 0.4, 0.5) * (1 - trennung))
    x0, y0, x1, y1 = chagos_rahmen(c, punkt, 0)
    text(bild, ((x0 + x1) / 2, y1 + 16), L('Britisches Territorium'), es.mono(24, True), es.WEISS, 'ma', territorium)
    zeitstrahl(None, bild, t, starts)
    return bild


def waage(c: cairo.Context, x: float, y: float, a: float, neigung: float = 0.0) -> None:
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(5)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y - 50)
    c.line_to(x, y + 40)
    c.move_to(x - 30, y + 40)
    c.line_to(x + 30, y + 40)
    dy = 14 * neigung
    c.move_to(x - 55, y - 40 + dy)
    c.line_to(x + 55, y - 40 - dy)
    c.stroke()
    for sx, d in ((-55, dy), (55, -dy)):
        c.move_to(x + sx - 20, y - 40 + d + 30)
        c.line_to(x + sx, y - 40 + d)
        c.line_to(x + sx + 20, y - 40 + d + 30)
        c.stroke()
        c.arc(x + sx, y - 40 + d + 30, 20, 0, math.pi)
        c.stroke()


def szene_befugnis(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    punkt = karte_grund(c, 1)
    karte_kolonie(c, [], punkt, t, 1, 1)
    starts = {0: -1, 1: -1}
    zeitstrahl(c, None, t, starts)
    # Vermerk zum ersten Eintrag: Kasten mit Waage, Verbindung zum Punkt „Sept. 1965“
    p = phase(t, 0.4, 0.6)
    bx, by = RECHTS, 520
    if p > 0:
        c.set_source_rgba(*ROT, 0.8 * p)
        c.set_line_width(3)
        c.move_to(RECHTS + 12, ZS_Y0 + 14)
        c.curve_to(RECHTS - 40, ZS_Y0 + 120, RECHTS - 40, by + 40, bx, by + 60)
        c.stroke()
        c.set_source_rgba(*ROT, 0.16 * p)
        runde_box(c, bx, by, 660, 230, 18)
        c.fill()
        c.set_source_rgba(*ROT, p)
        runde_box(c, bx, by, 660, 230, 18)
        c.stroke()
        waage(c, bx + 100, by + 125, p, 0.6 * glatt(phase(t, 1.0, 0.8)))
    bild = zu_pil(fl)
    for name in ('Mauritius', 'Chagos-Archipel', 'Madagaskar', 'Seychellen', 'Malediven'):
        ort_name(bild, punkt, name, 1, groesse=30)
    x0, y0, x1, y1 = chagos_rahmen(c, punkt, 0)
    text(bild, ((x0 + x1) / 2, y1 + 16), L('Britisches Territorium'), es.mono(24, True), es.WEISS, 'ma', 1)
    zeitstrahl(None, bild, t, starts)
    text(bild, (bx + 200, by + 50), L('IGH 2019'), es.mono(28, True), ROT_HELL, 'la', p)
    z = ImageDraw.Draw(bild)
    g = 44  # höchstens zwei Zeilen im Kasten
    while g > 30 and len(es.umbrechen(z, L('Die Vertreter waren nicht befugt'), es.titel_schrift(g), 430)) > 2:
        g -= 2
    for k, zl in enumerate(es.umbrechen(z, L('Die Vertreter waren nicht befugt'), es.titel_schrift(g), 430)):
        text(bild, (bx + 200, by + 95 + k * round(g * 1.23)), zl, es.titel_schrift(g), es.WEISS, 'la', phase(t, 0.7, 0.5))
    return bild


# ----------------------------------------------------------------- Hilfen für die Textspalte

def spalte(bild: Image.Image, x: float, y: float, inhalt: str, f, farbe, a: float, breite: int = 660,
           zeile: int | None = None) -> float:
    """Umbrochener Text, gibt die y-Position unter dem Absatz zurück."""
    z = ImageDraw.Draw(bild)
    hoehe = zeile or round(f.size * 1.25)
    zeilen = es.umbrechen(z, inhalt, f, breite)
    for k, zl in enumerate(zeilen):
        text(bild, (x, y + k * hoehe), zl, f, farbe, 'la', a)
    return y + len(zeilen) * hoehe


def haken(c: cairo.Context, x: float, y: float, r: float, p: float, farbe=WASSER) -> None:
    if p <= 0:
        return
    c.set_source_rgba(*farbe, 0.18 * p)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(*farbe, p)
    c.set_line_width(r * 0.14)
    c.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * min(1.0, p * 1.4))
    c.stroke()
    q = phase(p, 0.5, 0.5)
    if q > 0:
        pts = [(x - r * 0.45, y + r * 0.02), (x - r * 0.12, y + r * 0.35), (x + r * 0.5, y - r * 0.35)]
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(*pts[0])
        if q < 0.4:
            k = q / 0.4
            c.line_to(pts[0][0] + (pts[1][0] - pts[0][0]) * k, pts[0][1] + (pts[1][1] - pts[0][1]) * k)
        else:
            k = (q - 0.4) / 0.6
            c.line_to(*pts[1])
            c.line_to(pts[1][0] + (pts[2][0] - pts[1][0]) * k, pts[1][1] + (pts[2][1] - pts[1][1]) * k)
        c.stroke()


def kreuz(c: cairo.Context, x: float, y: float, r: float, a: float) -> None:
    if a <= 0:
        return
    c.set_source_rgba(*ROT, a)
    c.set_line_width(r * 0.28)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):
        c.move_to(x - r, y - r * sx)
        c.line_to(x + r, y + r * sx)
    c.stroke()


def pause_zeichen(c: cairo.Context, x: float, y: float, r: float, a: float) -> None:
    if a <= 0:
        return
    c.set_source_rgba(1, 0.78, 0.25, 0.2 * a)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(1, 0.78, 0.25, a)
    c.set_line_width(r * 0.1)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.stroke()
    for dx in (-0.28, 0.12):
        runde_box(c, x + dx * r, y - r * 0.42, r * 0.17, r * 0.84, r * 0.05)
        c.fill()


def dokument(c: cairo.Context, x: float, y: float, b: float, h: float, a: float) -> None:
    c.set_source_rgba(*PAPIER, a)
    runde_box(c, x, y, b, h, 14)
    c.fill()
    for i in range(int((h - 120) / 34)):
        c.set_source_rgba(*GRAU, 0.45 * a)
        runde_box(c, x + b * 0.12, y + 70 + i * 34, b * (0.76 if i % 3 != 2 else 0.55), 10, 5)
        c.fill()
    unterschrift(c, x + b * 0.12, y + h - 50, b * 0.32, a)
    unterschrift(c, x + b * 0.56, y + h - 50, b * 0.32, a)


def kalender(c: cairo.Context, x: float, y: float, b: float, a: float, rot_tag: int | None = None,
             ring: float = 0.0) -> list[tuple[float, float]]:
    """Kalenderblatt (5 Wochen × 7 Tage), gibt die Mittelpunkte der Tage zurück."""
    h = b * 0.95
    c.set_source_rgba(*PAPIER, a)
    runde_box(c, x, y, b, h, 16)
    c.fill()
    c.set_source_rgba(*ROT, a)
    runde_box(c, x, y, b, b * 0.2, 16)
    c.fill()
    c.rectangle(x, y + b * 0.1, b, b * 0.1)
    c.fill()
    zelle = b / 7
    tage = []
    for i in range(31):
        sp, ze = (i + 1) % 7, (i + 1) // 7  # Dezember 2026 beginnt an einem Dienstag
        cx, cy = x + zelle * (sp + 0.5), y + b * 0.28 + zelle * 0.7 * (ze + 0.5) * 1.05
        tage.append((cx, cy))
        c.set_source_rgba(*GRAU, 0.6 * a)
        c.arc(cx, cy, zelle * 0.16, 0, 2 * math.pi)
        c.fill()
    if rot_tag is not None and ring > 0:
        cx, cy = tage[rot_tag - 1]
        c.set_source_rgba(*ROT, ring)
        c.set_line_width(5)
        c.arc(cx, cy, zelle * 0.42, -math.pi / 2, -math.pi / 2 + 2 * math.pi * ring)
        c.stroke()
    return tage


# ----------------------------------------------------------------- Szenen 6–8: weiter im Zeitstrahl

def karte_1965(c: cairo.Context, t: float, starts: dict[int, float]):
    punkt = karte_grund(c, 1)
    karte_kolonie(c, [], punkt, t, 1, 1)
    zeitstrahl(c, None, t, starts)
    return punkt


def karte_1965_texte(bild: Image.Image, punkt, t: float, starts: dict[int, float]) -> None:
    for name in ('Mauritius', 'Chagos-Archipel', 'Madagaskar', 'Seychellen', 'Malediven'):
        ort_name(bild, punkt, name, 1, groesse=30)
    w, s_, o, n = CHAGOS_RAHMEN
    x0, _ = punkt(w, s_)
    x1, y1 = punkt(o, s_)
    text(bild, ((x0 + x1) / 2, y1 + 16), L('Britisches Territorium'), es.mono(24, True), es.WEISS, 'ma', 1)
    zeitstrahl(None, bild, t, starts)


def szene_un1965(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    starts = {0: -1, 1: -1, 2: 0.3}
    punkt = karte_1965(c, t, starts)
    # „Nicht zerstückeln“: Klammer um Mauritius und Chagos
    p = phase(t, 1.2, 0.8)
    mx, my = punkt(57.55, -20.2)
    cx, cy = punkt(72.0, -6.3)
    gestrichelt(c, (mx, my), (cx, cy), p, WASSER, 0.7)
    bild = zu_pil(fl)
    karte_1965_texte(bild, punkt, t, starts)
    text(bild, ((mx + cx) / 2 + 30, (my + cy) / 2 + 10), L('UN: nicht zerstückeln'), es.mono(24, True),
         (150, 230, 205), 'la', p)
    return bild


def szene_1966(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    t2 = s.satz_start(1)
    starts = {0: -1, 1: -1, 2: -1, 3: 0.3, 4: t2}
    punkt = karte_1965(c, t, starts)
    dx, dy = punkt(72.41, -7.31)
    a = phase(t, 0.8, 0.5)
    if a > 0:
        c.save()
        c.translate(dx + 46, dy - 26)
        c.scale(0.5, 0.5)
        pista(c, 0, 0, a)
        c.restore()
    u = phase(t, t2 + 0.3, 0.6)
    ort_punkt(c, punkt, 'Mauritius', u, WASSER, (t - t2) if u > 0 else None)
    bild = zu_pil(fl)
    karte_1965_texte(bild, punkt, t, starts)
    text(bild, (dx + 46, dy + 8), L('UK · USA'), es.mono(24, True), ROT_HELL, 'la', a)
    mx, my = punkt(57.55, -20.2)
    text(bild, (mx + 6, my + 62), L('unabhängig'), es.mono(24, True), (150, 230, 205), 'la', u)
    return bild


def szene_vertreibung(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    t1, t2 = s.satz_start(1), s.satz_start(2)
    starts = {0: -1, 1: -1, 2: -1, 3: -1, 4: -1, 5: 0.3}
    punkt = karte_1965(c, t, starts)
    cx, cy = punkt(72.0, -6.3)
    ziele = [punkt(57.55, -20.2), punkt(55.48, -4.68)]
    for i in range(24):
        w = i * 2.399
        sx, sy = cx + 34 * math.cos(w) * (0.4 + (i % 3) * 0.3), cy + 50 * math.sin(w) * (0.4 + (i % 3) * 0.3)
        zx, zy = ziele[0 if i % 3 else 1]
        zx += 18 * math.cos(w * 3)
        zy += 14 * math.sin(w * 3)
        f = phase(t, t2 + (i % 8) * 0.12, 1.6)
        bx = sx + (zx - sx) * f
        by = sy + (zy - sy) * f - math.sin(f * math.pi) * 60
        farbe = ROT if phase(t, 0.8, 0.5) > 0 else WEISS
        c.set_source_rgba(*farbe, 0.9 * phase(t, 0.2, 0.5))
        c.arc(bx, by, 6, 0, 2 * math.pi)
        c.fill()
    # Rückweg gesperrt
    r = phase(t, t2 + 2.2, 0.8)
    mx, my = ziele[0]
    gestrichelt(c, (mx + 30, my - 30), (cx - 30, cy + 60), r, HELL, 0.8)
    kreuz(c, (mx + cx) / 2 + 15, (my + cy) / 2 + 15, 22, phase(t, t2 + 3.0, 0.3))
    # Zahlenkasten
    z = phase(t, t1, 0.6)
    if z > 0:
        c.set_source_rgba(1, 1, 1, 0.08 * z)
        runde_box(c, 620, 770, 540, 230, 18)
        c.fill()
    bild = zu_pil(fl)
    karte_1965_texte(bild, punkt, t, starts)
    text(bild, (650, 792), L('CHAGOSSEN 1965 (SCHÄTZUNG HRW)'), es.mono(22, True), es.HELLBLAU, 'la', z)
    text(bild, (650, 832), f'{zahl_de(1500, 0)}–{zahl_de(1750, 0)}', es.titel_schrift(76), anker='la', deckkraft=z)
    text(bild, (650, 940), L('andere Angaben: bis zu 2.000'), es.text_schrift(32), es.HELLBLAU, 'la',
         phase(t, t1 + 1.5, 0.5))
    return bild


# ----------------------------------------------------------------- Szene 9: Anspruch von Mauritius

def mini_symbol(c: cairo.Context, art: str, x: float, y: float, a: float) -> None:
    c.set_source_rgba(*WEISS, a)
    c.set_line_width(5)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if art == 'insel':
        c.move_to(x - 45, y + 20)
        c.curve_to(x - 25, y - 30, x + 25, y - 30, x + 45, y + 20)
        c.close_path()
        c.set_source_rgba(*HELL, 0.4 * a)
        c.fill_preserve()
        c.set_source_rgba(*WEISS, a)
        c.stroke()
    elif art == 'wellen':
        for k in range(3):
            for i in range(0, 91, 5):
                yy = y - 20 + k * 20 + 6 * math.sin(i / 9)
                (c.move_to if i == 0 else c.line_to)(x - 45 + i, yy)
            c.stroke()
    elif art == 'heim':
        c.move_to(x - 10, y - 5)
        c.line_to(x + 22, y - 35)
        c.line_to(x + 54, y - 5)
        c.rectangle(x - 2, y - 8, 48, 38)
        c.stroke()
        c.move_to(x - 55, y + 10)
        c.line_to(x - 20, y + 10)
        c.move_to(x - 32, y)
        c.line_to(x - 20, y + 10)
        c.line_to(x - 32, y + 20)
        c.stroke()


def szene_anspruch(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    punkt = karte_grund(c, 1)
    for name in ('Madagaskar', 'Seychellen', 'Malediven'):
        ort_punkt(c, punkt, name, 1)
    ort_punkt(c, punkt, 'Mauritius', 1, WASSER)
    ort_punkt(c, punkt, 'Chagos-Archipel', 1, HELL)
    ort_punkt(c, punkt, 'Diego Garcia', 1, HELL)
    chagos_rahmen(c, punkt, 1)
    # Pfeil Chagos → Mauritius
    p = phase(t, 0.8, 1.2)
    cx, cy = punkt(71.5, -7.5)
    mx, my = punkt(58.2, -19.4)
    if p > 0:
        c.set_source_rgba(*WASSER, 0.95)
        c.set_line_width(6)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        n = 40
        pts = []
        for i in range(int(n * p) + 1):
            u = i / n
            pts.append((cx + (mx - cx) * u + math.sin(u * math.pi) * 90, cy + (my - cy) * u + math.sin(u * math.pi) * 40))
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.stroke()
        if p >= 1:
            ex, ey = pts[-1]
            w = math.atan2(ey - pts[-3][1], ex - pts[-3][0])
            c.move_to(ex, ey)
            c.line_to(ex - 26 * math.cos(w - 0.45), ey - 26 * math.sin(w - 0.45))
            c.move_to(ex, ey)
            c.line_to(ex - 26 * math.cos(w + 0.45), ey - 26 * math.sin(w + 0.45))
            c.stroke()
    t2 = s.satz_start(1)
    zeilen = [('insel', 'Staatsgebiet'), ('wellen', 'Meeresflächen'), ('heim', 'Rückkehr der Chagossen')]
    ps = [phase(t, t2 + 0.6 + i * 1.3, 0.5) for i in range(3)]
    for i, (art, _) in enumerate(zeilen):
        if ps[i] > 0:
            c.set_source_rgba(1, 1, 1, 0.08 * ps[i])
            runde_box(c, RECHTS, 380 + i * 170, 660, 140, 18)
            c.fill()
            mini_symbol(c, art, RECHTS + 90, 450 + i * 170, ps[i])
    bild = zu_pil(fl)
    for name in ('Mauritius', 'Chagos-Archipel', 'Madagaskar', 'Seychellen', 'Malediven'):
        ort_name(bild, punkt, name, 1, groesse=30)
    text(bild, ((cx + mx) / 2 + 150, (cy + my) / 2 + 10), L('Rückgabe'), es.titel_schrift(40), (150, 230, 205), 'la',
         phase(t, 1.6, 0.5))
    spalte(bild, RECHTS, 200, L('Was Mauritius verlangt'), es.titel_schrift(52), es.WEISS, phase(t, 0.3, 0.5))
    for i, (_, name) in enumerate(zeilen):
        g = 38
        while g > 28 and ImageDraw.Draw(bild).textlength(L(name), font=es.titel_schrift(g)) > 460:
            g -= 2
        text(bild, (RECHTS + 170, 450 + i * 170), L(name), es.titel_schrift(g), es.WEISS, 'lm', ps[i])
    return bild


# ----------------------------------------------------------------- Szenen 10–12: Gerichtshof und UN

def saeulen(c: cairo.Context, x: float, y: float, a: float) -> None:
    """Gerichtsgebäude: Giebel, vier Säulen, Sockel."""
    c.set_source_rgba(*HELL, a)
    c.move_to(x - 150, y - 110)
    c.line_to(x, y - 190)
    c.line_to(x + 150, y - 110)
    c.close_path()
    c.fill()
    for i in range(4):
        c.rectangle(x - 120 + i * 72, y - 95, 28, 170)
    c.fill()
    c.rectangle(x - 160, y + 85, 320, 26)
    c.fill()


def figur(c: cairo.Context, x: float, y: float, farbe, a: float) -> None:
    c.set_source_rgba(*farbe, a)
    c.arc(x, y - 34, 18, 0, 2 * math.pi)
    c.fill()
    c.move_to(x - 28, y + 30)
    c.curve_to(x - 28, y - 14, x + 28, y - 14, x + 28, y + 30)
    c.close_path()
    c.fill()


def szene_igh(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    saeulen(c, 420, 520, phase(t, 0.2, 0.6))
    t2 = s.satz_start(1)
    for i in range(14):
        p = phase(t, t2 - 0.1 + i * 0.05, 0.3)
        x = 820 + (i % 7) * 140
        y = 430 + (i // 7) * 190
        figur(c, x, y, WASSER if i < 13 else ROT, p)
    bild = zu_pil(fl)
    text(bild, (420, 680), L('Internationaler Gerichtshof'), es.titel_schrift(40), anker='ma',
         deckkraft=phase(t, 0.4, 0.5))
    text(bild, (420, 735), L('GUTACHTEN 2019'), es.mono(28, True), es.HELLBLAU, 'ma', phase(t, 0.6, 0.5))
    spalte(bild, 760, 190, L('Entkolonialisierung 1968 nicht rechtmäßig abgeschlossen'), es.titel_schrift(48),
           es.WEISS, phase(t, 1.2, 0.6), breite=1050)
    v = phase(t, t2 + 1.0, 0.5)
    text(bild, (820 - 28, 740), L('13 dafür'), es.titel_schrift(56), (150, 230, 205), 'la', v)
    text(bild, (1660 + 28, 740), L('1 dagegen'), es.titel_schrift(56), ROT_HELL, 'ra', v)
    return bild


def szene_souveraenitaet(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    a = phase(t, 0.2, 0.6)
    c.save()
    c.translate(B / 2, 560)
    c.scale(2.6, 2.6)
    waage(c, 0, 0, a, 0.25 * math.sin(t * 2.2) * (1 - phase(t, 2.5, 1.0)))
    c.restore()
    bild = zu_pil(fl)
    text(bild, (B / 2, 210), '?', es.titel_schrift(150), ROT_HELL, 'ma', phase(t, 0.6, 0.5))
    text(bild, (B / 2 - 200, 760), L('Mauritius'), es.titel_schrift(48), anker='ra', deckkraft=a)
    text(bild, (B / 2 + 200, 760), L('Vereinigtes Königreich'), es.titel_schrift(48), anker='la', deckkraft=a)
    text(bild, (B / 2, 880), L('Über die Souveränität entschied das Gericht nicht'), es.text_schrift(42),
         es.HELLBLAU, 'ma', phase(t, 1.0, 0.6))
    return bild


def szene_un2019(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    ps = [phase(t, s.satz_start(i) + 0.3, 0.5) for i in range(2)]
    for i, p in enumerate(ps):
        if p > 0:
            c.set_source_rgba(1, 1, 1, 0.08 * p)
            runde_box(c, 360, 330 + i * 250 + 30 * (1 - p), 1200, 200, 20)
            c.fill()
            c.set_source_rgba(*WASSER, p)
            runde_box(c, 360, 330 + i * 250 + 30 * (1 - p), 14, 200, 7)
            c.fill()
    mini_symbol(c, 'heim', 500, 680, ps[1])
    if ps[0] > 0:  # Pfeil weg von den Inseln
        c.set_source_rgba(*WEISS, ps[0])
        c.set_line_width(6)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(450, 430)
        c.line_to(550, 430)
        c.move_to(525, 405)
        c.line_to(550, 430)
        c.line_to(525, 455)
        c.stroke()
    bild = zu_pil(fl)
    ueberschrift(bild, L('UN-Generalversammlung 2019'), t, 170)
    spalte(bild, 640, 395, L('Verwaltung der Inseln abziehen'), es.titel_schrift(52), es.WEISS, ps[0], 880)
    spalte(bild, 640, 615, L('Bei der Umsiedlung zusammenarbeiten, auch von Chagossen'), es.titel_schrift(46),
           es.WEISS, ps[1], 880, 58)
    return bild


# ----------------------------------------------------------------- Szenen 13 und 17: Malediven

AUSSCHNITT_NORD = (64, -11, 82, 8)


def zone(c: cairo.Context, x: float, y: float, r: float, farbe, a: float) -> None:
    c.set_source_rgba(*farbe, 0.22 * a)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()
    c.set_source_rgba(*farbe, 0.8 * a)
    c.set_line_width(3)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.stroke()


def szene_seegericht(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    punkt = regionalkarte(c, AUSSCHNITT_NORD, 120, 150, 860)
    m = 860 / 19  # Pixel je Breitengrad
    r = 3.33 * m  # 200 Seemeilen
    mal = punkt(73.2, -0.6)
    cha = punkt(72.0, -6.0)
    zone(c, *mal, r, HELL, phase(t, 0.4, 0.6))
    zone(c, *cha, r, WASSER, phase(t, 0.9, 0.6))
    # Schnittpunkte der beiden Kreise → Grenzlinie
    dx, dy = cha[0] - mal[0], cha[1] - mal[1]
    d = math.hypot(dx, dy)
    mx, my = (mal[0] + cha[0]) / 2, (mal[1] + cha[1]) / 2
    hh = math.sqrt(max(0.0, r * r - (d / 2) ** 2))
    p1 = (mx - dy / d * hh, my + dx / d * hh)
    p2 = (mx + dy / d * hh, my - dx / d * hh)
    ueber = phase(t, 1.6, 0.6) * (1 - phase(t, s.dauer * 0.55, 0.5))
    if ueber > 0:  # Überschneidung rot schraffiert
        c.save()
        c.arc(*mal, r, 0, 2 * math.pi)
        c.clip()
        c.arc(*cha, r, 0, 2 * math.pi)
        c.set_source_rgba(*ROT, 0.35 * ueber)
        c.fill()
        c.restore()
    g = phase(t, s.dauer * 0.5, 1.0)
    if g > 0:
        c.set_source_rgba(1, 0.78, 0.25, 1)
        c.set_line_width(6)
        c.move_to(*p1)
        c.line_to(p1[0] + (p2[0] - p1[0]) * g, p1[1] + (p2[1] - p1[1]) * g)
        c.stroke()
    for lon, lat in ((73.5, 4.18), (72.41, -7.31), (72.0, -5.6)):
        x, y = punkt(lon, lat)
        c.set_source_rgba(*WEISS, 1)
        c.arc(x, y, 7, 0, 2 * math.pi)
        c.fill()
    bild = zu_pil(fl)
    text(bild, (mal[0] + r + 16, mal[1]), L('Anspruch Malediven'), es.mono(24, True), es.WEISS, 'lm',
         phase(t, 0.6, 0.5))
    text(bild, (cha[0], cha[1] + r + 18), L('Anspruch Mauritius'), es.mono(24, True), (150, 230, 205), 'ma',
         phase(t, 1.1, 0.5))
    x, y = punkt(73.5, 4.18)
    text(bild, (x + 18, y), L('Malediven'), es.titel_schrift(30), es.WEISS, 'lm', 1)
    x, y = punkt(72.41, -7.31)
    text(bild, (x - 18, y + 6), L('Chagos-Archipel'), es.titel_schrift(30), es.WEISS, 'rm', 1)
    text(bild, (RECHTS, 240), L('SEEGERICHTSHOF 2023'), es.mono(28, True), es.HELLBLAU, 'la', phase(t, 0.3, 0.5))
    spalte(bild, RECHTS, 290, L('Überschneidende Ansprüche'), es.titel_schrift(52), ROT_HELL, ueber + g * 0)
    spalte(bild, RECHTS, 430, L('Grenze durch das umstrittene Gebiet gezogen'), es.titel_schrift(52),
           (255, 210, 110), g)
    text(bild, (RECHTS, 940), L('Schematische Darstellung'), es.mono(22, True), es.HELLBLAU, 'la', 0.8)
    return bild


def szene_malediven(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    punkt = karte_grund(c, 1)
    for name in ('Madagaskar', 'Seychellen', 'Malediven'):
        ort_punkt(c, punkt, name, 1)
    ort_punkt(c, punkt, 'Mauritius', 1, WASSER)
    chagos_rahmen(c, punkt, 1, WASSER)
    ort_punkt(c, punkt, 'Chagos-Archipel', 1, WASSER)
    ort_punkt(c, punkt, 'Diego Garcia', 1, WASSER)
    malx, maly = punkt(73.51, 4.18)
    t2 = s.satz_start(1)
    # Beziehung Malediven – Mauritius, reißt beim zweiten Satz
    mx, my = punkt(57.55, -20.2)
    bruch = phase(t, t2 + 0.3, 0.6)
    gestrichelt(c, (malx - 10, maly + 10), (mx + 10, my - 10), phase(t, 0.2, 0.8), HELL, 0.6 * (1 - bruch))
    kreuz(c, (malx + mx) / 2, (maly + my) / 2, 24, bruch)
    # Pfeil Malediven → Chagos
    p = phase(t, 0.8, 0.8)
    cx, cy = punkt(72.2, -4.4)
    if p > 0:
        c.set_source_rgba(*ROT, 1)
        c.set_line_width(6)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        ex, ey = malx + (cx - malx) * p, maly + 12 + (cy - maly - 12) * p
        c.move_to(malx, maly + 12)
        c.line_to(ex, ey)
        c.stroke()
    bild = zu_pil(fl)
    for name in ('Mauritius', 'Chagos-Archipel', 'Madagaskar', 'Seychellen', 'Malediven'):
        ort_name(bild, punkt, name, 1, groesse=30)
    text(bild, (cx + 60, (maly + cy) / 2), '?', es.titel_schrift(80), ROT_HELL, 'lm', phase(t, 1.5, 0.4))
    text(bild, (RECHTS, 220), L('FEBRUAR 2026'), es.mono(28, True), es.HELLBLAU, 'la', phase(t, 0.2, 0.5))
    y = spalte(bild, RECHTS, 270, L('Malediven erkennen die Souveränität von Mauritius nicht mehr an'),
               es.titel_schrift(48), es.WEISS, phase(t, 0.9, 0.5))
    spalte(bild, RECHTS, y + 60, L('Mauritius setzt die diplomatischen Beziehungen aus'), es.titel_schrift(48),
           ROT_HELL, phase(t, t2 + 0.4, 0.5))
    return bild


# ----------------------------------------------------------------- Szenen 14–16: der Vertrag von 2025

def szene_vertrag2025(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    punkt = karte_grund(c, 1)
    t1, t2 = s.satz_start(1), s.satz_start(2)
    for name in ('Madagaskar', 'Seychellen', 'Malediven'):
        ort_punkt(c, punkt, name, 1)
    ort_punkt(c, punkt, 'Mauritius', 1, WASSER)
    gruen = phase(t, t1 + 0.3, 0.8)
    farbe = tuple(HELL[k] + (WASSER[k] - HELL[k]) * gruen for k in range(3))
    chagos_rahmen(c, punkt, 1, farbe)
    ort_punkt(c, punkt, 'Chagos-Archipel', 1, farbe)
    dx, dy = punkt(72.41, -7.31)
    v = phase(t, t2 + 0.2, 0.6)
    if v > 0:  # Diego Garcia schraffiert: verpachtet
        c.save()
        c.arc(dx, dy, 26, 0, 2 * math.pi)
        c.clip()
        c.set_source_rgba(1, 0.78, 0.25, v)
        c.set_line_width(4)
        for k in range(-30, 31, 10):
            c.move_to(dx + k - 30, dy + 30)
            c.line_to(dx + k + 30, dy - 30)
        c.stroke()
        c.restore()
    ort_punkt(c, punkt, 'Diego Garcia', 1, farbe)
    # Pachtbalken
    b99 = phase(t, t2 + 0.8, 1.2)
    if b99 > 0:
        c.set_source_rgba(1, 0.78, 0.25, 0.9)
        runde_box(c, RECHTS, 680, 470 * b99, 56, 10)
        c.fill()
    b40 = phase(t, t2 + 2.4, 0.8)
    if b40 > 0:
        c.set_source_rgba(1, 0.78, 0.25, 0.9 * b40)
        c.set_line_width(3)
        c.set_dash([10, 7])
        runde_box(c, RECHTS + 480, 680, 190 * b40, 56, 10)
        c.stroke()
        c.set_dash([])
    bild = zu_pil(fl)
    for name in ('Mauritius', 'Chagos-Archipel', 'Madagaskar', 'Seychellen', 'Malediven'):
        ort_name(bild, punkt, name, 1, groesse=30)
    text(bild, (dx + 34, dy + 8), L('verpachtet'), es.mono(24, True), (255, 210, 110), 'lm', v)
    text(bild, (RECHTS, 200), L('22. MAI 2025'), es.mono(28, True), es.HELLBLAU, 'la', phase(t, 0.2, 0.5))
    spalte(bild, RECHTS, 245, L('Vertrag unterzeichnet'), es.titel_schrift(56), es.WEISS, phase(t, 0.4, 0.5))
    text(bild, (RECHTS, 380), L('SOUVERÄNITÄT'), es.mono(28, True), es.HELLBLAU, 'la', gruen)
    spalte(bild, RECHTS, 425, L('Ganzes Archipel an Mauritius'), es.titel_schrift(48), (150, 230, 205), gruen)
    text(bild, (RECHTS, 600), L('PACHT DIEGO GARCIA'), es.mono(28, True), es.HELLBLAU, 'la', phase(t, t2 + 0.4, 0.5))
    text(bild, (RECHTS + 20, 708), L('99 Jahre'), es.titel_schrift(40), es.NAVY, 'lm', phase(t, t2 + 1.6, 0.4))
    text(bild, (RECHTS + 575, 708), L('+40'), es.titel_schrift(36), (255, 210, 110), 'mm', b40)
    text(bild, (RECHTS, 760), L('+40 Jahre Verlängerung möglich'), es.text_schrift(32), es.HELLBLAU, 'la', b40)
    return bild


def szene_chatham(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    haken(c, 520, 520, 170, phase(t, 0.6, 1.4))
    bild = zu_pil(fl)
    text(bild, (820, 330), L('CHATHAM HOUSE · JANUAR 2026'), es.mono(30, True), es.HELLBLAU, 'la', phase(t, 0.3, 0.5))
    spalte(bild, 820, 390, L('Ratifizierung durch London verstößt nicht gegen Völkerrecht'), es.titel_schrift(64),
           es.WEISS, phase(t, 0.9, 0.6), 900, 80)
    text(bild, (820, 700), L('Analyse eines Londoner Instituts für internationale Politik'), es.text_schrift(34),
         es.HELLBLAU, 'la', phase(t, 1.4, 0.6))
    return bild


def szene_stockt(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    t1, t2 = s.satz_start(1), s.satz_start(2)
    dokument(c, 220, 230, 460, 560, phase(t, 0, 0.5))
    # Fortschrittsbalken, der stehen bleibt
    c.set_source_rgba(1, 1, 1, 0.12)
    runde_box(c, 220, 850, 460, 26, 13)
    c.fill()
    c.set_source_rgba(1, 0.78, 0.25, 0.9)
    runde_box(c, 220, 850, 460 * 0.6 * phase(t, 0.2, 1.2), 26, 13)
    c.fill()
    pause_zeichen(c, 450, 500, 120, phase(t, t2 + 0.3, 0.5))
    pista(c, RECHTS, 330, phase(t, t1 + 0.2, 0.5))
    bild = zu_pil(fl)
    text(bild, (220, 900), L('UMSETZUNG'), es.mono(24, True), es.HELLBLAU, 'la', phase(t, 0.3, 0.5))
    text(bild, (RECHTS, 220), L('USA'), es.titel_schrift(72), anker='la', deckkraft=phase(t, t1, 0.5))
    text(bild, (RECHTS + 400, 355), '?', es.titel_schrift(96), ROT_HELL, 'lm', phase(t, t1 + 0.6, 0.4))
    spalte(bild, RECHTS, 430, L('Präsident Trump lehnt den Vertrag laut Berichten ab: Ist die Basis sicher genug?'),
           es.text_schrift(38), es.WEISS, phase(t, t1 + 0.4, 0.5), 640)
    text(bild, (RECHTS, 680), L('APRIL 2026'), es.mono(28, True), es.HELLBLAU, 'la', phase(t, t2, 0.5))
    spalte(bild, RECHTS, 725, L('London legt das Ratifizierungsgesetz auf Eis'), es.titel_schrift(48),
           (255, 210, 110), phase(t, t2 + 0.3, 0.5), 660)
    return bild


# ----------------------------------------------------------------- Szenen 18–20: Streit in Mauritius

def szene_kosten(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    t1 = s.satz_start(1)
    bild = zu_pil(fl)
    ueberschrift(bild, L('Streit in Mauritius'), t, 170)
    z = phase(t, t1 + 0.3, 1.8)
    text(bild, (B / 2, 300), L('BERATUNG DURCH AUSLÄNDISCHE ANWÄLTE SEIT NOV. 2024'), es.mono(28, True), es.HELLBLAU,
         'ma', phase(t, t1, 0.5))
    betrag = zahl_de(408028 * glatt(z), 0)
    text(bild, (B / 2, 380), f'£{betrag}' if lv.SPRACHE == 'en' else f'{betrag} £', es.titel_schrift(150),
         anker='ma', deckkraft=phase(t, t1, 0.4))
    text(bild, (B / 2, 590), L('≈ Rs 25 Mio.'), es.titel_schrift(80), (150, 230, 205), 'ma', phase(t, t1 + 2.0, 0.5))
    text(bild, (B / 2, 740), L('Angabe der Regierung, April 2026'), es.text_schrift(38), es.HELLBLAU, 'ma',
         phase(t, t1 + 2.4, 0.5))
    return bild


def szene_behauptung(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    t1 = s.satz_start(1)
    a = phase(t, 0.3, 0.6)
    if a > 0:  # Sprechblase
        c.set_source_rgba(1, 1, 1, 0.1 * a)
        runde_box(c, 260, 260, 860, 420, 40)
        c.fill()
        c.set_source_rgba(*HELL, 0.9 * a)
        c.set_line_width(4)
        runde_box(c, 260, 260, 860, 420, 40)
        c.stroke()
        c.move_to(400, 680)
        c.line_to(360, 790)
        c.line_to(500, 680)
        c.close_path()
        c.set_source_rgba(1, 1, 1, 0.1 * a)
        c.fill_preserve()
        c.set_source_rgba(*HELL, 0.9 * a)
        c.stroke()
    bild = zu_pil(fl)
    text(bild, (300, 290), L('BEHAUPTUNG'), es.mono(28, True), (255, 210, 110), 'la', a)
    text(bild, (690, 400), L('> Rs 25 Mio.?'), es.titel_schrift(110), anker='ma', deckkraft=phase(t, 0.8, 0.5))
    text(bild, (690, 560), L('für Sir Geoffrey Cox?'), es.text_schrift(42), es.HELLBLAU, 'ma', phase(t, 1.2, 0.5))
    text(bild, (560, 800), 'Pravind Jugnauth', es.titel_schrift(44), anker='la', deckkraft=phase(t, 0.5, 0.5))
    text(bild, (560, 860), L('Oppositionsführer (MSM)'), es.text_schrift(36), es.HELLBLAU, 'la', phase(t, 0.7, 0.5))
    stempel(bild, (1460, 470), L('NICHT BELEGT'), phase(t, t1 + 0.4, 0.45))
    text(bild, (1460, 700), L('laut Défi Media, 27.11.2026'), es.text_schrift(32), es.HELLBLAU, 'ma',
         phase(t, t1 + 0.9, 0.5))
    return bild


def szene_frist(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    t1 = s.satz_start(1)
    a = phase(t, 0.2, 0.6)
    kalender(c, 260, 260, 560, a, 31, phase(t, 1.2, 1.0))
    p = phase(t, t1 + 0.3, 0.6)
    bild = zu_pil(fl)
    text(bild, (540, 285), L('DEZEMBER 2026'), es.mono(34, True), es.WEISS, 'ma', a)
    text(bild, (960, 230), 'Navin Ramgoolam', es.titel_schrift(48), anker='la', deckkraft=phase(t, 0.4, 0.5))
    text(bild, (960, 295), L('Premierminister, 17. November 2026'), es.text_schrift(34), es.HELLBLAU, 'la',
         phase(t, 0.6, 0.5))
    spalte(bild, 960, 390, L('Fahrplan zur Ratifizierung bis Dezember'), es.titel_schrift(56), es.WEISS,
           phase(t, 1.0, 0.5), 820, 70)
    text(bild, (960, 640), '§', es.titel_schrift(110), ROT_HELL, 'la', p)
    spalte(bild, 1060, 650, L('Sonst rechtliche Schritte im neuen Jahr'), es.titel_schrift(48), ROT_HELL, p, 720, 60)
    return bild


# ----------------------------------------------------------------- Szenen 21–24

AKTEURE = [  # (Titel, Zeile, Satz, in dem die Karte erscheint)
    ('Regierung Mauritius', 'will die Ratifizierung', 1),
    ('Opposition (MSM)', 'fordert Erklärungen', 1),
    ('Vereinigtes Königreich', 'hat unterzeichnet, wartet auf die USA', 2),
    ('USA', 'zweifeln am Vertrag', 3),
    ('Malediven', 'erkennen Mauritius nicht mehr an', 3),
    ('Chagossen', 'gespalten: Unterstützung und Ablehnung', 4),
]


def szene_akteure(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    b, h, ab = 520, 300, 40
    x0 = (B - 3 * b - 2 * ab) / 2
    ps = []
    for i, (_, _, satz) in enumerate(AKTEURE):
        p = phase(t, s.satz_start(satz) + (0.5 if i in (1, 4) else 0) - 0.1, 0.5)
        ps.append(p)
        if p <= 0:
            continue
        x, y = x0 + (i % 3) * (b + ab), 280 + (i // 3) * (h + ab) + 30 * (1 - p)
        c.set_source_rgba(1, 1, 1, 0.1 * p)
        runde_box(c, x, y, b, h, 20)
        c.fill()
        c.set_source_rgba(*WASSER, p)
        runde_box(c, x, y, b, 12, 6)
        c.fill()
    bild = zu_pil(fl)
    ueberschrift(bild, L('Die Beteiligten'), t, 160)
    for i, (kopf, zeile, _) in enumerate(AKTEURE):
        x, y = x0 + (i % 3) * (b + ab) + b / 2, 280 + (i // 3) * (h + ab) + 30 * (1 - ps[i])
        text(bild, (x, y + 70), L(kopf), es.titel_schrift(42), anker='ma', deckkraft=ps[i])
        z = ImageDraw.Draw(bild)
        for k, zl in enumerate(es.umbrechen(z, L(zeile), es.text_schrift(34), b - 60)):
            text(bild, (x, y + 150 + k * 46), zl, es.text_schrift(34), es.HELLBLAU, 'ma', ps[i])
    return bild


FRAGEN = [('Fahrplan', 'Legt London bis Dezember einen vor?'), ('Rechtliche Schritte', 'Welche folgen sonst?'),
          ('Malediven', 'Wie geht der Streit weiter?'), ('Chagossen', 'Welche Rechte auf Rückkehr?')]


def szene_offen(t: float, s: Szene) -> Image.Image:
    return lv.karten(t, s, FRAGEN, L('Offen bleibt'), fragen=True)


def szene_fazit(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    xs = [480, B / 2, 1440]
    a = [phase(t, 0.3 + i * 0.7, 0.5) for i in range(3)]
    if a[0] > 0:
        dokument(c, xs[0] - 110, 300, 220, 300, a[0])
    pause_zeichen(c, xs[1], 450, 120, a[1])
    if a[2] > 0:
        kalender(c, xs[2] - 140, 320, 280, a[2], 31, 1)
    bild = zu_pil(fl)
    ueberschrift(bild, L('Kurz gesagt'), t)
    for x, name, p in zip(xs, ('Unterschrieben', 'Nicht in Kraft', 'Frist im Dezember'), a):
        text(bild, (x, 720), L(name), es.titel_schrift(46), anker='ma', deckkraft=p)
    return bild


def szene_ende(t: float, s: Szene) -> Image.Image:
    fl, c = leinwand()
    bild = zu_pil(fl)
    logo = es.logo_weiss(150)
    a = phase(t, 0, 0.6)
    if a > 0:
        bild.paste(logo, (260, 300), logo)
    text(bild, (440, 330), 'gazet.morisyen.de', es.titel_schrift(96), deckkraft=a)
    text(bild, (444, 460), L('DOSSIER: CHAGOS-ARCHIPEL · STAND 28.11.2026'), es.mono(30, True), es.HELLBLAU, 'la',
         phase(t, 0.5, 0.5))
    text(bild, (444, 520), L('Alle Quellen, Hintergründe und neue Meldungen'), es.text_schrift(38), es.WEISS, 'la',
         phase(t, 0.8, 0.5))
    q = phase(t, 1.0, 0.5)
    if q > 0:
        qr = qr_bild(300, DOSSIER_URL)
        bild.paste(Image.blend(Image.new('RGB', qr.size, es.NAVY), qr, q), (1380, 280))
        text(bild, (1530, 600), L('ZUM DOSSIER'), es.mono(26, True), es.HELLBLAU, 'ma', q)
    return bild


# ----------------------------------------------------------------- Szenen und Texte

SZENEN = [
    Szene(1, 'Im Mai 2025 unterzeichneten Mauritius und Großbritannien einen Vertrag: Das Chagos-Archipel soll an '
             'Mauritius gehen. Doch bis heute ist dieser Vertrag nicht in Kraft.', 'House of Lords Library',
          szene_vertrag),
    Szene(2, 'Wem gehört das Chagos-Archipel, und warum ist das so umstritten? Stand: Ende November 2026.', '',
          szene_titel),
    Szene(3, 'Das Archipel liegt mitten im Indischen Ozean, rund 2.150 Kilometer nordöstlich von Mauritius. Seine '
             'bekannteste Insel ist Diego Garcia: Dort steht eine Militärbasis, die Großbritannien und die USA '
             'gemeinsam nutzen.', 'Natural Earth, Dossier', szene_karte),
    Szene(4, 'Im September 1965, noch vor der Unabhängigkeit, stimmten Vertreter der Kolonie Mauritius in London zu, '
             'das Archipel abzutrennen. Im November gründete Großbritannien daraus das Britische Territorium im '
             'Indischen Ozean.', 'IGH, House of Lords', szene_1965),
    Szene(5, 'Der Internationale Gerichtshof stellte 2019 fest: Die Vertreter waren dazu nach der damaligen '
             'Verfassung nicht befugt.', 'IGH-Gutachten 2019', szene_befugnis),
    Szene(6, 'Schon im Dezember 1965 forderte die UN-Generalversammlung London auf, das Gebiet von Mauritius nicht '
             'zu zerstückeln.', 'House of Lords', szene_un1965),
    Szene(7, '1966 vereinbarten Großbritannien und die USA die Nutzung von Diego Garcia. Im März 1968 wurde '
             'Mauritius unabhängig, aber ohne das Chagos-Archipel.', 'ASIL, House of Lords', szene_1966),
    Szene(8, 'Für den Stützpunkt wurde bis 1973 die gesamte Bevölkerung des Archipels vertrieben. Nach Schätzung '
             'von Human Rights Watch lebten 1965 zwischen 1.500 und 1.750 Chagossen, andere Angaben nennen bis zu '
             '2.000. Die meisten kamen nach Mauritius und auf die Seychellen, eine Rückkehr wurde ihnen verwehrt.',
          'ASIL, Human Rights Watch', szene_vertreibung),
    Szene(9, 'Mauritius sieht in der Abtrennung einen Verstoß gegen das Recht auf Entkolonialisierung und verlangt '
             'seit Jahrzehnten die Rückgabe. Es geht um Staatsgebiet, um Meeresflächen und für die vertriebenen '
             'Chagossen um die Rückkehr.', 'Dossier', szene_anspruch),
    Szene(10, '2019 stellte der Internationale Gerichtshof in einem Gutachten fest: Die Entkolonialisierung von '
              'Mauritius war 1968 nicht rechtmäßig abgeschlossen. Die Richter stimmten mit 13 zu 1.',
          'IGH-Gutachten 2019', szene_igh),
    Szene(11, 'Über die Souveränität selbst entschied das Gericht nach Darstellung von Fachleuten aber nicht.',
          'IGH, Dossier', szene_souveraenitaet),
    Szene(12, 'Die UN-Generalversammlung forderte Großbritannien daraufhin auf, seine Verwaltung abzuziehen. '
              'Außerdem sollte London bei der Umsiedlung mauritischer Staatsangehöriger zusammenarbeiten, darunter '
              'Chagossen.', 'UN', szene_un2019),
    Szene(13, '2023 teilte der Internationale Seegerichtshof die Meeresgebiete auf, in denen sich die Ansprüche von '
              'Mauritius und den Malediven überschnitten.', 'Maldives Independent', szene_seegericht),
    Szene(14, 'Am 22. Mai 2025 unterzeichneten Mauritius und Großbritannien den Vertrag. Mauritius soll die '
              'Souveränität über das gesamte Archipel erhalten. Großbritannien pachtet Diego Garcia zunächst für 99 '
              'Jahre, mit möglicher Verlängerung um 40 Jahre.', 'House of Lords', szene_vertrag2025),
    Szene(15, 'Im Januar 2026 argumentierte das Londoner Institut Chatham House, eine britische Ratifizierung würde '
              'nicht gegen Völkerrecht verstoßen.', 'Chatham House', szene_chatham),
    Szene(16, 'Doch die Umsetzung stockt. Nach Berichten lehnt US-Präsident Trump den Vertrag ab und bezweifelt, dass '
              'er die Basis ausreichend schützt. Im April 2026 legte London sein Ratifizierungsgesetz auf Eis.',
          'AsiaNews, MauritiusNews', szene_stockt),
    Szene(17, 'Im Februar 2026 kündigte der Präsident der Malediven an, die Souveränität von Mauritius über das '
              'Archipel nicht mehr anzuerkennen. Mauritius setzte daraufhin die diplomatischen Beziehungen aus.',
          'Observer Research Foundation', szene_malediven),
    Szene(18, 'Auch in Mauritius ist der Vertrag umstritten. Laut Regierung kostete die Beratung durch ausländische '
              'Anwälte seit November 2024 rund 408.000 Pfund, etwa 25 Millionen Rupien.', "allAfrica / L'Express",
          szene_kosten),
    Szene(19, 'Oppositionsführer Pravind Jugnauth fragt nach der Rolle des britischen Juristen Sir Geoffrey Cox und '
              'spricht von mehr als 25 Millionen Rupien. Belegt hat er diese Zahl laut Bericht nicht.', 'Défi Media',
          szene_behauptung),
    Szene(20, 'Premierminister Navin Ramgoolam verlangt von London bis Dezember 2026 einen Fahrplan zur '
              'Ratifizierung. Sonst will Mauritius im neuen Jahr rechtlich vorgehen.', 'MauritiusNews',
          szene_frist),
    Szene(21, 'Die Beteiligten im Überblick. Die Regierung will die Ratifizierung, die Opposition fordert '
              'Erklärungen. London hat unterzeichnet, zieht aber ohne die USA nicht weiter. Die USA zweifeln am '
              'Vertrag, die Malediven erkennen die Souveränität von Mauritius nicht mehr an. Und die Chagossen sind '
              'gespalten: Eine Gruppe unterstützt den Vertrag, in Großbritannien ansässige Gruppen lehnen ihn ab.',
          'Dossier', szene_akteure),
    Szene(22, 'Offen bleibt: Legt London bis Dezember einen Fahrplan vor? Welche rechtlichen Schritte folgen sonst? '
              'Wie geht der Streit mit den Malediven weiter? Und welche Rechte erhalten die Chagossen auf Rückkehr?',
          '', szene_offen),
    Szene(23, 'Kurz gesagt: Ein Vertrag ist unterschrieben, aber nicht in Kraft, und im Dezember läuft die Frist von '
              'Mauritius ab.', '', szene_fazit),
    Szene(24, 'Mehr Hintergründe und alle Quellen sowie die neuesten Meldungen zum Chagos-Archipel finden Sie auf '
              'gazet.morisyen.de. Und unsere täglichen Nachrichten aus Mauritius gibt es hier auf unserem Kanal. '
              'Bis bald!', '', szene_ende),
]

TEXT_EN: dict[int, str] = {
    1: 'In May 2025, Mauritius and the United Kingdom signed a treaty: the Chagos Archipelago is to go to Mauritius. '
       'But to this day, the treaty has not come into force.',
    2: 'Who owns the Chagos Archipelago, and why is it so disputed? As of the end of November 2026.',
    3: 'The archipelago lies in the middle of the Indian Ocean, about 2,150 kilometres north-east of Mauritius. Its '
       'best-known island is Diego Garcia, home to a military base used jointly by the United Kingdom and the '
       'United States.',
    4: 'In September 1965, before independence, representatives of the colony of Mauritius agreed in London to the '
       'separation of the archipelago. In November, Britain made it the British Indian Ocean Territory.',
    5: 'In 2019, the International Court of Justice found that the representatives had no authority to do so under '
       'the constitution of the time.',
    6: 'As early as December 1965, the UN General Assembly called on London not to dismember the territory of '
       'Mauritius.',
    7: 'In 1966, the United Kingdom and the United States agreed on the use of Diego Garcia. In March 1968, Mauritius '
       'became independent, but without the Chagos Archipelago.',
    8: "To make way for the base, the archipelago's entire population was expelled by 1973. Human Rights Watch "
       'estimates that between 1,500 and 1,750 Chagossians lived there in 1965; other estimates put the figure at up '
       'to 2,000. Most were taken to Mauritius and the Seychelles and were barred from returning.',
    9: 'Mauritius sees the separation as a breach of the right to decolonisation and has demanded the return of the '
       'islands for decades. At stake are territory, maritime areas and, for the displaced Chagossians, the right to '
       'return.',
    10: 'In 2019, in an advisory opinion, the International Court of Justice found that the decolonisation of '
        'Mauritius had not been lawfully completed in 1968. The judges voted 13 to 1.',
    11: 'According to experts, however, the court did not rule on sovereignty itself.',
    12: 'The UN General Assembly then demanded that the United Kingdom withdraw its administration. London was also '
        'to cooperate in resettling Mauritian nationals, including Chagossians.',
    13: 'In 2023, the International Tribunal for the Law of the Sea divided the maritime areas where the claims of '
        'Mauritius and the Maldives overlapped.',
    14: 'On 22 May 2025, Mauritius and the United Kingdom signed the treaty. Mauritius is to gain sovereignty over the '
        'entire archipelago. The United Kingdom will lease Diego Garcia for an initial 99 years, with a possible '
        'extension of 40 years.',
    15: 'In January 2026, the London think tank Chatham House argued that British ratification would not breach '
        'international law.',
    16: 'But implementation has stalled. According to reports, US President Trump opposes the treaty and doubts that '
        'it adequately protects the base. In April 2026, London shelved its ratification bill.',
    17: 'In February 2026, the President of the Maldives announced that his country would no longer recognise '
        'Mauritian sovereignty over the archipelago. Mauritius then suspended diplomatic relations.',
    18: 'The treaty is also disputed in Mauritius itself. According to the government, advice from foreign lawyers '
        'since November 2024 cost around 408,000 pounds, about 25 million rupees.',
    19: 'Opposition leader Pravind Jugnauth is questioning the role of British lawyer Sir Geoffrey Cox and speaks of '
        'more than 25 million rupees. According to the report, he has not backed up this figure.',
    20: 'Prime Minister Navin Ramgoolam wants London to present a roadmap for ratification by December 2026. '
        'Otherwise, Mauritius intends to take legal action in the new year.',
    21: 'Here are the main players. The government wants ratification, while the opposition is demanding '
        'explanations. London has signed but will not move forward without the United States. The United States has '
        'doubts about the treaty, and the Maldives no longer recognises Mauritian sovereignty. And the Chagossians '
        'are divided: one group supports the treaty, while groups based in Britain oppose it.',
    22: 'Still open: will London present a roadmap by December? What legal steps will follow if not? How will the '
        'dispute with the Maldives develop? And what rights of return will the Chagossians have?',
    23: "In short: a treaty has been signed but is not in force, and Mauritius's deadline runs out in December.",
    24: 'More background, all sources and the latest news on the Chagos Archipelago are at gazet.morisyen.de. And our '
        'daily news from Mauritius is right here on our channel. See you soon!',
}
TEXT_FR: dict[int, str] = {
    1: "En mai 2025, Maurice et le Royaume-Uni ont signé un traité : l'archipel des Chagos doit revenir à Maurice. Mais à ce jour, ce traité n'est toujours pas entré en vigueur.",
    2: "À qui appartient l'archipel des Chagos, et pourquoi est-ce si contesté ? Situation à la fin novembre 2026.",
    3: "L'archipel se trouve au milieu de l'océan Indien, à environ 2 150 kilomètres au nord-est de Maurice. Son île la plus connue est Diego Garcia, qui abrite une base militaire utilisée conjointement par le Royaume-Uni et les États-Unis.",
    4: "En septembre 1965, avant l'indépendance, des représentants de la colonie de Maurice ont accepté à Londres la séparation de l'archipel. En novembre, le Royaume-Uni en a fait le Territoire britannique de l'océan Indien.",
    5: "En 2019, la Cour internationale de justice a estimé que ces représentants n'étaient pas habilités à le faire selon la Constitution de l'époque.",
    6: "Dès décembre 1965, l'Assemblée générale de l'ONU a demandé à Londres de ne pas démembrer le territoire de Maurice.",
    7: "En 1966, le Royaume-Uni et les États-Unis se sont entendus sur l'utilisation de Diego Garcia. En mars 1968, Maurice est devenue indépendante, mais sans l'archipel des Chagos.",
    8: "Pour la base, toute la population de l'archipel a été expulsée jusqu'en 1973. Selon Human Rights Watch, entre 1 500 et 1 750 Chagossiens y vivaient en 1965 ; d'autres estimations parlent de jusqu'à 2 000 personnes. La plupart ont été emmenés à Maurice et aux Seychelles, et le retour leur a été interdit.",
    9: "Maurice voit dans la séparation une violation du droit à la décolonisation et réclame depuis des décennies la restitution des îles. Il s'agit de territoire, d'espaces maritimes et, pour les Chagossiens déplacés, du droit au retour.",
    10: "En 2019, dans un avis consultatif, la Cour internationale de justice a estimé que la décolonisation de Maurice n'avait pas été menée à bien de manière licite en 1968. Les juges ont voté à 13 contre 1.",
    11: "Selon des spécialistes, la Cour ne s'est toutefois pas prononcée sur la souveraineté elle-même.",
    12: "L'Assemblée générale de l'ONU a ensuite exigé que le Royaume-Uni retire son administration. Londres devait aussi coopérer à la réinstallation de ressortissants mauriciens, dont des Chagossiens.",
    13: 'En 2023, le Tribunal international du droit de la mer a partagé les zones maritimes où les revendications de Maurice et des Maldives se chevauchaient.',
    14: "Le 22 mai 2025, Maurice et le Royaume-Uni ont signé le traité. Maurice doit obtenir la souveraineté sur l'ensemble de l'archipel. Le Royaume-Uni loue Diego Garcia pour une première durée de 99 ans, avec une prolongation possible de 40 ans.",
    15: "En janvier 2026, l'institut londonien Chatham House a estimé qu'une ratification britannique ne violerait pas le droit international.",
    16: "Mais la mise en œuvre est bloquée. Selon plusieurs médias, le président américain Trump rejette le traité et doute qu'il protège suffisamment la base. En avril 2026, Londres a gelé son projet de loi de ratification.",
    17: "En février 2026, le président des Maldives a annoncé que son pays ne reconnaissait plus la souveraineté de Maurice sur l'archipel. Maurice a alors suspendu ses relations diplomatiques.",
    18: "À Maurice aussi, le traité fait débat. Selon le gouvernement, les conseils d'avocats étrangers ont coûté depuis novembre 2024 environ 408 000 livres, soit quelque 25 millions de roupies.",
    19: "Le leader de l'opposition, Pravind Jugnauth, s'interroge sur le rôle du juriste britannique Sir Geoffrey Cox et parle de plus de 25 millions de roupies. Selon l'article, il n'a pas étayé ce chiffre.",
    20: "Le Premier ministre Navin Ramgoolam demande à Londres une feuille de route pour la ratification d'ici décembre 2026. Sinon, Maurice entend engager des démarches juridiques l'an prochain.",
    21: "Voici les principaux acteurs. Le gouvernement veut la ratification, l'opposition demande des explications. Londres a signé, mais n'avance pas sans les États-Unis. Les États-Unis doutent du traité, et les Maldives ne reconnaissent plus la souveraineté de Maurice. Enfin, les Chagossiens sont divisés : un groupe soutient le traité, des groupes établis au Royaume-Uni s'y opposent.",
    22: "Reste à savoir : Londres présentera-t-il une feuille de route d'ici décembre ? Quelles démarches juridiques suivront sinon ? Comment évoluera le différend avec les Maldives ? Et quels droits au retour auront les Chagossiens ?",
    23: 'En bref : un traité est signé, mais pas en vigueur, et le délai fixé par Maurice expire en décembre.',
    24: "Plus de contexte, toutes les sources et les dernières informations sur l'archipel des Chagos sont sur gazet.morisyen.de. Et nos informations quotidiennes de Maurice, c'est ici, sur notre chaîne. À bientôt !",
}
TEXTE = {'en': TEXT_EN, 'fr': TEXT_FR}

QUELLEN = [
    ('Internationaler Gerichtshof – Gutachten 2019 (worldcourts.com)',
     'https://www.worldcourts.com/icj/eng/decisions/2019.02.25_Mauritius.htm'),
    ('Internationaler Gerichtshof – Zusammenfassung 2019',
     'https://www.icj-cij.org/public/files/case-related/169/169-20190225-SUM-01-00-EN.pdf'),
    ('UN – Generalversammlung 2019', 'https://press.un.org/en/2019/ga12146.doc.htm'),
    ('ASIL Insights – The Chagos Advisory Opinion',
     'https://www.asil.org/insights/volume/23/issue/2/chagos-advisory-opinion-and-decolonization-mauritius'),
    ('Human Rights Watch (2023)',
     'https://www.hrw.org/report/2023/02/15/thats-when-nightmare-started/uk-and-us-forced-displacement-chagossians-and'),
    ('House of Lords Library', 'https://lordslibrary.parliament.uk/uk-mauritius-treaty-on-the-chagos-archipelago/'),
    ('House of Lords International Agreements Committee',
     'https://publications.parliament.uk/pa/ld5901/ldselect/ldintagr/146/14603.htm'),
    ('Maldives Independent',
     'https://maldivesindependent.com/explainer/the-chagos-dispute-explained-colonial-borders-displaced-people-and-a-small-nation-defying-international-law-0755'),
    ('Chatham House',
     'https://www.chathamhouse.org/2026/01/uk-ratification-chagos-archipelago-treaty-will-not-violate-international-law'),
    ('AsiaNews',
     'https://www.asianews.it/en/articles/trump-opposes-chagos-islands-agreement-diego-garcia-base-at-the-centre-of-tensions'),
    ('Observer Research Foundation (ORF)',
     'https://www.orfonline.org/expert-speak/the-maldives-chagos-claim-implications-for-india'),
    ('MauritiusNews', 'https://mauritius-news.com/article/chagos-deal-mauritius-and-uk-set-december-2026-deadline'),
    ("allAfrica / L'Express (PNQ)", 'https://fr.allafrica.com/stories/202604220722.html'),
    ('Défi Media',
     'https://defimedia.info/chagos-pravind-jugnauth-questionne-le-role-de-sir-geoffrey-cox-et-evoque-plus-de-rs-25-m-versees-un'),
    ('Wikipedia – Chagossians', 'https://en.wikipedia.org/wiki/Chagossians'),
    ('Karte: Natural Earth (gemeinfrei)', 'https://www.naturalearthdata.com'),
]


# ----------------------------------------------------------------- Vorschaubild und YouTube

VORSCHAU_FOTO = None  # statt Foto: Karte (Natural Earth, gemeinfrei), siehe vorschau_grafik()


def vorschau_grafik(breite: int, hoehe: int) -> Image.Image:
    """Karte für das Vorschaubild: Mauritius, Chagos-Archipel mit Rahmen, Diego Garcia rot, Linie dazwischen.
    Der Ausschnitt ist so gewählt, dass Mauritius und Diego Garcia rechts vom Verlauf zur Bildmitte liegen."""
    m = 19.2  # Pixel je Breitengrad
    nord = 5.5
    k = math.cos(math.radians(nord - hoehe / m / 2))
    west = 57.55 - 360 / (k * m)
    ausschnitt = (west, nord - hoehe / m, west + breite / (k * m), nord)
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, breite, hoehe)
    c = cairo.Context(fl)
    c.set_source_rgb(*NAVY)
    c.paint()
    punkt = regionalkarte(c, ausschnitt, 0, 0, hoehe, 1.6)
    mx, my = punkt(57.55, -20.2)
    dx, dy = punkt(72.41, -7.31)
    c.set_source_rgba(*HELL, 0.9)
    c.set_line_width(5)
    c.set_dash([18, 12])
    c.move_to(mx, my)
    c.line_to(dx, dy)
    c.stroke()
    c.set_dash([])
    # Rahmen mittig um Diego Garcia (im Video umfasst er das ganze Archipel; hier ist er Markierung wie bei Mauritius)
    c.set_source_rgb(*NAVY)
    runde_box(c, dx - 48, dy - 48, 96, 96, 16)
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.9)
    c.set_line_width(4)
    c.set_dash([14, 10])
    runde_box(c, dx - 48, dy - 48, 96, 96, 16)
    c.stroke()
    c.set_dash([])
    for r, a in ((40, 0.2), (28, 0.32)):
        c.set_source_rgba(*ROT, a)
        c.arc(dx, dy, r, 0, 2 * math.pi)
        c.fill()
    c.set_source_rgb(*ROT)
    c.arc(dx, dy, 16, 0, 2 * math.pi)
    c.fill()
    # Mauritius als vergrößerter Umriss (in echter Größe nur ~20 px), mit gestricheltem Rahmen wie beim Archipel
    ring = es._INSELN['mauritius']['umriss']
    xs, ys = [q[0] for q in ring], [q[1] for q in ring]
    kx = math.cos(math.radians(-20.2))
    groesse = 64 / (max(ys) - min(ys))  # Inselhöhe in Pixeln
    mlon, mlat = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    pts = es._chaikin([(mx + (x - mlon) * kx * groesse, my - (y - mlat) * groesse) for x, y in ring], 3)
    bx0, bx1 = min(q[0] for q in pts) - 16, max(q[0] for q in pts) + 16
    by0, by1 = min(q[1] for q in pts) - 16, max(q[1] for q in pts) + 16
    c.set_source_rgb(*NAVY)  # Rahmen innen frei: keine Linie, kein Réunion-Rand unter der Insel
    runde_box(c, bx0, by0, bx1 - bx0, by1 - by0, 16)
    c.fill()
    c.new_path()
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.close_path()
    c.set_source_rgb(*WASSER)
    c.fill_preserve()
    c.set_source_rgba(1, 1, 1, 0.9)
    c.set_line_width(2)
    c.stroke()
    c.set_source_rgba(1, 1, 1, 0.9)
    c.set_line_width(4)
    c.set_dash([14, 10])
    runde_box(c, bx0, by0, bx1 - bx0, by1 - by0, 16)
    c.stroke()
    c.set_dash([])
    fl.flush()
    return Image.frombuffer('RGBA', (breite, hoehe), bytes(fl.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')


VORSCHAU = {
    'de': {'reihe': 'GAZET MORISYEN ERKLÄRT', 'titel': ['Wem gehört', 'das Chagos-', 'Archipel?'],
           'zahl': '99 Jahre', 'zahl_text': 'Pacht für Diego Garcia', 'stand': 'STAND: NOV. 2026',
           'foto': 'Karte: Natural Earth'},
    'en': {'reihe': 'GAZET MORISYEN EXPLAINS', 'titel': ['Who owns', 'the Chagos', 'Archipelago?'],
           'zahl': '99 years', 'zahl_text': 'Diego Garcia lease', 'stand': 'AS OF NOV 2026',
           'foto': 'Map: Natural Earth'},
    'fr': {'reihe': 'GAZET MORISYEN EXPLIQUE', 'titel': ['À qui appartient', "l'archipel", 'des Chagos ?'],
           'zahl': '99 ans', 'zahl_text': 'bail de Diego Garcia', 'stand': 'SITUATION : NOV. 2026',
           'foto': 'Carte : Natural Earth'},
}

FOTO_SEITE = ''  # kein Foto

YOUTUBE = {
    'de': {
        'datei': 'lernvideo-chagos',
        'titel': 'Wem gehört das Chagos-Archipel? (Stand Nov. 2026) | Gazet Morisyen erklärt',
        'text': ('Mauritius und Großbritannien haben 2025 einen Vertrag über das Chagos-Archipel unterzeichnet, doch er '
                 'ist nicht in Kraft. Wir erklären die Abtrennung 1965, die Vertreibung der Chagossen, das Gutachten '
                 'des Internationalen Gerichtshofs, den Vertrag mit der Pacht für Diego Garcia und warum die '
                 'Umsetzung stockt.\n\n'
                 'Stand: 28. November 2026. Neuere Entwicklungen, alle Zahlen und Hintergründe im Dossier:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Quellen',
        'ki': ('Hinweis: Die Sprecherstimme ist synthetisch (Piper, Stimme „Thorsten“). Grafiken und Animationen: '
               'Gazet Morisyen.'),
        'tags': ['Mauritius', 'Chagos', 'Chagos-Archipel', 'Diego Garcia', 'Chagossen', 'Internationaler Gerichtshof',
                 'Erklärvideo', 'Gazet Morisyen'],
        'untertitel': 'Deutsch',
    },
    'en': {
        'datei': 'lernvideo-chagos-en',
        'titel': 'Who owns the Chagos Archipelago? (as of Nov 2026) | Gazet Morisyen explains',
        'text': ('Mauritius and the United Kingdom signed a treaty on the Chagos Archipelago in 2025, but it has not '
                 'come into force. We explain the 1965 separation, the expulsion of the Chagossians, the International '
                 'Court of Justice opinion, the treaty with the Diego Garcia lease and why implementation has '
                 'stalled.\n\n'
                 'As of 28 November 2026. Later developments, all figures and background in our explainer:\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'ki': 'Note: the narration uses a synthetic voice (Piper, voice "Cori"). Graphics and animation: Gazet Morisyen.',
        'tags': ['Mauritius', 'Chagos', 'Chagos Archipelago', 'Diego Garcia', 'Chagossians',
                 'International Court of Justice', 'explainer', 'Gazet Morisyen'],
        'untertitel': 'English',
    },
    'fr': {
        'datei': 'lernvideo-chagos-fr',
        'titel': "À qui appartient l'archipel des Chagos ? (situation nov. 2026) | Gazet Morisyen explique",
        'text': ("Maurice et le Royaume-Uni ont signé en 2025 un traité sur l'archipel des Chagos, mais il n'est pas "
                 "entré en vigueur. Nous expliquons la séparation de 1965, l'expulsion des Chagossiens, l'avis de la "
                 'Cour internationale de justice, le traité avec le bail de Diego Garcia et pourquoi sa mise en '
                 'œuvre est bloquée.\n\n'
                 'Situation au 28 novembre 2026. Évolutions récentes, chiffres et contexte dans notre dossier :\n'
                 f'{DOSSIER_URL}'),
        'quellen': 'Sources',
        'ki': 'Remarque : la voix est synthétique (Piper, voix « SIWIS »). Graphiques et animations : Gazet Morisyen.',
        'tags': ['Maurice', 'Chagos', 'archipel des Chagos', 'Diego Garcia', 'Chagossiens',
                 'Cour internationale de justice', 'explication', 'Gazet Morisyen'],
        'untertitel': 'Français',
    },
}

# Mit Piper veröffentlicht, ohne abgelegte Tonspur: bei neuem Rendern weiter Piper statt der Standardstimme
ELEVENLABS = {}
