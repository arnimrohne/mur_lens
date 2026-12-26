#!/usr/bin/env python3
"""
Gazet Morisyen – tägliche Nachrichtensendung als Video (MVP mit Standbildern).

Liest daten.json (Branch zeitung-daten), wählt die Themen der letzten 24 Stunden,
spricht sie mit Piper-Stimmen in Deutsch, Französisch und Englisch und rendert
je Sprache ein MP4 (1920×1080) samt Vorschaubild und YouTube-Texten.

Aufruf:
  python erzeuge_sendung.py --daten daten.json --stimmen <ordner> --ausgabe <ordner>
          [--sprachen de,fr,en] [--jetzt 2026-11-27T09:00:00+04:00]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wetter as wetterdienst  # noqa: E402

HIER = Path(__file__).resolve().parent
SCHRIFTEN = HIER / 'schriften'
LOGO = HIER.parent / 'public' / 'icons' / 'gazet-logo.png'

BREITE, HOEHE = 1920, 1080
RAND = 120
MU = dt.timezone(dt.timedelta(hours=4))  # Mauritius, keine Sommerzeit

# Farbwelt der Website
BG = '#fdfaf5'
FG = '#14181f'
MUTED = '#6b6357'
LINE = '#ece3d7'
LAGOON = '#0f6e5c'
ROT = '#c8323c'
FLAGGE = ['#c8323c', '#1f4fa3', '#e0a800', '#1f8a4c']

MAX_THEMEN = 8
PAUSE_S = 0.8  # Stille nach jedem Abschnitt
SATZ_PAUSE_S = 0.45  # Pause zwischen zwei Sätzen
KOMMA_PAUSE_S = 0.25  # Pause nach Doppelpunkt oder Semikolon

STIMMEN = {
    'de': ('de_DE-thorsten-high', 'Thorsten-Voice (CC0)'),
    'fr': ('fr_FR-siwis-medium', 'SIWIS French Speech Synthesis Database (CC BY 4.0)'),
    'en': ('en_GB-cori-high', 'Cori, LibriVox (public domain)'),
}

RUBRIKEN = {
    'de': {'politik': 'Politik', 'wirtschaft': 'Wirtschaft', 'soziales': 'Soziales', 'umwelt': 'Umwelt',
           'justiz': 'Polizei & Justiz', 'sport': 'Sport', 'alltag': 'Kultur'},
    'fr': {'politik': 'Politique', 'wirtschaft': 'Économie', 'soziales': 'Société', 'umwelt': 'Environnement',
           'justiz': 'Police & justice', 'sport': 'Sport', 'alltag': 'Culture'},
    'en': {'politik': 'Politics', 'wirtschaft': 'Business', 'soziales': 'Society', 'umwelt': 'Environment',
           'justiz': 'Police & courts', 'sport': 'Sport', 'alltag': 'Culture'},
}

WOCHENTAGE = {
    'de': ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'],
    'fr': ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche'],
    'en': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
}
MONATE = {
    'de': ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober',
           'November', 'Dezember'],
    'fr': ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre',
           'novembre', 'décembre'],
    'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
           'November', 'December'],
}

T = {
    'de': {
        'untertitel': 'Die Tageszeitung für Mauritius',
        'sendung': 'Nachrichten aus Mauritius',
        'top': 'Top-Thema',
        'quelle': 'Quelle',
        'quellen': 'Quellen',
        'zuvor': 'Zuvor',
        'mehr': 'Alle Meldungen und Quellen',
        'newsletter': 'Newsletter: gazet.morisyen.de/newsletter',
        'kapitel_start': 'Begrüßung',
        'kapitel_ende': 'Verabschiedung',
        'wetter': ('Wetter heute', 'Wetter morgen'),
        'regen': 'Regen',
        'wetterquelle': 'Wetterdaten: MET Norway (CC BY 4.0)',
        'titel': 'Nachrichten aus Mauritius · {datum_kurz} | Gazet Morisyen',
        'ki': 'Sprecherstimme synthetisch erzeugt (Piper TTS, Stimme: {stimme}). Texte: eigene Zusammenfassungen der Redaktion Gazet Morisyen.',
        'impressum': 'Impressum: https://gazet.morisyen.de/impressum',
        'heute_themen': 'Die Themen',
        'ki_sprecher': 'Moderation zu Beginn und Ende: KI-generierte Person (Bild: RealVisXL, Animation: Kling AI); keine reale Person.',
        'ki_marke': 'KI-Moderation',
    },
    'fr': {
        'untertitel': 'Le quotidien de Maurice',
        'sendung': "L'actualité de Maurice",
        'top': 'À la une',
        'quelle': 'Source',
        'quellen': 'Sources',
        'zuvor': 'Auparavant',
        'mehr': 'Toutes les infos et sources',
        'newsletter': 'Newsletter : gazet.morisyen.de/newsletter',
        'kapitel_start': 'Introduction',
        'kapitel_ende': 'Conclusion',
        'wetter': ('Météo du jour', 'Météo de demain'),
        'regen': 'Pluie',
        'wetterquelle': 'Données météo : MET Norway (CC BY 4.0)',
        'titel': "L'actualité de Maurice · {datum_kurz} | Gazet Morisyen",
        'ki': 'Voix de synthèse (Piper TTS, voix : {stimme}). Textes : résumés rédigés par Gazet Morisyen.',
        'impressum': 'Mentions légales : https://gazet.morisyen.de/impressum',
        'heute_themen': 'Au sommaire',
        'ki_sprecher': 'Présentation au début et à la fin : personne générée par IA (image : RealVisXL, animation : Kling AI) ; pas une personne réelle.',
        'ki_marke': 'Présentation IA',
    },
    'en': {
        'untertitel': 'The daily paper for Mauritius',
        'sendung': 'News from Mauritius',
        'top': 'Top story',
        'quelle': 'Source',
        'quellen': 'Sources',
        'zuvor': 'Previously',
        'mehr': 'All stories and sources',
        'newsletter': 'Newsletter: gazet.morisyen.de/newsletter',
        'kapitel_start': 'Welcome',
        'kapitel_ende': 'Goodbye',
        'wetter': ('Weather today', 'Weather tomorrow'),
        'regen': 'Rain',
        'wetterquelle': 'Weather data: MET Norway (CC BY 4.0)',
        'titel': 'News from Mauritius · {datum_kurz} | Gazet Morisyen',
        'ki': 'Synthetic narrator voice (Piper TTS, voice: {stimme}). Texts: original summaries by Gazet Morisyen.',
        'impressum': 'Legal notice: https://gazet.morisyen.de/impressum',
        'heute_themen': 'In this edition',
        'ki_sprecher': 'Opening and closing presenter: AI-generated person (image: RealVisXL, animation: Kling AI); not a real person.',
        'ki_marke': 'AI presenter',
    },
}

# Sendung zweimal pro Woche (FORMAT 'woche'): Themen seit der letzten Sendung. Abweichende Texte überschreiben T.
FORMAT = 'tag'
SENDETAGE = (2, 4)  # Mittwoch und Freitag (Montag = 0), je 22:15 Uhr Mauritius (cron-job.org)
SENDEBEGINN = dt.time(21, 30)  # was vor dieser Uhrzeit am letzten Sendetag gemeldet wurde, lief schon
WOCHE = {
    'de': {
        'titel': 'Nachrichten aus Mauritius · KW {kw} · {wt}, {datum_kurz} | Gazet Morisyen',
        'kurz': 'Kurz notiert',
        'kurz_einleitung': 'Und kurz notiert:',
        'kw': 'KW {kw}',
    },
    'fr': {
        'titel': "L'actualité de Maurice · S{kw} · {wt} {datum_kurz} | Gazet Morisyen",
        'kurz': 'En bref',
        'kurz_einleitung': 'Et en bref :',
        'kw': 'Semaine {kw}',
    },
    'en': {
        'titel': 'News from Mauritius · Week {kw} · {wt}, {datum_kurz} | Gazet Morisyen',
        'kurz': 'In brief',
        'kurz_einleitung': 'And in brief:',
        'kw': 'Week {kw}',
    },
}
GRUSS_WOCHE = {
    'de': ('Guten Abend und herzlich willkommen zu den Nachrichten aus Mauritius. '
           'Hier sind die wichtigsten Themen seit {vorher}.',
           'Das waren die Nachrichten aus Mauritius. Alle Meldungen mit Quellen finden Sie täglich auf '
           'gazet punkt morisyen punkt D E. Die nächste Ausgabe gibt es am {naechste}. Bis dahin!'),
    'fr': ("Bonsoir et bienvenue dans l'actualité de Maurice. Voici l'essentiel depuis {vorher}.",
           "C'était l'actualité de Maurice. Retrouvez chaque jour toutes les informations et leurs sources sur "
           'gazet point morisyen point D E. Prochain rendez-vous {naechste}. À bientôt !'),
    'en': ('Good evening and welcome to the news from Mauritius. Here are the main stories since {vorher}.',
           "That was the news from Mauritius. You'll find every story and its sources each day at "
           'gazet dot morisyen dot D E. Our next edition is on {naechste}. See you then!'),
}


def letzte_sendung(jetzt: dt.datetime) -> dt.datetime:
    """Beginn des Zeitraums: SENDEBEGINN am letzten Sendetag vor heute (Mauritius-Zeit)."""
    heute = jetzt.astimezone(MU).date()
    for zurueck in range(1, 8):
        tag = heute - dt.timedelta(days=zurueck)
        if tag.weekday() in SENDETAGE:
            return dt.datetime.combine(tag, SENDEBEGINN, MU)
    return jetzt - dt.timedelta(days=7)


def naechster_sendetag(tag: dt.date) -> dt.date:
    for vor in range(1, 8):
        if (tag + dt.timedelta(days=vor)).weekday() in SENDETAGE:
            return tag + dt.timedelta(days=vor)
    return tag + dt.timedelta(days=7)


WOCHE_MIN = 6  # mindestens so viele Hauptthemen (wenn der Zeitraum so viele hergibt)
WOCHE_MAX = 10  # Obergrenze, auch wenn viele Themen hohes Gewicht haben
WOCHE_KURZ = 6  # Themen in „Kurz notiert“
RUBRIK_MAX = 3  # höchstens so viele Hauptthemen je Rubrik (Gewicht 5 zählt nicht mit)


def tx(sprache: str) -> dict:
    """Texte der Sendung; im Wochenformat mit den Wochen-Texten überschrieben."""
    return {**T[sprache], **WOCHE[sprache]} if FORMAT == 'woche' else T[sprache]


# Wechselnde Begrüßungen und Verabschiedungen: Gruß × Beiwort × Wort, je Tag eine andere Kombination.
GRUSS = {
    'de': {
        'gruss': ['Herzlich willkommen', 'Willkommen', 'Ich begrüße Sie', 'Schön, dass Sie dabei sind. Willkommen'],
        'beiwort': ['aktuellen', 'neuesten', 'heutigen'],
        'wort': ['Nachrichten', 'Meldungen', 'Themen'],
        'satz': '{gruss} zu den {beiwort} {wort} aus Mauritius.',
        'abschied': [
            'Das waren die {wort} für heute. Alle Meldungen mit Quellen finden Sie auf gazet punkt morisyen punkt D E. Bis morgen.',
            'So weit die {wort} aus Mauritius. Mehr dazu auf gazet punkt morisyen punkt D E. Ich wünsche Ihnen einen schönen Tag.',
            'Das war es für heute. Alle Quellen und weitere Meldungen auf gazet punkt morisyen punkt D E. Auf Wiedersehen.',
        ],
    },
    'fr': {
        'gruss': ['Bonjour et bienvenue', 'Bienvenue', 'Je vous souhaite la bienvenue', 'Ravi de vous retrouver. Bienvenue'],
        'beiwort': ['', 'dernières', 'principales'],
        'wort': ['nouvelles', 'informations', 'actualités'],
        'satz': '{gruss}. Voici les {beiwort} {wort} de Maurice.',
        'abschied': [
            "C'est tout pour aujourd'hui. Retrouvez toutes les {wort} et leurs sources sur gazet point morisyen point D E. À demain.",
            "Voilà pour les {wort} de Maurice. Plus de détails sur gazet point morisyen point D E. Bonne journée.",
            "C'était l'essentiel du jour. Toutes les sources sur gazet point morisyen point D E. Au revoir.",
        ],
    },
    'en': {
        'gruss': ['Hello and welcome', 'Welcome', 'Good to have you with us. Welcome', 'A warm welcome'],
        'beiwort': ['the latest', "today's", 'the top'],
        'wort': ['news', 'headlines', 'stories'],
        'satz': '{gruss} to {beiwort} {wort} from Mauritius.',
        'abschied': [
            "That's all for today. You'll find every story and its sources at gazet dot morisyen dot D E. See you tomorrow.",
            'And those were the {wort} from Mauritius. More at gazet dot morisyen dot D E. Have a good day.',
            "That's it for now. All sources at gazet dot morisyen dot D E. Goodbye.",
        ],
    },
}


def gruss_und_abschied(sprache: str, tag: dt.date) -> tuple[str, str]:
    if FORMAT == 'woche':
        vorher = WOCHENTAGE[sprache][letzte_sendung(dt.datetime.combine(tag, dt.time(22), MU)).weekday()]
        naechste = WOCHENTAGE[sprache][naechster_sendetag(tag).weekday()]
        gruss, abschied = GRUSS_WOCHE[sprache]
        return gruss.format(vorher=vorher), abschied.format(naechste=naechste)
    k = GRUSS[sprache]
    n = tag.toordinal()
    wort = k['wort'][n % len(k['wort'])]
    satz = k['satz'].format(gruss=k['gruss'][(n // 3) % len(k['gruss'])],
                            beiwort=k['beiwort'][(n // 2) % len(k['beiwort'])], wort=wort)
    abschied = k['abschied'][n % len(k['abschied'])].format(wort=wort)
    return re.sub(r'\s+', ' ', satz), abschied


# ----------------------------------------------------------------- Daten

def iso(wert: str) -> dt.datetime:
    return dt.datetime.fromisoformat(wert.replace('Z', '+00:00'))


def datum_lang(tag: dt.date, sprache: str) -> str:
    wt = WOCHENTAGE[sprache][tag.weekday()]
    mo = MONATE[sprache][tag.month - 1]
    if sprache == 'de':
        return f'{wt}, der {tag.day}. {mo} {tag.year}'
    if sprache == 'fr':
        tag_text = '1er' if tag.day == 1 else str(tag.day)
        return f'{wt} {tag_text} {mo} {tag.year}'
    return f'{wt}, {tag.day} {mo} {tag.year}'


def datum_anzeige(tag: dt.date, sprache: str) -> str:
    """Datum für Bild und Titel (ohne „der“)."""
    return datum_lang(tag, sprache).replace(', der ', ', ')


def datum_kurz(tag: dt.date, sprache: str) -> str:
    if sprache == 'en':
        return f'{tag.day} {MONATE["en"][tag.month - 1][:3]} {tag.year}'
    if sprache == 'fr':
        return f'{tag.day:02d}/{tag.month:02d}/{tag.year}'
    return f'{tag.day:02d}.{tag.month:02d}.{tag.year}'


def feld(update: dict, name: str, sprache: str) -> str:
    if sprache != 'de':
        wert = (update.get('i18n') or {}).get(sprache, {}).get(name)
        if wert:
            return wert
    return update.get(name, '')


@dataclass
class Beitrag:
    thema: dict
    update: dict
    top: bool
    woche: dict | None = None  # Texte der Redaktion für den Wochenrückblick: {sprache: {sprechtext, stichpunkte}}

    @property
    def vorher(self) -> dict | None:
        updates = self.thema.get('updates', [])
        return updates[1] if len(updates) > 1 else None


def saetze(text: str) -> list[str]:
    text = re.sub(r'\s+', ' ', text).strip()
    return [x for x in re.split(r'(?<=[.!?…])\s+(?=[A-ZÀ-ÖØ-Þ0-9«„"])', text) if x]


def kuerze(text: str, zeichen: int) -> str:
    """Die ersten ganzen Sätze bis etwa `zeichen` Zeichen."""
    ergebnis = ''
    for satz in saetze(text):
        if ergebnis and len(ergebnis) + len(satz) > zeichen:
            break
        ergebnis = f'{ergebnis} {satz}'.strip()
    return ergebnis


def sendetext(b: Beitrag, name: str, sprache: str) -> str:
    """Vom Redaktions-Agenten geschriebener Sende-Text (update.sendung.<sprache>.<name>), falls vorhanden."""
    return ((b.update.get('sendung') or {}).get(sprache) or {}).get(name, '').strip()


def sprech_beitrag(b: Beitrag, sprache: str) -> str:
    """Was der Sprecher liest: ohne Schlagzeile; mit kurzem Rückblick, wenn es vorher schon Meldungen gab."""
    eigen = ((b.woche or {}).get(sprache) or {}).get('sprechtext', '').strip() or sendetext(b, 'sprechtext', sprache)
    if eigen:
        return eigen
    text = feld(b.update, 'text', sprache)
    if b.vorher:
        rueck = kuerze(feld(b.vorher, 'text', sprache), 160)
        if rueck:
            text += f' {tx(sprache)["zuvor"]}: {rueck}'
    return text


def stichpunkte(b: Beitrag, sprache: str) -> list[str]:
    """Stichpunkte (gekürzte Fassung) für die Folie, geschrieben vom Redaktions-Agenten (sendung.<sprache>.stichpunkte)."""
    eigen = ((b.woche or {}).get(sprache) or {}).get('stichpunkte') \
        or ((b.update.get('sendung') or {}).get(sprache) or {}).get('stichpunkte')
    if isinstance(eigen, list) and eigen:
        return [str(x).strip() for x in eigen if str(x).strip()][:5]
    return []  # ohne Kurzfassung der Redaktion: nur Schlagzeile und Rückblick


def waehle_themen(daten: dict, jetzt: dt.datetime) -> list[Beitrag]:
    """Themen mit Meldung in den letzten 24 Stunden; Top-Themen zuerst, sonst neueste zuerst."""
    themen = [t for t in daten.get('topics', []) if t.get('status') != 'archiv' and t.get('updates')]
    grenze = jetzt - dt.timedelta(hours=24)

    def top_aktuell(t: dict) -> bool:
        if t.get('top'):
            return True
        seit = t.get('topSeit')
        return bool(seit) and iso(seit) >= grenze

    frisch = [t for t in themen if iso(t['aktualisiert']) >= grenze or top_aktuell(t)]
    if len(frisch) < 3:  # ruhiger Tag: mit den neuesten Themen auffüllen
        rest = sorted((t for t in themen if t not in frisch), key=lambda t: t['aktualisiert'], reverse=True)
        frisch += rest[: 3 - len(frisch)]

    frisch.sort(key=lambda t: (not t.get('top'), not top_aktuell(t), -iso(t['aktualisiert']).timestamp()))
    return [Beitrag(t, t['updates'][0], top_aktuell(t)) for t in frisch[:MAX_THEMEN]]


def gewicht(t: dict) -> int:
    """Bedeutung 1–5, von der Redaktion je Thema gesetzt; ohne Angabe 3."""
    try:
        return min(5, max(1, int(t.get('gewicht', 3))))
    except (TypeError, ValueError):
        return 3


@dataclass
class Kurzmeldung:
    thema: dict
    update: dict
    text: dict | None = None  # {sprache: ein Satz}, von der Redaktion


def waehle_woche(daten: dict, jetzt: dt.datetime) -> tuple[list[Beitrag], list[Kurzmeldung]]:
    """Themen seit der letzten Sendung (auch archivierte), nach Bedeutung.

    Hat die Redaktion am Sendetag eine Auswahl geschrieben (daten.wochenrueckblick), gilt diese.
    Sonst: Gewicht 5 und 4 kommen immer (bis WOCHE_MAX), aufgefüllt auf mindestens WOCHE_MIN;
    Gewicht 1–2 nie im Hauptteil, höchstens in „Kurz notiert“.
    """
    grenze = letzte_sendung(jetzt)
    nach_id = {t.get('id'): t for t in daten.get('topics', []) if t.get('updates')}

    def letzte(t: dict) -> dict:
        return t['updates'][0]

    def top_woche(t: dict) -> bool:
        seit = t.get('topSeit')
        return bool(t.get('top')) or (bool(seit) and iso(seit) >= grenze)

    wahl = daten.get('wochenrueckblick') or {}
    if wahl.get('zeit') and abs(jetzt - iso(wahl['zeit'])) <= dt.timedelta(hours=30) and wahl.get('themen'):
        haupt = [Beitrag(nach_id[e['id']], letzte(nach_id[e['id']]), top_woche(nach_id[e['id']]), e.get('sendung'))
                 for e in wahl['themen'] if e.get('id') in nach_id]
        kurz = [Kurzmeldung(nach_id[e['id']], letzte(nach_id[e['id']]), e.get('text'))
                for e in wahl.get('kurz', []) if e.get('id') in nach_id]
        if haupt:
            return haupt[:WOCHE_MAX + 4], kurz[:WOCHE_KURZ + 2]

    def neu_in_woche(t: dict) -> int:
        return sum(1 for u in t['updates'] if iso(u['zeit']) >= grenze)

    themen = [t for t in nach_id.values() if neu_in_woche(t)]
    themen.sort(key=lambda t: (-gewicht(t), not top_woche(t), -neu_in_woche(t), -iso(t['aktualisiert']).timestamp()))

    haupt: list[dict] = []
    je_rubrik: dict[str, int] = {}

    def nimm(t: dict, rubrik_grenze: bool) -> bool:
        r = t.get('rubrik', '')
        if rubrik_grenze and gewicht(t) < 5 and je_rubrik.get(r, 0) >= RUBRIK_MAX:
            return False
        haupt.append(t)
        je_rubrik[r] = je_rubrik.get(r, 0) + 1
        return True

    for t in themen:  # 1) alles Wichtige (Gewicht 4–5)
        if gewicht(t) >= 4 and len(haupt) < WOCHE_MAX:
            nimm(t, True)
    for t in themen:  # 2) auf das Minimum auffüllen, nur Gewicht 3
        if len(haupt) >= WOCHE_MIN:
            break
        if t not in haupt and gewicht(t) == 3:
            nimm(t, True)
    for t in themen:  # 3) falls die Rubrik-Grenze zu viel ausschließt: ohne Grenze auffüllen
        if len(haupt) >= WOCHE_MIN:
            break
        if t not in haupt and gewicht(t) >= 3:
            nimm(t, False)
    rest = [t for t in themen if t not in haupt and gewicht(t) >= 2]
    haupt.sort(key=lambda t: (-gewicht(t), not top_woche(t), -neu_in_woche(t)))
    return ([Beitrag(t, letzte(t), top_woche(t)) for t in haupt],
            [Kurzmeldung(t, letzte(t)) for t in rest[:WOCHE_KURZ]])


def kurz_satz(k: Kurzmeldung, sprache: str) -> str:
    """Ein Satz zur Kurzmeldung: von der Redaktion, sonst der erste Satz der Meldung."""
    eigen = ((k.text or {}).get(sprache) or '').strip()
    if eigen:
        return eigen
    return kuerze(feld(k.update, 'text', sprache), 170) or feld(k.update, 'titel', sprache)


# ----------------------------------------------------------------- Sprache

AUSSPRACHE = json.loads((HIER / 'aussprache.json').read_text(encoding='utf-8'))


# --- Ordnungszahlen bei Datumsangaben ("25. Februar" → "fünfundzwanzigste Februar")

_EINER = ['', 'ein', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun']
_ORD_DE = {1: 'erste', 2: 'zweite', 3: 'dritte', 4: 'vierte', 5: 'fünfte', 6: 'sechste', 7: 'siebte', 8: 'achte',
           9: 'neunte', 10: 'zehnte', 11: 'elfte', 12: 'zwölfte', 13: 'dreizehnte', 14: 'vierzehnte',
           15: 'fünfzehnte', 16: 'sechzehnte', 17: 'siebzehnte', 18: 'achtzehnte', 19: 'neunzehnte'}


def ordnungszahl_de(n: int, gebeugt: bool) -> str:
    if n in _ORD_DE:
        wort = _ORD_DE[n]
    else:
        zehner = {2: 'zwanzig', 3: 'dreißig'}[n // 10]
        wort = (f'{_EINER[n % 10]}und{zehner}' if n % 10 else zehner) + 'ste'
    return wort + ('n' if gebeugt else '')


def _num2words(*args, **kwargs) -> str:
    from num2words import num2words

    return num2words(*args, **kwargs)


_GEBEUGT_VOR = re.compile(r'(?:\b(?:am|vom|zum|beim|im|seit|ab|dem|den|des)\s+)$', re.I)


def daten_sprechen(text: str, sprache: str) -> str:
    if sprache == 'de':
        monate = MONATE['de']

        def ersetze(m: re.Match, monat: str, rest: str = '') -> str:
            tag = int(m.group(1))
            if not 1 <= tag <= 31:
                return m.group(0)
            gebeugt = bool(_GEBEUGT_VOR.search(text[:m.start()]))
            return f'{ordnungszahl_de(tag, gebeugt)} {monat}{rest}'

        # 25.11.2026 / 25.11.
        text = re.sub(r'\b(\d{1,2})\.(\d{1,2})\.(\d{4})?(?!\d)',
                      lambda m: ersetze(m, monate[int(m.group(2)) - 1] if 1 <= int(m.group(2)) <= 12 else m.group(2),
                                        f' {m.group(3)}' if m.group(3) else ''), text)
        # „den 1. und den 2. Januar“, „am 1. und 2. Januar“: beide Tage als Ordnungszahl, gleich gebeugt
        def zwei_tage(m: re.Match) -> str:
            t1, t2 = int(m.group(1)), int(m.group(4))
            if not (1 <= t1 <= 31 and 1 <= t2 <= 31):
                return m.group(0)
            gebeugt = bool(_GEBEUGT_VOR.search(text[:m.start()]))
            artikel = m.group(3) or ''
            return (f'{ordnungszahl_de(t1, gebeugt)} {m.group(2)} {artikel}'
                    f'{ordnungszahl_de(t2, gebeugt or bool(artikel))} {m.group(5)}')

        text = re.sub(rf'\b(\d{{1,2}})\.\s+(und|oder|bis)\s+((?:den|dem|am|zum)\s+)?(\d{{1,2}})\.\s+'
                      rf'({"|".join(monate)})\b', zwei_tage, text)
        # 25. Februar
        text = re.sub(rf'\b(\d{{1,2}})\.\s+({"|".join(monate)})\b', lambda m: ersetze(m, m.group(2)), text)
        # „der 55. Jahrestag“, „zum 3. Mal“: Ordnungszahl nach Artikel/Präposition
        def allgemein(m: re.Match) -> str:
            gebeugt = m.group(1).lower() in {'am', 'vom', 'zum', 'beim', 'im', 'dem', 'den', 'des', 'seinem',
                                             'ihrem', 'seinen', 'ihren', 'zur'}
            wort = _num2words(int(m.group(2)), lang='de', to='ordinal')
            return f'{m.group(1)} {wort}{"n" if gebeugt else ""}'

        text = re.sub(r'\b(der|die|das|dem|den|des|am|vom|zum|zur|beim|im|sein|seine|seinem|seinen|ihr|ihre|ihrem|ihren)'
                      r'\s+(\d{1,4})\.(?=\s+[A-ZÄÖÜ])', allgemein, text, flags=re.I)
    elif sprache == 'fr':
        text = re.sub(r'\b1(er|re)\b', lambda m: 'premier' if m.group(1) == 'er' else 'première', text)
        text = re.sub(r'\b(\d{1,4})(?:e|ème)\b', lambda m: _num2words(int(m.group(1)), lang='fr', to='ordinal'), text)
    if sprache == 'en':
        text = re.sub(r'\b(\d{1,4})(st|nd|rd|th)\b', lambda m: _num2words(int(m.group(1)), lang='en', to='ordinal'), text)
        monate = '|'.join(MONATE['en'])
        text = re.sub(rf'\b(?:on\s+)?(\d{{1,2}})\s+(and|or|to)\s+(\d{{1,2}})\s+({monate})\b',  # „1 and 2 January“
                      lambda m: f'{"on " if m.group(0).lower().startswith("on") else ""}the '
                                f'{_num2words(int(m.group(1)), lang="en", to="ordinal")} {m.group(2)} '
                                f'{_num2words(int(m.group(3)), lang="en", to="ordinal")} of {m.group(4)}', text)
        text = re.sub(rf'\b(?:on\s+)?(\d{{1,2}})\s+({monate})\b',
                      lambda m: f'{"on " if m.group(0).lower().startswith("on") else ""}the '
                                f'{_num2words(int(m.group(1)), lang="en", to="ordinal")} of {m.group(2)}', text)
    return text


# --- Französische Namen in der deutschen und englischen Stimme

_FR_ZU = {
    'de': [('ɑ̃', 'aŋ'), ('ɛ̃', 'ɛŋ'), ('ɔ̃', 'ɔŋ'), ('œ̃', 'œŋ'), ('ʁ', 'r'), ('ɥ', 'y'), ('-', ' ')],
    'en': [('ɑ̃', 'ɒŋ'), ('ɛ̃', 'aŋ'), ('ɔ̃', 'ɒŋ'), ('œ̃', 'aŋ'), ('ʁ', 'ɹ'), ('ɥ', 'w'), ('y', 'uː'), ('ø', 'ɜː'),
           ('œ', 'ɜː'), ('-', ' ')],
}
_FR_NAMEN: dict[str, dict[str, str]] = {}


def lade_franzoesische_namen(stimmen: Path) -> None:
    """Ermittelt mit der französischen Stimme die Lautung der Namen aus aussprache.json → 'franzoesisch'."""
    namen = AUSSPRACHE.get('franzoesisch', [])
    modell = stimmen / f'{STIMMEN["fr"][0]}.onnx'
    if not namen or not modell.exists() or _FR_NAMEN:
        return
    from piper import PiperVoice

    fr = PiperVoice.load(str(modell))
    for sprache, tabelle in _FR_ZU.items():
        ziel = _FR_NAMEN.setdefault(sprache, {})
        for name in namen:
            laute = ' '.join(''.join(satz) for satz in fr.phonemize(name)).strip()
            for alt, neu in tabelle:
                laute = laute.replace(alt, neu)
            ziel[name] = f'[[ {laute} ]]'


# --- Zahlen ausschreiben (die Stimme bekommt keine Ziffern)

_ZAHL = {
    'de': (re.compile(r'(?<![\w\[])(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(?![\w])'), '.', ' Komma '),
    'fr': (re.compile(r'(?<![\w\[])(\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+)(?:,(\d+))?(?![\w])'), ' \u00a0\u202f', ' virgule '),
    'en': (re.compile(r'(?<![\w\[])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?![\w])'), ',', ' point '),
}


_WEIBLICH_DE_WOERTER = {'person', 'frau', 'stunde', 'woche', 'minute', 'sekunde', 'million', 'milliarde', 'rupie',
                        'familie', 'schule', 'insel', 'stadt', 'partei', 'firma', 'tonne', 'nacht', 'klasse', 'runde'}
_WEIBLICH_FR = {'personne', 'femme', 'heure', 'semaine', 'minute', 'seconde', 'roupie', 'famille', 'école', 'île',
                'ville', 'fois', 'année', 'journée', 'tonne', 'nuit', 'victime', 'enquête'}


def _weiblich_de(wort: str) -> bool:
    w = wort.lower()
    return w in _WEIBLICH_DE_WOERTER or w.endswith(('ung', 'heit', 'keit', 'schaft', 'ion', 'tät', 'ie', 'in', 'ik'))


def zahlen_sprechen(text: str, sprache: str) -> str:
    from num2words import num2words

    if sprache == 'en':  # 7.15 pm → seven fifteen pm
        text = re.sub(r'\b(\d{1,2})[.:](\d{2})\s?(am|pm)\b',
                      lambda m: f'{num2words(int(m.group(1)), lang="en")} '
                                f'{"o\'clock" if m.group(2) == "00" else num2words(int(m.group(2)), lang="en")} {m.group(3)}',
                      text)
    muster, tausender, komma = _ZAHL[sprache]

    def ersetze(m: re.Match) -> str:
        ganz = int(re.sub(f'[{re.escape(tausender)}]', '', m.group(1)))
        nachkomma = m.group(2)
        if not nachkomma and len(m.group(1)) == 4 and 1100 <= ganz <= 2099:  # Jahreszahl (ohne Tausenderpunkt)
            if sprache == 'en':
                return num2words(ganz, lang='en', to='year')
            if sprache == 'de':  # „neunzehnhunderteinundsiebzig“, nicht „tausendneunhundert…“
                return num2words(ganz, lang='de', to='year')
        wort = num2words(ganz, lang=sprache)
        if sprache == 'de':  # „tausendzweihundert“ statt „eintausendzweihundert“
            wort = re.sub(r'^ein(tausend|hundert)', r'\1', wort)
        if nachkomma:
            return wort + komma + ' '.join(num2words(int(z), lang=sprache) for z in nachkomma)
        folgt = re.match(r'\s+([A-Za-zÀ-ÿ]+)', text[m.end():])
        if sprache == 'de' and ganz == 1 and folgt:
            return 'eine' if _weiblich_de(folgt.group(1)) else 'ein'
        if sprache == 'fr' and ganz == 1 and folgt:
            return 'une' if folgt.group(1).lower() in _WEIBLICH_FR else 'un'
        if sprache == 'en' and ganz == 1 and re.match(r'\s+[A-Za-z]', text[m.end():]):
            return 'one'
        return wort

    text = muster.sub(ersetze, text)
    if sprache == 'fr':  # „de une roupie“ → „d'une roupie“
        text = re.sub(r'\b([Dd])e (une?)\b', r"\1'\2", text)
    return text


_FUGE_SCHWELLE = 0.45
# Vorsilben sind keine Wortfugen: „Zurückhaltung“, „Aufnahme“, „Vorbereitung“ bleiben ganz.
_VORSILBEN = {'zurück', 'aus', 'auf', 'ab', 'an', 'ein', 'vor', 'nach', 'über', 'unter', 'durch', 'mit', 'bei',
              'gegen', 'um', 'weg', 'her', 'hin', 'fort', 'los', 'wieder', 'zusammen', 'voran', 'heraus', 'hinaus',
              'herein', 'hinein', 'vorbei', 'entgegen', 'miss', 'zer', 'ver', 'ent', 'emp'}


def wortfugen_trennen(text: str) -> str:
    """Trennt lange deutsche Zusammensetzungen an der Wortfuge („Sonderausschuss“ → „Sonder Ausschuss“),
    damit die Stimme die Teile nicht falsch zerlegt. Nur bei sicherer Trennung; Lautschrift bleibt unberührt."""
    try:
        from compound_split import char_split
    except ImportError:
        return text

    ausnahmen = set(AUSSPRACHE.get('de', {}).get('nicht_trennen', []))

    def trenne(m: re.Match) -> str:
        wort = m.group(0)
        if wort in ausnahmen:
            return wort
        wert, links, rechts = char_split.split_compound(wort)[0]
        schwelle = _FUGE_SCHWELLE if len(wort) >= 10 else 0.6  # kurze Wörter nur bei sicherer Trennung
        if wert < schwelle or len(links) < 3 or len(rechts) < 3 or links.lower() in _VORSILBEN:
            return wort
        # Endung „s“ (Fugen-s) bleibt beim linken Teil
        return f'{wort[:len(links)]} {wort[len(links):].capitalize()}' if wort.lower().startswith(links.lower()) else wort

    teile = re.split(r'(\[\[.*?\]\])', text)
    return ''.join(t if t.startswith('[[') else re.sub(r'(?<![\w-])[A-ZÄÖÜ][a-zäöüß]{6,}(?![\w-])', trenne, t)
                   for t in teile)


def aussprache(text: str, sprache: str) -> str:
    """Wendet das Aussprache-Verzeichnis an (nur für den Ton)."""
    regeln = AUSSPRACHE.get(sprache, {})
    text = daten_sprechen(text, sprache)
    for muster, ersatz in regeln.get('muster', []):
        text = re.sub(muster, ersatz, text)
    text = zahlen_sprechen(text, sprache)
    woerter = {**_FR_NAMEN.get(sprache, {}), **regeln.get('woerter', {})}
    for wort in sorted(woerter, key=len, reverse=True):
        text = re.sub(rf'(?<!\w){re.escape(wort)}(?![\w-])', lambda _m, w=wort: woerter[w], text)
        if sprache == 'de' and woerter[wort].startswith('[['):  # auch am Anfang von Zusammensetzungen: „Heroinhandel“
            text = re.sub(rf'(?<!\w){re.escape(wort)}(?=[a-zäöüß]{{3,}})', lambda _m, w=wort: woerter[w] + ' ', text)
    if sprache == 'de':
        text = wortfugen_trennen(text)
    wortweise = set(regeln.get('abkuerzungen_wortweise', []))

    def buchstabiere(m: re.Match) -> str:
        w = m.group(0)
        return w if w in wortweise else ' '.join(w)

    text = re.sub(r'(?<![\w\[])[A-Z]{2,5}(?![a-zäöüéèàç])', buchstabiere, text)
    return lautschrift_bereinigen(text)


def lautschrift_bereinigen(text: str) -> str:
    """Lautschrift-Blöcke so aufbereiten, wie die Stimmen trainiert wurden.

    - Zeichen wie „ç“ zerlegt (NFD: c + Cedille), wie espeak sie liefert; das zusammengesetzte Zeichen hat die
      Stimme nie gelernt, das klingt abgehackt („östlich“).
    - Ein Komma direkt nach dem Block wandert in den Block: Piper verwirft sonst Komma und Pause, und das Wortende
      verschmilzt mit dem nächsten Wort („Hintergründe, alle“ → „Hintergründalle“).
    """
    import unicodedata

    text = re.sub(r'\[\[(.*?)\]\]', lambda m: '[[' + unicodedata.normalize('NFD', m.group(1)) + ']]', text)
    return re.sub(r'\s*\]\],\s*', ', ]] ', text)


def sprechtext(text: str, sprache: str = 'de') -> str:
    """Bereinigt Text für die Sprachausgabe."""
    text = re.sub(r'https?://\S+', '', text)
    text = text.replace('«', '').replace('»', '').replace('„', '').replace('“', '').replace('"', '')
    text = text.replace(' – ', ', ').replace(' — ', ', ')
    text = re.sub(r'\s+', ' ', text)
    return aussprache(text.strip(), sprache)


class Sprecher:
    def __init__(self, modell: Path, sprache: str):
        self.sprache = sprache
        from piper import PiperVoice, SynthesisConfig  # erst hier: Bildtests brauchen kein Piper

        self.stimme = PiperVoice.load(str(modell))
        self.konfig = SynthesisConfig(length_scale=1.06)
        self.rate = self.stimme.config.sample_rate

    def sprich(self, text: str, ziel: Path, mindestens: float = 0.0) -> float:
        # Satz für Satz sprechen und Pausen selbst setzen: Endet ein Satz mit Lautschrift ([[ … ]]),
        # verliert Piper sonst den Satzpunkt und zieht zwei Sätze ohne Pause zusammen.
        saetze_ = [x for x in re.split(r'(?<=[.!?…:;])\s+', sprechtext(text, self.sprache)) if x.strip()]
        with wave.open(str(ziel), 'wb') as datei:
            datei.setnchannels(1)
            datei.setsampwidth(2)
            datei.setframerate(self.rate)
            for i, satz in enumerate(saetze_):
                for stueck in self.stimme.synthesize(satz, syn_config=self.konfig):
                    datei.writeframes(stueck.audio_int16_bytes)
                pause = SATZ_PAUSE_S if satz.rstrip()[-1:] in '.!?…' else KOMMA_PAUSE_S
                if i < len(saetze_) - 1:
                    datei.writeframes(b'\x00\x00' * int(self.rate * pause))
            # Stille am Ende des Abschnitts
            datei.writeframes(b'\x00\x00' * int(self.rate * PAUSE_S))
        with wave.open(str(ziel), 'rb') as datei:
            dauer = datei.getnframes() / datei.getframerate()
        if dauer < mindestens:  # z. B. Startfolie: lange genug zum Lesen der Themen
            with wave.open(str(ziel), 'rb') as datei:
                params, frames = datei.getparams(), datei.readframes(datei.getnframes())
            with wave.open(str(ziel), 'wb') as datei:
                datei.setparams(params)
                datei.writeframes(frames + b'\x00\x00' * int(self.rate * (mindestens - dauer)))
            dauer = mindestens
        return dauer


# ----------------------------------------------------------------- Bilder

def schrift(name: str, groesse: int, gewicht: int | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(SCHRIFTEN / name), groesse)
    if gewicht is not None:
        achsen = f.get_variation_axes()
        werte = []
        for achse in achsen:
            n = achse['name'].decode() if isinstance(achse['name'], bytes) else achse['name']
            if n == 'Weight':
                werte.append(gewicht)
            elif n.lower().startswith('optical'):
                werte.append(min(achse['maximum'], max(achse['minimum'], groesse * 0.75)))
            else:
                werte.append(achse['default'])
        f.set_variation_by_axes(werte)
    return f


def titel_schrift(g: int) -> ImageFont.FreeTypeFont:
    return schrift('BricolageGrotesque.ttf', g, 760)


def text_schrift(g: int) -> ImageFont.FreeTypeFont:
    return schrift('SourceSerif4.ttf', g, 400)


def mono(g: int, medium: bool = False) -> ImageFont.FreeTypeFont:
    return schrift('IBMPlexMono-Medium.ttf' if medium else 'IBMPlexMono-Regular.ttf', g)


def umbrechen(zeichnung: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, breite: int) -> list[str]:
    zeilen: list[str] = []
    for absatz in text.split('\n'):
        woerter = absatz.split()
        if not woerter:
            zeilen.append('')
            continue
        zeile = woerter[0]
        for wort in woerter[1:]:
            probe = f'{zeile} {wort}'
            if zeichnung.textlength(probe, font=f) <= breite:
                zeile = probe
            else:
                zeilen.append(zeile)
                zeile = wort
        zeilen.append(zeile)
    return zeilen


def gesperrt(zeichnung: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, f, farbe: str, abstand: float = 0.12,
             rechts: bool = False) -> None:
    """Mono-Text in Großbuchstaben mit Laufweite (wie auf der Website)."""
    text = text.upper()
    zusatz = f.size * abstand
    breite = sum(zeichnung.textlength(z, font=f) + zusatz for z in text) - zusatz
    x, y = xy
    if rechts:
        x -= breite
    for z in text:
        zeichnung.text((x, y), z, font=f, fill=farbe)
        x += zeichnung.textlength(z, font=f) + zusatz


_logo_cache: dict[int, Image.Image] = {}


def logo(groesse: int) -> Image.Image:
    if groesse not in _logo_cache:
        _logo_cache[groesse] = Image.open(LOGO).convert('RGBA').resize((groesse, groesse), Image.LANCZOS)
    return _logo_cache[groesse]


# Entwurf A „Abendnachrichten“: dunkelblauer Grund, weißes Senderlogo, Bauchbinde, Quellenleiste
NAVY = (13, 32, 62)
NAVY_HELL = (20, 52, 96)
NAVY_TIEF = (8, 18, 36)
LEISTE = (6, 14, 28)
WEISS = (255, 255, 255)
HELLBLAU = (196, 210, 230)
MINT = (53, 201, 165)
ROT_TV = (210, 46, 58)
SCHWARZ = (20, 24, 31)
LOGO_WEISS = HIER / 'logo-weiss.png'
_weiss_cache: dict[tuple[int, float], Image.Image] = {}


def logo_weiss(groesse: int, deckkraft: float = 1.0) -> Image.Image:
    schluessel = (groesse, deckkraft)
    if schluessel not in _weiss_cache:
        bild = Image.open(LOGO_WEISS).convert('RGBA').resize((groesse, groesse), Image.LANCZOS)
        if deckkraft < 1:
            bild.putalpha(bild.split()[3].point(lambda v: int(v * deckkraft)))
        _weiss_cache[schluessel] = bild
    return _weiss_cache[schluessel]


def verlauf(oben: tuple, unten: tuple) -> Image.Image:
    bild = Image.new('RGB', (BREITE, HOEHE), oben)
    z = ImageDraw.Draw(bild)
    for y in range(HOEHE):
        t = y / HOEHE
        z.line([0, y, BREITE, y], fill=tuple(round(oben[i] + (unten[i] - oben[i]) * t) for i in range(3)))
    return bild


def flaggenlinie(z: ImageDraw.ImageDraw, y: int, hoehe: int) -> None:
    b = BREITE / 4
    for i, farbe in enumerate(FLAGGE):
        z.rectangle([round(i * b), y, round((i + 1) * b), y + hoehe], fill=farbe)


def marke(z: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, hinter, vorder) -> int:
    f = mono(24, True)
    x, y = xy
    breite = z.textlength(text, font=f)
    z.rectangle([x, y, x + breite + 36, y + 44], fill=hinter)
    z.text((x + 18, y + 8), text, font=f, fill=vorder)
    return round(x + breite + 36)


def senderkopf(bild: Image.Image, z: ImageDraw.ImageDraw, sprache: str, tag: dt.date, seite: str | None) -> None:
    bild.paste(logo_weiss(92), (70, 50), logo_weiss(92))
    z.text((180, 60), 'Gazet Morisyen', font=titel_schrift(34), fill=WEISS)
    gesperrt(z, (182, 106), tx(sprache)['sendung'], mono(18, True), HELLBLAU, 0.1)
    gesperrt(z, (BREITE - 70, 64), datum_anzeige(tag, sprache), mono(22, True), HELLBLAU, 0.06, rechts=True)
    if seite:
        gesperrt(z, (BREITE - 70, 100), seite, mono(22, True), HELLBLAU, 0.06, rechts=True)


def bild_intro(sprache: str, tag: dt.date, ziel: Path) -> None:
    bild = verlauf(NAVY, NAVY_TIEF)
    bild.paste(logo_weiss(1100, 0.05), (BREITE - 900, -60), logo_weiss(1100, 0.05))
    z = ImageDraw.Draw(bild)
    flaggenlinie(z, HOEHE - 10, 10)
    g = 380
    bild.paste(logo_weiss(g), ((BREITE - g) // 2, 200), logo_weiss(g))
    f = titel_schrift(72)
    text = 'Gazet Morisyen'
    z.text(((BREITE - z.textlength(text, font=f)) / 2, 612), text, font=f, fill=WEISS)
    unter = f'{tx(sprache)["sendung"]}  ·  {datum_kurz(tag, sprache)}'
    f2 = mono(28, True)
    abstand = 28 * 0.1
    breite = sum(z.textlength(c, font=f2) + abstand for c in unter.upper()) - abstand
    gesperrt(z, (round((BREITE - breite) / 2), 714), unter, f2, HELLBLAU, 0.1)
    bild.save(ziel)


# ----------------------------------------------------------------- Insel-Piktogramm

ZEITUNG_DATEN = HIER.parent / 'lib' / 'zeitung'
_INSELN = json.loads((ZEITUNG_DATEN / 'inseln.json').read_text(encoding='utf-8'))['inseln']
_ORTE = json.loads((ZEITUNG_DATEN / 'orte.json').read_text(encoding='utf-8'))
INSEL_NAME = {
    'de': {'mauritius': 'Mauritius', 'rodrigues': 'Rodrigues', 'reunion': 'La Réunion'},
    'fr': {'mauritius': 'Maurice', 'rodrigues': 'Rodrigues', 'reunion': 'La Réunion'},
    'en': {'mauritius': 'Mauritius', 'rodrigues': 'Rodrigues', 'reunion': 'Réunion'},
}


@dataclass
class Kartenort:
    insel: str
    lat: float | None
    lon: float | None
    name: str | None


def kartenort(b: Beitrag) -> Kartenort | None:
    """Ort des Themas für die Karte: aus thema.ort (Ortsliste) oder thema.koordinaten {insel, lat, lon}."""
    k = b.thema.get('koordinaten')
    if isinstance(k, dict) and k.get('insel') in _INSELN and k.get('lat') is not None:
        return Kartenort(k['insel'], float(k['lat']), float(k['lon']), b.thema.get('ort'))
    ort = (b.thema.get('ort') or '').strip()
    if not ort:
        return None
    if ort in _ORTE['orte']:
        insel, lat, lon = _ORTE['orte'][ort]
        return Kartenort(insel, lat, lon, ort)
    if ort in _ORTE['inseln']:
        return Kartenort(_ORTE['inseln'][ort], None, None, None)
    return None


def _chaikin(pts: list[tuple[float, float]], runden: int) -> list[tuple[float, float]]:
    for _ in range(runden):
        neu = []
        for i, a in enumerate(pts):
            b = pts[(i + 1) % len(pts)]
            neu += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = neu
    return pts


def piktogramm(ort: Kartenort, sprache: str, breite: int = 460, hoehe: int = 400) -> Image.Image:
    """Insel-Umriss (hell, geglättet) mit roter Nadel am Ort und Ortsname darunter."""
    ring = [tuple(c) for c in _INSELN[ort.insel]['umriss']]
    xs, ys = [c[0] for c in ring], [c[1] for c in ring]
    k = math.cos(math.radians(sum(ys) / len(ys)))
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    rand = 40
    m = min((breite - 2 * rand) / ((maxx - minx) * k), (hoehe - 2 * rand - 50) / (maxy - miny))
    ox = (breite - (maxx - minx) * k * m) / 2
    oy = (hoehe - 50 - (maxy - miny) * m) / 2

    def punkt(x: float, y: float) -> tuple[float, float]:
        return ox + (x - minx) * k * m, oy + (maxy - y) * m

    f = 3  # dreifach zeichnen, dann verkleinern (glatte Kanten)
    gross = Image.new('RGBA', (breite * f, hoehe * f), (0, 0, 0, 0))
    z = ImageDraw.Draw(gross)
    pts = [(x * f, y * f) for x, y in _chaikin([punkt(x, y) for x, y in ring], 3)]
    z.polygon(pts, fill=(255, 255, 255, 40))
    z.line(pts + [pts[0]], fill=(255, 255, 255, 235), width=3 * f, joint='curve')
    if ort.lat is not None:
        px, py = (v * f for v in punkt(ort.lon, ort.lat))
        r = 18 * f
        z.ellipse([px - 7 * f, py - 3 * f, px + 7 * f, py + 3 * f], fill=(0, 0, 0, 90))
        z.polygon([(px, py), (px - r * 0.75, py - r * 1.6), (px + r * 0.75, py - r * 1.6)], fill=ROT_TV)
        z.ellipse([px - r, py - r * 2.6, px + r, py - r * 0.6], fill=ROT_TV)
        z.ellipse([px - 7 * f, py - r * 1.6 - 7 * f, px + 7 * f, py - r * 1.6 + 7 * f], fill=WEISS)
    bild = gross.resize((breite, hoehe), Image.LANCZOS)
    z = ImageDraw.Draw(bild)
    insel = INSEL_NAME[sprache][ort.insel]
    text = f'{ort.name} · {insel}' if ort.name and ort.name != insel else insel
    fm = mono(22, True)
    abstand = 22 * 0.08
    tb = sum(z.textlength(c, font=fm) + abstand for c in text.upper()) - abstand
    gesperrt(z, (round((breite - tb) / 2), hoehe - 36), text, fm, HELLBLAU, 0.08)
    return bild


# ----------------------------------------------------------------- Diagramm (Balken)

def _text_i18n(wert, sprache: str) -> str:
    if isinstance(wert, dict):
        return str(wert.get(sprache) or wert.get('de') or '')
    return str(wert or '')


def zahl_text(wert: float, einheit: str, sprache: str) -> str:
    """55.2 → de „55,2 %“, fr « 55,2 % », en "55.2%"; Tausender: de 1.200, fr 1 200, en 1,200."""
    stellen = 1 if wert % 1 else 0
    text = f'{wert:,.{stellen}f}'
    if sprache == 'de':
        text = text.replace(',', '§').replace('.', ',').replace('§', '.')
    elif sprache == 'fr':
        text = text.replace(',', '\u202f').replace('.', ',')
    if not einheit:
        return text
    return f'{text}{einheit}' if (sprache == 'en' and einheit == '%') else f'{text}\u00a0{einheit}'


def grafik_daten(b: Beitrag) -> dict | None:
    """Gültiges Balkendiagramm aus update.grafik (geschrieben vom Redaktions-Agenten), sonst None."""
    g = b.update.get('grafik')
    if not isinstance(g, dict) or g.get('art', 'balken') != 'balken':
        return None
    werte = [w for w in g.get('werte', []) if isinstance(w, dict) and isinstance(w.get('wert'), (int, float))
             and w['wert'] >= 0]
    return g if 2 <= len(werte) <= 5 and len(werte) == len(g.get('werte', [])) else None


def diagramm(g: dict, sprache: str, breite: int = 520, hoehe: int = 450) -> Image.Image:
    img = Image.new('RGBA', (breite, hoehe), (0, 0, 0, 0))
    z = ImageDraw.Draw(img)
    einheit = _text_i18n(g.get('einheit', ''), sprache)
    werte = g['werte']
    groesst = max(w['wert'] for w in werte)
    skala = float(g.get('max') or (100 if einheit == '%' and groesst <= 100 else groesst))
    y = 0
    titel = _text_i18n(g.get('titel'), sprache)
    if titel:
        gesperrt(z, (0, y), titel, mono(22, True), HELLBLAU, 0.08)
        y += 34
    kz = g.get('kennzahl')
    if isinstance(kz, dict) and kz.get('wert'):
        z.text((0, y), _text_i18n(kz['wert'], sprache), font=titel_schrift(100), fill=WEISS)
        y += 124
        unter = _text_i18n(kz.get('text'), sprache)
        if unter:
            z.text((0, y), unter, font=text_schrift(30), fill=HELLBLAU)
            y += 60
    platz = hoehe - y
    zeile = min(78, platz // len(werte))
    bh = max(14, min(26, zeile - 52))
    spur = breite - 120
    for w in werte:
        hervor = bool(w.get('hervor'))
        z.text((0, y), _text_i18n(w.get('label'), sprache).upper(), font=mono(21, True), fill=WEISS if hervor else HELLBLAU)
        yb = y + 30
        z.rounded_rectangle([0, yb, spur, yb + bh], radius=4, fill=(255, 255, 255, 22))
        laenge = max(8, round(spur * min(w['wert'], skala) / skala))
        z.rounded_rectangle([0, yb, laenge, yb + bh], radius=4, fill=MINT if hervor else (150, 170, 200, 255))
        z.text((spur + 14, yb + bh / 2 - 20), zahl_text(w['wert'], einheit, sprache), font=titel_schrift(30),
               fill=WEISS if hervor else HELLBLAU)
        y += zeile
    return img


def kuerze_auf(z: ImageDraw.ImageDraw, text: str, f, breite: float) -> str:
    """Text wortweise kürzen (mit „…“), bis er in die Breite passt; endet sicher auch bei einem einzelnen langen Wort."""
    if z.textlength(text, font=f) <= breite:
        return text
    worte = text.split()
    while len(worte) > 1:
        worte.pop()
        probe = ' '.join(worte).rstrip(' ,:;–-') + ' …'
        if z.textlength(probe, font=f) <= breite:
            return probe
    wort = worte[0] if worte else ''
    while wort and z.textlength(wort + '…', font=f) > breite:
        wort = wort[:-1]
    return wort + '…'


def bild_beitrag(sprache: str, tag: dt.date, b: Beitrag, nummer: int, anzahl: int, ziel: Path) -> None:
    bild = verlauf(NAVY_HELL, NAVY)
    bild.paste(logo_weiss(900, 0.06), (BREITE - 760, 40), logo_weiss(900, 0.06))
    grafik = grafik_daten(b)
    ort = None if grafik else kartenort(b)  # Diagramm hat Vorrang vor der Karte
    rechts = diagramm(grafik, sprache) if grafik else piktogramm(ort, sprache) if ort else None
    if rechts:
        bild.paste(rechts, (BREITE - 70 - rechts.width, 200 if ort else 195), rechts)
    z = ImageDraw.Draw(bild)
    senderkopf(bild, z, sprache, tag, f'{nummer} / {anzahl}')
    textbreite = 1180 if ort else 1080 if grafik else 1250

    # Bauchbinde mit Schlagzeile (unten)
    titel = feld(b.update, 'titel', sprache)
    innen = BREITE - 140 - 50 - 50
    for g in (72, 66, 60, 54):
        ft = titel_schrift(g)
        zeilen = umbrechen(z, titel, ft, innen)
        if len(zeilen) <= 2:
            break
    zeilen = zeilen[:2]
    zh = round(ft.size * 1.12)
    binde_h = 44 + len(zeilen) * zh
    binde_y = HOEHE - 80 - 50 - binde_h
    z.rectangle([70, binde_y, BREITE - 70, binde_y + binde_h], fill=WEISS)
    z.rectangle([70, binde_y, 84, binde_y + binde_h], fill=ROT_TV)
    y = binde_y + 18
    for zeile in zeilen:
        z.text((120, y), zeile, font=ft, fill=NAVY)
        y += zh
    x = 70
    if b.top:
        x = marke(z, (x, binde_y - 44), tx(sprache)['top'].upper(), ROT_TV, WEISS)
    rubrik = RUBRIKEN[sprache].get(b.thema.get('rubrik', ''), '')
    if b.thema.get('ort'):
        rubrik += f' · {b.thema["ort"]}'
    marke(z, (x, binde_y - 44), rubrik.upper(), SCHWARZ if b.top else ROT_TV, WEISS)

    # Kernpunkte (gekürzte Fassung) und Rückblick, oberhalb der Bauchbinde
    oben, unten = 230, binde_y - 44 - 40
    zuvor_h = 0
    if b.vorher:
        zuvor_h = 60
    punkte = stichpunkte(b, sprache)
    if punkte:
        platz = unten - oben - zuvor_h
        for g in (48, 44, 40, 36):
            fp = text_schrift(g)
            pzh = round(g * 1.3)
            luecke = round(g * 0.5)
            bloecke = [umbrechen(z, p, fp, textbreite) for p in punkte]
            hoehe = sum(len(bl) * pzh for bl in bloecke) + luecke * (len(bloecke) - 1)
            if hoehe <= platz:
                break
        y = oben
        for bl in bloecke:
            if y + len(bl) * pzh > unten - zuvor_h:
                break
            q = round(g * 0.3)
            my = y + round(pzh * 0.55)
            z.rectangle([110, my - q // 2, 110 + q, my + q // 2], fill=MINT)
            for zeile in bl:
                z.text((160, y), zeile, font=fp, fill=WEISS)
                y += pzh
            y += luecke
        zuvor_y = y + 6
    else:
        zuvor_y = unten - zuvor_h
    if b.vorher:
        tag_vorher = iso(b.vorher['zeit']).astimezone(MU).date()
        kopf = f'{tx(sprache)["zuvor"]} {tag_vorher.day:02d}.{tag_vorher.month:02d}.'.upper() + '  '
        fk, fv = mono(22, True), text_schrift(30)
        x0 = 160 if punkte else 110
        z.text((x0, zuvor_y + 6), kopf, font=fk, fill=MINT)
        rest = feld(b.vorher, 'titel', sprache)
        breite = textbreite + 160 - x0 - z.textlength(kopf, font=fk)
        rest = kuerze_auf(z, rest, fv, breite)
        z.text((x0 + z.textlength(kopf, font=fk), zuvor_y), rest, font=fv, fill=HELLBLAU)

    # Quellenleiste
    z.rectangle([0, HOEHE - 80, BREITE, HOEHE], fill=LEISTE)
    flaggenlinie(z, HOEHE - 80, 4)
    quellen = [q.get('name', '') for q in b.update.get('quellen', []) if q.get('name')]
    if quellen:
        wort = tx(sprache)['quellen' if len(quellen) > 1 else 'quelle']
        z.text((70, HOEHE - 56), f'{wort}: ' + ' · '.join(dict.fromkeys(quellen)), font=mono(24), fill=HELLBLAU)
    f = mono(24, True)
    z.text((BREITE - 70 - z.textlength('gazet.morisyen.de', font=f), HOEHE - 56), 'gazet.morisyen.de', font=f, fill=MINT)
    bild.save(ziel)


def bild_kurz(sprache: str, tag: dt.date, meldungen: list[Kurzmeldung], ziel: Path) -> None:
    """Folie „Kurz notiert“: weitere Themen der Woche als Schlagzeilen mit Rubrik."""
    bild = verlauf(NAVY_HELL, NAVY)
    bild.paste(logo_weiss(900, 0.06), (BREITE - 760, 40), logo_weiss(900, 0.06))
    z = ImageDraw.Draw(bild)
    senderkopf(bild, z, sprache, tag, None)
    ft = titel_schrift(64)
    z.text((70, 170), tx(sprache)['kurz'], font=ft, fill=WEISS)
    z.rectangle([70, 262, 70 + 120, 270], fill=ROT_TV)
    oben, unten = 310, HOEHE - 80 - 40
    zeilen = [(RUBRIKEN[sprache].get(k.thema.get('rubrik', ''), '').upper(), feld(k.update, 'titel', sprache))
              for k in meldungen]
    for g in (42, 38, 34, 30):
        fr, fz = mono(round(g * 0.52), True), text_schrift(g)
        zh = round(g * 1.25)
        bloecke = [umbrechen(z, titel, fz, BREITE - 140 - 330)[:2] for _, titel in zeilen]
        hoehe = sum(len(bl) * zh for bl in bloecke) + round(g * 0.7) * (len(bloecke) - 1)
        if hoehe <= unten - oben:
            break
    y = oben
    for (rubrik, _), bl in zip(zeilen, bloecke):
        gesperrt(z, (70, y + round(g * 0.3)), rubrik, fr, MINT, 0.08)
        for zeile in bl:
            z.text((400, y), zeile, font=fz, fill=WEISS)
            y += zh
        y += round(g * 0.7)
    z.rectangle([0, HOEHE - 80, BREITE, HOEHE], fill=LEISTE)
    flaggenlinie(z, HOEHE - 80, 4)
    f = mono(24, True)
    z.text((BREITE - 70 - z.textlength('gazet.morisyen.de', font=f), HOEHE - 56), 'gazet.morisyen.de', font=f, fill=MINT)
    bild.save(ziel)


def wettersymbol(z: ImageDraw.ImageDraw, mx: int, my: int, art: str, g: int = 150) -> None:
    """Einfache Wettersymbole: Sonne, Wolke, Regen, Gewitter, Nebel."""
    gelb, wolke, tropfen = (245, 200, 74), (235, 241, 248), (120, 180, 255)
    r = g // 2

    def sonne(cx, cy, rr):
        for i in range(8):
            w = i * math.pi / 4
            z.line([cx + math.cos(w) * rr * 1.35, cy + math.sin(w) * rr * 1.35,
                    cx + math.cos(w) * rr * 1.75, cy + math.sin(w) * rr * 1.75], fill=gelb, width=max(4, rr // 6))
        z.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=gelb)

    def wolke_(cx, cy, s, farbe=wolke):
        z.ellipse([cx - s * 1.0, cy - s * 0.35, cx - s * 0.1, cy + s * 0.45], fill=farbe)
        z.ellipse([cx - s * 0.55, cy - s * 0.75, cx + s * 0.45, cy + s * 0.35], fill=farbe)
        z.ellipse([cx + s * 0.05, cy - s * 0.45, cx + s * 0.95, cy + s * 0.45], fill=farbe)
        z.rectangle([cx - s * 0.55, cy, cx + s * 0.5, cy + s * 0.45], fill=farbe)

    if art == 'klar':
        sonne(mx, my, round(r * 0.55))
    elif art in ('heiter', 'wolkig'):
        sonne(mx - r * 0.3, my - r * 0.3, round(r * (0.45 if art == 'heiter' else 0.4)))
        wolke_(mx + r * 0.15, my + r * 0.2, r * (0.6 if art == 'heiter' else 0.8))
    elif art in ('bedeckt', 'nebel'):
        wolke_(mx, my - r * 0.1, r * 0.9, (205, 214, 226))
        if art == 'nebel':
            for i in range(3):
                y = my + r * 0.5 + i * r * 0.22
                z.line([mx - r * 0.8, y, mx + r * 0.8, y], fill=(205, 214, 226), width=max(4, r // 10))
    else:
        wolke_(mx, my - r * 0.25, r * 0.85, (205, 214, 226))
        if art == 'gewitter':
            z.polygon([(mx, my + r * 0.2), (mx - r * 0.25, my + r * 0.65), (mx - r * 0.02, my + r * 0.65),
                       (mx - r * 0.15, my + r), (mx + r * 0.3, my + r * 0.45), (mx + r * 0.05, my + r * 0.45),
                       (mx + r * 0.2, my + r * 0.2)], fill=gelb)
        else:
            anzahl = 3 if art == 'regen' else 2
            for i in range(anzahl):
                x = mx + (i - (anzahl - 1) / 2) * r * 0.45
                z.line([x, my + r * 0.4, x - r * 0.12, my + r * 0.8], fill=tropfen, width=max(5, r // 9))


def bild_wetter(sprache: str, tag: dt.date, wetter: list, morgen: bool, ziel: Path) -> None:
    bild = verlauf(NAVY_HELL, NAVY)
    bild.paste(logo_weiss(900, 0.06), (BREITE - 760, 40), logo_weiss(900, 0.06))
    z = ImageDraw.Draw(bild)
    senderkopf(bild, z, sprache, tag, None)
    t = tx(sprache)
    marke(z, (70, 190), t['wetter'][1 if morgen else 0].upper(), ROT_TV, WEISS)
    spalten, abstand = 3, 40
    breite = (BREITE - 140 - abstand * (spalten - 1)) // spalten
    oben, unten = 270, HOEHE - 80 - 60
    for i, w in enumerate(wetter):
        x = 70 + i * (breite + abstand)
        karte = Image.new('RGBA', (breite, unten - oben), (255, 255, 255, 22))
        bild.paste(karte, (x, oben), karte)
        z.rectangle([x, oben, x + breite, oben + 8], fill=FLAGGE[i % 4] if i < 3 else MINT)
        name = wetterdienst.NAMEN[sprache][w.ort]
        fn = titel_schrift(56)
        z.text((x + (breite - z.textlength(name, font=fn)) / 2, oben + 40), name, font=fn, fill=WEISS)
        wettersymbol(z, x + breite // 2, oben + 250, w.art, 170)
        art = wetterdienst.ART_TEXT[sprache][w.art]
        fa = text_schrift(40)
        z.text((x + (breite - z.textlength(art, font=fa)) / 2, oben + 380), art, font=fa, fill=HELLBLAU)
        temp = f'{w.tmin}° / {w.tmax}°'
        ft = titel_schrift(84)
        z.text((x + (breite - z.textlength(temp, font=ft)) / 2, oben + 440), temp, font=ft, fill=WEISS)
        info = f'{t["regen"]} {str(w.regen_mm).replace(".", ",") if sprache != "en" else w.regen_mm} mm  ·  Wind {w.wind_kmh} km/h'
        fi = mono(24, True)
        z.text((x + (breite - z.textlength(info, font=fi)) / 2, oben + 560), info, font=fi, fill=HELLBLAU)
    z.rectangle([0, HOEHE - 80, BREITE, HOEHE], fill=LEISTE)
    flaggenlinie(z, HOEHE - 80, 4)
    z.text((70, HOEHE - 56), t['wetterquelle'], font=mono(24), fill=HELLBLAU)
    f = mono(24, True)
    z.text((BREITE - 70 - z.textlength('gazet.morisyen.de', font=f), HOEHE - 56), 'gazet.morisyen.de', font=f, fill=MINT)
    bild.save(ziel)


def bild_outro(sprache: str, tag: dt.date, ziel: Path) -> None:
    bild = verlauf(NAVY, NAVY_TIEF)
    bild.paste(logo_weiss(1100, 0.05), (BREITE - 900, -60), logo_weiss(1100, 0.05))
    z = ImageDraw.Draw(bild)
    flaggenlinie(z, HOEHE - 10, 10)
    g = 300
    bild.paste(logo_weiss(g), ((BREITE - g) // 2, 150), logo_weiss(g))
    f = titel_schrift(92)
    text = 'gazet.morisyen.de'
    z.text(((BREITE - z.textlength(text, font=f)) / 2, 520), text, font=f, fill=WEISS)
    f2 = mono(30, True)
    for i, zeile in enumerate([tx(sprache)['mehr'], tx(sprache)['newsletter']]):
        z.text(((BREITE - z.textlength(zeile, font=f2)) / 2, 680 + i * 58), zeile, font=f2, fill=HELLBLAU if i else MINT)
    bild.save(ziel)


def bild_vorschau(sprache: str, tag: dt.date, ziel: Path, topthema: str = '') -> None:
    """YouTube-Vorschaubild 1280×720 im Sendungsstil: Navy, Topthema groß links, darunter der Sendungstitel, Sprecher rechts."""
    w, h = 1280, 720
    bild = verlauf(NAVY, NAVY_TIEF).resize((w, h))
    sprecher = CLIPS / f'{sprache}-sprecher.jpg'
    if sprecher.exists():
        foto = Image.open(sprecher).convert('RGB')
        fh = h
        fw = round(foto.width * fh / foto.height)
        foto = foto.resize((fw, fh), Image.LANCZOS)
        # rechte Hälfte des Fotos (Person steht mittig) an den rechten Rand, nach links weich in Navy übergehen
        ausschnitt = foto.crop(((fw - 760) // 2, 0, (fw - 760) // 2 + 760, fh))
        maske = Image.new('L', (760, fh), 255)
        mz = ImageDraw.Draw(maske)
        for x in range(260):
            mz.line([x, 0, x, fh], fill=round(255 * (x / 260) ** 1.6))
        bild.paste(ausschnitt, (w - 760, 0), maske)
    else:
        bild.paste(logo_weiss(700, 0.08), (w - 600, -40), logo_weiss(700, 0.08))
    z = ImageDraw.Draw(bild)
    links = 64
    # Absender: kleines Logo + Name
    bild.paste(logo_weiss(84), (links, 58), logo_weiss(84))
    z.text((links + 100, 78), 'Gazet Morisyen', font=titel_schrift(40), fill=WEISS)
    # Topthema groß (Schrift schrumpft, bis es in höchstens vier Zeilen passt), darunter kleiner der Sendungstitel
    titel = (topthema or tx(sprache)['sendung']).strip()
    for groesse in (88, 80, 72, 66, 60, 54):
        f = titel_schrift(groesse)
        zeilen, zeile = [], ''
        for wort in titel.split():
            probe = f'{zeile} {wort}'.strip()
            if z.textlength(probe, font=f) > 640 and zeile:
                zeilen.append(zeile)
                zeile = wort
            else:
                zeile = probe
        zeilen.append(zeile)
        if len(zeilen) <= 4 and all(z.textlength(zl, font=f) <= 660 for zl in zeilen):
            break
    if len(zeilen) > 4:  # auch in kleinster Schrift zu lang: nach vier Zeilen mit Auslassungszeichen kürzen
        zeilen = zeilen[:4]
        while z.textlength(zeilen[3] + ' …', font=f) > 640 and ' ' in zeilen[3]:
            zeilen[3] = zeilen[3].rsplit(' ', 1)[0]
        zeilen[3] = zeilen[3].rstrip(',;:–-') + ' …'
    abstand = round(groesse * 1.1)
    unter = tx(sprache)['sendung'] if topthema else ''
    hoehe = len(zeilen) * abstand + (70 if unter else 0) + 60
    y = max(170, 170 + (h - 70 - 170 - hoehe) // 2)
    z.rectangle([links, y + 8, links + 12, y + len(zeilen) * abstand - 14], fill=ROT_TV)
    for i, zl in enumerate(zeilen):
        z.text((links + 36, y + i * abstand), zl, font=f, fill=WEISS)
    y += len(zeilen) * abstand + 14
    if unter:
        z.text((links + 38, y), unter, font=titel_schrift(46), fill=HELLBLAU)
        y += 70
    # Datum dezent darunter
    datum = datum_kurz(tag, sprache)
    if FORMAT == 'woche':
        datum = f"{tx(sprache)['kw'].format(kw=tag.isocalendar().week)} · {datum}"
    gesperrt(z, (links + 38, y + 8), datum, mono(28, True), HELLBLAU, 0.12)
    # Flaggenlinie unten
    for i, farbe in enumerate(FLAGGE):
        z.rectangle([round(i * w / 4), h - 14, round((i + 1) * w / 4), h], fill=farbe)
    bild.save(ziel)


# ----------------------------------------------------------------- Video

def ffmpeg(*args: str) -> None:
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *args], check=True)


def abschnitt_video(bild: Path, ton: Path, ziel: Path) -> None:
    ffmpeg('-loop', '1', '-framerate', '25', '-i', str(bild), '-i', str(ton),
           '-c:v', 'libx264', '-tune', 'stillimage', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-r', '25', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2', '-shortest', '-movflags', '+faststart',
           str(ziel))


# ----------------------------------------------------------------- Moderations-Clips (Begrüßung/Abschied)

CLIPS = HIER / 'clips'


def clip_fuer(sprache: str, art: str) -> Path | None:
    """Wiederverwendbarer Moderations-Clip, z. B. clips/de-begruessung.mp4; fehlt er, bleibt es bei der Folie."""
    for endung in ('mp4', 'mov', 'webm'):
        pfad = CLIPS / f'{sprache}-{art}.{endung}'
        if pfad.exists():
            return pfad
    return None


def hat_ton(pfad: Path) -> bool:
    aus = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index',
                          '-of', 'csv=p=0', str(pfad)], capture_output=True, text=True, check=True)
    return bool(aus.stdout.strip())


def dauer_von(pfad: Path) -> float:
    aus = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(pfad)],
                         capture_output=True, text=True, check=True)
    return float(aus.stdout.strip())


def bild_bauchbinde(sprache: str, tag: dt.date, art: str, ziel: Path) -> None:
    """Transparente Einblendung über dem Clip: Sendung/Datum bzw. Adresse unten links, KI-Hinweis oben rechts."""
    bild = Image.new('RGBA', (BREITE, HOEHE), (0, 0, 0, 0))
    z = ImageDraw.Draw(bild)
    if art == 'begruessung':
        oben, unten = 'Gazet Morisyen', f'{tx(sprache)["sendung"]}  ·  {datum_kurz(tag, sprache)}'
    else:
        oben, unten = 'gazet.morisyen.de', tx(sprache)['newsletter']
    f1, f2 = titel_schrift(46), mono(24, True)
    breite = max(z.textlength(oben, font=f1), z.textlength(unten.upper(), font=f2) + len(unten) * 24 * 0.1) + 90
    x, y = 80, HOEHE - 230
    z.rectangle((x, y, x + breite, y + 140), fill=NAVY + (235,))
    z.rectangle((x, y, x + 10, y + 140), fill=ROT_TV + (255,))
    z.text((x + 40, y + 22), oben, font=f1, fill=WEISS)
    gesperrt(z, (x + 40, y + 90), unten, f2, HELLBLAU, 0.1)
    marke = tx(sprache)['ki_marke'].upper()
    f3 = mono(20, True)
    b = z.textlength(marke, font=f3) * 1.12 + 36
    z.rounded_rectangle((BREITE - 60 - b, 50, BREITE - 60, 92), radius=8, fill=(0, 0, 0, 150))
    gesperrt(z, (round(BREITE - 60 - b + 18), 60), marke, f3, WEISS, 0.12)
    bild.save(ziel)


def clip_video(clip: Path, einblendung: Path, ton: Path | None, ziel: Path) -> float:
    """Clip auf 1920×1080/25 fps/AAC 48 kHz bringen (wie die Folien), Einblendung darüberlegen."""
    eingaben = ['-i', str(clip), '-loop', '1', '-i', str(einblendung)]
    ton_spur = '0:a:0'
    if ton is not None:
        eingaben += ['-i', str(ton)]
        ton_spur = '2:a:0'
    ffmpeg(*eingaben, '-filter_complex',
           f'[0:v]scale={BREITE}:{HOEHE}:force_original_aspect_ratio=increase,crop={BREITE}:{HOEHE},'
           'fps=25,format=yuv420p[v];[v][1:v]overlay=0:0:shortest=1,format=yuv420p[o]',
           '-map', '[o]', '-map', ton_spur,
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '25',
           '-video_track_timescale', '12800',
           '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2', '-shortest', '-movflags', '+faststart', str(ziel))
    return dauer_von(ziel)


# ----------------------------------------------------------------- Vorspann (Logo-Animation + Erkennungsmelodie)

def _weich(x: float) -> float:
    """Ease-out (kubisch), x in [0, 1]."""
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def vorspann_video(sprache: str, ziel: Path) -> float:
    """Ca. 3,5 s: Flaggenstreifen fliegen ein, werden zum Logo; Name und Sendung blenden ein. Ton: jingle.py."""
    import jingle

    arbeit = ziel.parent
    fertig = HIER / 'vorspann.wav'  # mit aufgenommenen Instrumenten, erzeugt von vorspann_musik.py
    if fertig.exists():
        ton = fertig
        dauer = dauer_von(ton)
    else:
        ton = arbeit / 'vorspann.wav'
        dauer = jingle.erzeuge_jingle(ton)
    fps = 25
    n = round(dauer * fps)
    grund = verlauf(NAVY, NAVY_TIEF)
    grund.paste(logo_weiss(1100, 0.05), (BREITE - 900, -60), logo_weiss(1100, 0.05))
    f_titel = titel_schrift(72)
    f_unter = mono(28, True)
    unter = tx(sprache)['sendung']
    proc = subprocess.Popen(
        ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
         '-s', f'{BREITE}x{HOEHE}', '-r', str(fps), '-i', '-', '-i', str(ton),
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(fps),
         '-video_track_timescale', '12800', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2',
         '-shortest', '-movflags', '+faststart', str(ziel)], stdin=subprocess.PIPE)
    logo_g = 380
    logo_y = 200
    mitte_y = logo_y + logo_g // 2
    for i in range(n):
        t = i / fps
        bild = grund.copy()
        z = ImageDraw.Draw(bild, 'RGBA')
        # 1) Flaggenstreifen fliegen von links ein (0–0,7 s) und ziehen sich zur Mitte zusammen (0,7–1,3 s)
        einflug = [_weich((t - 0.08 * k) / 0.55) for k in range(4)]
        zusammen = _weich((t - 0.75) / 0.55)
        if zusammen < 1:
            hoehe_streifen = 22
            gesamt = 4 * hoehe_streifen
            for k, farbe in enumerate(FLAGGE):
                if zusammen == 0:
                    x1 = -BREITE + einflug[k] * BREITE  # Streifen schiebt sich von links herein
                    x2 = x1 + BREITE
                else:
                    breite = BREITE * (1 - zusammen) + 40 * zusammen  # zieht sich zur Mitte zusammen
                    x1 = (BREITE - breite) / 2
                    x2 = x1 + breite
                y = mitte_y - gesamt / 2 + k * hoehe_streifen
                deck = round(255 * (1 - zusammen))
                rgb = tuple(int(farbe[j:j + 2], 16) for j in (1, 3, 5))
                z.rectangle([round(x1), round(y), round(x2), round(y + hoehe_streifen - 2)], fill=rgb + (deck,))
        # 2) Logo wächst aus der Mitte (0,9–1,6 s)
        a = _weich((t - 0.9) / 0.7)
        if a > 0:
            g = max(8, round(logo_g * (0.82 + 0.18 * a) * (1 + 0.02 * max(0.0, t - 1.6))))
            logo = logo_weiss(g, round(a, 2))
            bild.paste(logo, ((BREITE - g) // 2, mitte_y - g // 2), logo)
        # 3) Name und Sendungstitel (ab 1,5 s, mit dem Akkordschlag)
        b = _weich((t - 1.45) / 0.5)
        if b > 0:
            text = 'Gazet Morisyen'
            schicht = Image.new('RGBA', (BREITE, HOEHE), (0, 0, 0, 0))
            zs = ImageDraw.Draw(schicht)
            zs.text(((BREITE - zs.textlength(text, font=f_titel)) / 2, 612 + 20 * (1 - b)), text, font=f_titel,
                    fill=(255, 255, 255, round(255 * b)))
            c = _weich((t - 1.75) / 0.5)
            if c > 0:
                abstand = 28 * 0.1
                breite = sum(zs.textlength(ch, font=f_unter) + abstand for ch in unter.upper()) - abstand
                gesperrt(zs, (round((BREITE - breite) / 2), 714), unter, f_unter, HELLBLAU + (round(255 * c),), 0.1)
            bild.paste(schicht, (0, 0), schicht)
        # Flaggenlinie unten, sobald das Logo steht
        if t >= 1.3:
            flaggenlinie(ImageDraw.Draw(bild), HOEHE - 10, 10)
        proc.stdin.write(bild.convert('RGB').tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError('ffmpeg (Vorspann) fehlgeschlagen')
    return dauer_von(ziel)


def abspann_video(sprache: str, tag: dt.date, ziel: Path) -> float:
    """Ca. 3,5 s Schlussfolie mit Erkennungsmelodie: einblenden, Flaggenlinie wischt herein, sanfter Zoom, ausblenden."""
    import jingle

    arbeit = ziel.parent
    folie_pfad = arbeit / 'abspann.png'
    bild_outro(sprache, tag, folie_pfad)
    folie = Image.open(folie_pfad).convert('RGB')
    fertig = HIER / 'vorspann.wav'
    if fertig.exists():
        ton = fertig
        dauer = dauer_von(ton)
    else:
        ton = arbeit / 'abspann.wav'
        dauer = jingle.erzeuge_jingle(ton)
    fps = 25
    n = round(dauer * fps)
    schwarz = Image.new('RGB', (BREITE, HOEHE), NAVY_TIEF)
    proc = subprocess.Popen(
        ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
         '-s', f'{BREITE}x{HOEHE}', '-r', str(fps), '-i', '-', '-i', str(ton),
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(fps),
         '-video_track_timescale', '12800', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2',
         '-shortest', '-movflags', '+faststart', str(ziel)], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / fps
        zoom = 1.0 + 0.035 * _weich(t / dauer)
        b, h = round(BREITE / zoom), round(HOEHE / zoom)
        x, y = (BREITE - b) // 2, (HOEHE - h) // 2
        bild = folie.crop((x, y, x + b, y + h)).resize((BREITE, HOEHE), Image.BICUBIC)
        # Flaggenlinie (nach dem Zoom gezeichnet, damit sie nicht abgeschnitten wird) wischt von links herein
        w = _weich((t - 0.2) / 0.7)
        if w > 0:
            z = ImageDraw.Draw(bild)
            viertel = BREITE / 4
            for k, farbe in enumerate(FLAGGE):
                x1, x2 = k * viertel, min((k + 1) * viertel, BREITE * w)
                if x2 > x1:
                    z.rectangle([round(x1), HOEHE - 10, round(x2), HOEHE], fill=farbe)
        ein = _weich(t / 0.4)
        aus = min(1.0, max(0.0, (dauer - t) / 0.45))
        deck = min(ein, aus)
        if deck < 1:
            bild = Image.blend(schwarz, bild, deck)
        proc.stdin.write(bild.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError('ffmpeg (Abspann) fehlgeschlagen')
    return dauer_von(ziel)


# ----------------------------------------------------------------- Shorts (Hochformat, je ein Thema)

SHORTS = True  # mit --ohne-shorts abschaltbar
SHORTS_ANZAHL = 2  # Shorts je Sendung und Sprache (die ersten Themen der Sendung)
SHORT_BREITE, SHORT_HOEHE = 1080, 1920
SHORT_MAX_S = 170.0  # YouTube Shorts dürfen bis 3 Minuten lang sein
SHORT_T = {
    'de': {'mehr': 'Mehr dazu auf gazet.morisyen.de', 'sprechen': 'Mehr dazu auf gazet punkt morisyen punkt D E.',
           'sendung': 'Ganze Sendung auf unserem Kanal', 'link': 'Zum Thema'},
    'fr': {'mehr': 'Plus sur gazet.morisyen.de', 'sprechen': 'Plus de détails sur gazet point morisyen point D E.',
           'sendung': 'Le journal complet sur notre chaîne', 'link': 'L’article'},
    'en': {'mehr': 'More at gazet.morisyen.de', 'sprechen': 'More at gazet dot morisyen dot D E.',
           'sendung': 'Full bulletin on our channel', 'link': 'Read more'},
}


def short_link(b: Beitrag, sprache: str) -> str:
    praefix = '' if sprache == 'de' else f'/{sprache}'
    return f'https://gazet.morisyen.de{praefix}/thema/{b.thema["id"]}?via=youtube'


def bild_short(sprache: str, tag: dt.date, b: Beitrag, ziel: Path) -> None:
    """Hochformat 1080×1920. Unten und rechts bleibt Platz für die Bedienelemente von YouTube Shorts."""
    w, h, rand = SHORT_BREITE, SHORT_HOEHE, 70
    innen = w - 2 * rand - 90  # rechts Platz für die Knöpfe (Like, Kommentar …)
    bild = Image.new('RGB', (w, h), NAVY)
    z = ImageDraw.Draw(bild)
    for y in range(h):
        t = y / h
        z.line([0, y, w, y], fill=tuple(round(NAVY_HELL[i] + (NAVY_TIEF[i] - NAVY_HELL[i]) * t) for i in range(3)))
    bild.paste(logo_weiss(1100, 0.05), (w - 760, 260), logo_weiss(1100, 0.05))
    # Flaggenlinie oben
    for i, farbe in enumerate(FLAGGE):
        z.rectangle([round(i * w / 4), 0, round((i + 1) * w / 4), 12], fill=farbe)

    # Kopf
    bild.paste(logo_weiss(110), (rand, 90), logo_weiss(110))
    z.text((rand + 135, 100), 'Gazet Morisyen', font=titel_schrift(48), fill=WEISS)
    gesperrt(z, (rand + 137, 165), datum_anzeige(tag, sprache), mono(24, True), HELLBLAU, 0.08)

    # Inhalt (Marken, Schlagzeile, Abbildung, Stichpunkte) auf eigener Ebene, dann senkrecht mittig setzen
    oben_y, unten_y = 280, 1480  # darunter liegen Titel und Kanalname von YouTube
    platz = unten_y - oben_y
    ebene = Image.new('RGBA', (w, platz), (0, 0, 0, 0))
    ze = ImageDraw.Draw(ebene)
    y, x = 0, rand
    if b.top:
        x = marke(ze, (x, y), tx(sprache)['top'].upper(), ROT_TV, WEISS) + 12
    rubrik = RUBRIKEN[sprache].get(b.thema.get('rubrik', ''), '')
    if b.thema.get('ort'):
        rubrik += f' · {b.thema["ort"]}'
    if rubrik:
        marke(ze, (x, y), kuerze_auf(ze, rubrik.upper(), mono(24, True), w - rand - x - 140),
              SCHWARZ if b.top else ROT_TV, WEISS)
    y = 80

    titel = feld(b.update, 'titel', sprache)
    for g in (88, 80, 72, 64, 58):
        ft = titel_schrift(g)
        zeilen = umbrechen(ze, titel, ft, innen)
        if len(zeilen) <= 4:
            break
    zh = round(ft.size * 1.12)
    for zeile in zeilen[:5]:
        ze.text((rand, y), zeile, font=ft, fill=WEISS)
        y += zh
    y += 50

    punkte = [p for p in (stichpunkte(b, sprache) or [kuerze(feld(b.update, 'text', sprache), 200)]) if p]

    def punkte_hoehe(g: int) -> int:
        fp = text_schrift(g)
        return sum(len(umbrechen(ze, p, fp, innen - 56)) * round(g * 1.3) + round(g * 0.55) for p in punkte)

    grafik = grafik_daten(b)
    ort = None if grafik else kartenort(b)
    abb = diagramm(grafik, sprache, 860, 620) if grafik else piktogramm(ort, sprache, 760, 600) if ort else None
    if abb is not None and y + abb.height + 40 + punkte_hoehe(36) <= platz:
        ebene.paste(abb, (rand + (innen - abb.width) // 2, y), abb)
        y += abb.height + 40

    g = next((g for g in (58, 54, 50, 46, 42, 38, 34) if y + punkte_hoehe(g) <= platz), 34)
    fp, pzh = text_schrift(g), round(g * 1.3)
    for p in punkte:
        bl = umbrechen(ze, p, fp, innen - 56)
        if y + len(bl) * pzh > platz:
            break
        q = round(g * 0.3)
        my = y + round(pzh * 0.55)
        ze.rectangle([rand, my - q // 2, rand + q, my + q // 2], fill=MINT)
        for zeile in bl:
            ze.text((rand + 56, y), zeile, font=fp, fill=WEISS)
            y += pzh
        y += round(g * 0.55)
    versatz = oben_y + max(0, (platz - y) // 2)
    bild.paste(ebene, (0, versatz), ebene)

    # Website und Quellen (über dem Bereich, den YouTube überdeckt)
    f = mono(34, True)
    z.text((rand, 1530), SHORT_T[sprache]['mehr'].replace('gazet.morisyen.de', '').strip(), font=mono(26), fill=HELLBLAU)
    z.text((rand, 1572), 'gazet.morisyen.de', font=f, fill=MINT)
    quellen = [q.get('name', '') for q in b.update.get('quellen', []) if q.get('name')]
    if quellen:
        wort = tx(sprache)['quellen' if len(quellen) > 1 else 'quelle']
        text = kuerze_auf(z, f'{wort}: ' + ' · '.join(dict.fromkeys(quellen)), mono(22), innen)
        z.text((rand, 1630), text, font=mono(22), fill=HELLBLAU)
    bild.save(ziel)


def erzeuge_shorts(beitraege: list[Beitrag], sprache: str, tag: dt.date, sprecher: 'Sprecher', stimme_name: str,
                   arbeit: Path, ausgabe: Path, stamm: str) -> list[str]:
    """Shorts zu den ersten Themen der Sendung: Schlagzeile und Sprechertext, am Ende der Hinweis auf die Website."""
    t, st = tx(sprache), SHORT_T[sprache]
    fertig: list[str] = []
    for b in beitraege:
        if len(fertig) >= SHORTS_ANZAHL:
            break
        n = len(fertig) + 1
        titel = feld(b.update, 'titel', sprache)
        bild = arbeit / f'short-{n}.png'
        ton = arbeit / f'short-{n}.wav'
        bild_short(sprache, tag, b, bild)
        dauer = sprecher.sprich(f'{titel.rstrip(".!?")}. {sprech_beitrag(b, sprache)} {st["sprechen"]}', ton)
        if dauer > SHORT_MAX_S:
            print(f'{sprache}: Short „{titel[:40]}“ zu lang ({dauer:.0f} s) – übersprungen', file=sys.stderr)
            continue
        name = f'{stamm}-short{n}'
        ffmpeg('-loop', '1', '-framerate', '25', '-i', str(bild), '-i', str(ton),
               '-c:v', 'libx264', '-tune', 'stillimage', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
               '-r', '25', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2', '-shortest',
               '-movflags', '+faststart', str(ausgabe / f'{name}.mp4'))
        quellen = [f'• {q.get("name", "")}: {q.get("url", "")}' for q in b.update.get('quellen', [])]
        beschreibung = '\n'.join([
            kuerze(feld(b.update, 'text', sprache), 300),
            '',
            f'{st["link"]}: {short_link(b, sprache)}',
            f'{st["sendung"]}.',
            '',
            *([f'{t["quellen"]}:', *quellen, ''] if quellen else []),
            t['ki'].format(stimme=stimme_name),
            t['impressum'],
            '',
            '#Shorts #Mauritius',
        ])
        ohne_klammern = str.maketrans({'<': '‹', '>': '›'})
        kurz_titel = titel if len(titel) <= 88 else titel[:87].rsplit(' ', 1)[0] + '…'
        (ausgabe / f'{name}-short.json').write_text(json.dumps({
            'sprache': sprache,
            'datum': tag.isoformat(),
            'thema': b.thema['id'],
            'video': f'{name}.mp4',
            'titel': f'{kurz_titel} #Shorts'.translate(ohne_klammern)[:100],
            'beschreibung': beschreibung.translate(ohne_klammern)[:4900],
            'tags': ['Mauritius', 'Maurice', 'Shorts', 'Nachrichten', 'actualités', 'news', 'Gazet Morisyen'],
        }, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'{sprache}: Short {n} – {titel[:60]} ({dauer:.0f} s)', file=sys.stderr, flush=True)
        fertig.append(name)
    return fertig


def zeitmarke(sekunden: float) -> str:
    s = int(sekunden)
    return f'{s // 60:02d}:{s % 60:02d}'


@dataclass
class Abschnitt:
    kapitel: str
    sprechen: str
    bild: Path
    dauer: float = 0.0
    quellen: list[dict] = field(default_factory=list)
    mindestens: float = 0.0
    clip: str = ''


def erzeuge(daten: dict, sprache: str, stimmen: Path, ausgabe: Path, jetzt: dt.datetime) -> dict:
    t = tx(sprache)
    tag = jetzt.astimezone(MU).date()
    woche = FORMAT == 'woche'
    if woche:
        beitraege, kurzmeldungen = waehle_woche(daten, jetzt)
    else:
        beitraege, kurzmeldungen = waehle_themen(daten, jetzt), []
    einleitung = ''
    if woche:  # Einleitung der Redaktion zur Woche, sonst die ersten Themen
        wahl = (daten.get('wochenrueckblick') or {}).get('einleitung') or {}
        einleitung = wahl.get(sprache) or ' · '.join(feld(b.update, 'titel', sprache) for b in beitraege[:3])
    elif daten.get('einleitung'):
        einleitung = daten['einleitung'].get(sprache) or daten['einleitung'].get('de', '')
    gruss, abschied = gruss_und_abschied(sprache, tag)

    arbeit = Path(tempfile.mkdtemp(prefix=f'sendung-{sprache}-'))
    abschnitte: list[Abschnitt] = []

    intro = arbeit / '00-intro.png'
    bild_intro(sprache, tag, intro)
    abschnitte.append(Abschnitt(t['kapitel_start'], gruss, intro, mindestens=5.0, clip='begruessung'))

    for i, b in enumerate(beitraege, 1):
        pfad = arbeit / f'{i:02d}-thema.png'
        bild_beitrag(sprache, tag, b, i, len(beitraege), pfad)
        abschnitte.append(Abschnitt(feld(b.update, 'titel', sprache), sprech_beitrag(b, sprache), pfad,
                                    quellen=b.update.get('quellen', [])))

    if kurzmeldungen:
        pfad = arbeit / '90-kurz.png'
        bild_kurz(sprache, tag, kurzmeldungen, pfad)
        sprechen = ' '.join([t['kurz_einleitung'], *(kurz_satz(k, sprache) for k in kurzmeldungen)])
        abschnitte.append(Abschnitt(t['kurz'], sprechen, pfad,
                                    quellen=[q for k in kurzmeldungen for q in k.update.get('quellen', [])]))

    vorhersage = wetterdienst.hole_wetter(jetzt if abs((jetzt - dt.datetime.now(dt.timezone.utc)).days) < 1
                                          else dt.datetime.now(dt.timezone.utc))
    if vorhersage:
        inseln, morgen = vorhersage
        pfad = arbeit / '98-wetter.png'
        bild_wetter(sprache, tag, inseln, morgen, pfad)
        abschnitte.append(Abschnitt(t['wetter'][1 if morgen else 0], wetterdienst.sprechtext(inseln, morgen, sprache), pfad))

    outro = arbeit / '99-outro.png'
    bild_outro(sprache, tag, outro)
    # Die Abschieds-Clips sagen „für heute … bis morgen“; im Format 'woche' spricht die Stimme über der Folie.
    abschnitte.append(Abschnitt(t['kapitel_ende'], abschied, outro, clip='' if woche else 'abschied'))

    modell, stimme_name = STIMMEN[sprache]
    lade_franzoesische_namen(stimmen)
    sprecher = Sprecher(stimmen / f'{modell}.onnx', sprache)
    vorspann = arbeit / 'vorspann.mp4'
    vorspann_dauer = vorspann_video(sprache, vorspann)
    teile = [vorspann]
    mit_clip = False
    for i, a in enumerate(abschnitte):
        print(f'{sprache}: Abschnitt {i + 1}/{len(abschnitte)} – {a.kapitel[:60]}', file=sys.stderr, flush=True)
        teil = arbeit / f'{i:02d}.mp4'
        clip = clip_fuer(sprache, a.clip) if a.clip else None
        if clip is not None:
            einblendung = arbeit / f'{i:02d}-einblendung.png'
            bild_bauchbinde(sprache, tag, a.clip, einblendung)
            ton = None
            if not hat_ton(clip):
                ton = arbeit / f'{i:02d}.wav'
                sprecher.sprich(a.sprechen, ton, a.mindestens)
            a.dauer = clip_video(clip, einblendung, ton, teil)
            mit_clip = True
        else:
            ton = arbeit / f'{i:02d}.wav'
            a.dauer = sprecher.sprich(a.sprechen, ton, a.mindestens)
            abschnitt_video(a.bild, ton, teil)
        teile.append(teil)

    abspann = arbeit / 'abspann.mp4'
    abspann_dauer = abspann_video(sprache, tag, abspann)
    teile.append(abspann)
    abschnitte[-1].dauer += abspann_dauer  # Abspann gehört zum Kapitel „Verabschiedung“

    liste = arbeit / 'liste.txt'
    liste.write_text(''.join(f"file '{p}'\n" for p in teile))
    ausgabe.mkdir(parents=True, exist_ok=True)
    stamm = f'gazet-morisyen-{tag.isoformat()}-{sprache}'
    video = ausgabe / f'{stamm}.mp4'
    ffmpeg('-f', 'concat', '-safe', '0', '-i', str(liste), '-c', 'copy', '-movflags', '+faststart', str(video))
    topthema = feld(beitraege[0].update, 'titel', sprache) if beitraege else ''
    bild_vorschau(sprache, tag, ausgabe / f'{stamm}-vorschau.png', topthema)

    # YouTube-Texte
    kapitel, quellen_zeilen, start = [], [], vorspann_dauer
    for a in abschnitte:
        # YouTube verlangt das erste Kapitel bei 00:00; der Vorspann gehört zur Begrüßung.
        kapitel.append(f'{zeitmarke(start if kapitel else 0)} {a.kapitel}')
        start += a.dauer
    for b in [*beitraege, *kurzmeldungen]:
        quellen_zeilen.append(f'• {feld(b.update, "titel", sprache)}')
        for q in b.update.get('quellen', []):
            quellen_zeilen.append(f'  {q.get("name", "")}: {q.get("url", "")}')
    wt = WOCHENTAGE[sprache][tag.weekday()]
    titel = t['titel'].format(datum_kurz=datum_kurz(tag, sprache), kw=tag.isocalendar().week,
                              wt=wt[:1].upper() + wt[1:])[:100]
    beschreibung = '\n'.join([
        einleitung or t['sendung'],
        '',
        f'{t["heute_themen"]}:',
        *kapitel,
        '',
        f'{t["quellen"]}:',
        *quellen_zeilen,
        '',
        '🌐 https://gazet.morisyen.de',
        '✉️ https://gazet.morisyen.de/newsletter',
        '',
        t['ki'].format(stimme=stimme_name),
        *([t['ki_sprecher']] if mit_clip else []),
        *([t['wetterquelle']] if vorhersage else []),
        t['impressum'],
    ])
    (ausgabe / f'{stamm}-youtube.txt').write_text(
        f'TITEL:\n{titel}\n\nBESCHREIBUNG:\n{beschreibung}\n\nTAGS:\n'
        'Mauritius, Maurice, Nachrichten, actualités, news, Port-Louis, Rodrigues, Gazet Morisyen\n',
        encoding='utf-8')
    # Maschinenlesbar für den automatischen YouTube-Upload (youtube_upload.py)
    ohne_klammern = str.maketrans({'<': '‹', '>': '›'})  # YouTube lehnt < und > ab
    (ausgabe / f'{stamm}-youtube.json').write_text(json.dumps({
        'sprache': sprache,
        'datum': tag.isoformat(),
        'video': video.name,
        'vorschau': f'{stamm}-vorschau.png',
        'titel': titel.translate(ohne_klammern)[:100],
        'beschreibung': beschreibung.translate(ohne_klammern)[:4900],
        'tags': ['Mauritius', 'Maurice', 'Nachrichten', 'actualités', 'news', 'Port-Louis', 'Rodrigues',
                 'Gazet Morisyen'],
    }, ensure_ascii=False, indent=1), encoding='utf-8')
    shorts = erzeuge_shorts(beitraege, sprache, tag, sprecher, stimme_name, arbeit, ausgabe, stamm) if SHORTS else []
    shutil.rmtree(arbeit, ignore_errors=True)
    return {'sprache': sprache, 'video': str(video), 'dauer_s': round(start, 1), 'themen': len(beitraege),
            'shorts': len(shorts)}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--daten', required=True, type=Path)
    p.add_argument('--stimmen', required=True, type=Path)
    p.add_argument('--ausgabe', required=True, type=Path)
    p.add_argument('--sprachen', default='de,fr,en')
    p.add_argument('--jetzt', help='ISO-Zeit, Standard: jetzt')
    p.add_argument('--format', choices=['tag', 'woche'], default='tag',
                   help='tag = Tagesnachrichten (24 Stunden), woche = zweimal pro Woche (seit der letzten Sendung)')
    p.add_argument('--ohne-shorts', action='store_true', help='keine Shorts (Hochformat) erzeugen')
    a = p.parse_args()
    global FORMAT, SHORTS
    FORMAT = a.format
    SHORTS = not a.ohne_shorts

    daten = json.loads(a.daten.read_text(encoding='utf-8'))
    jetzt = iso(a.jetzt) if a.jetzt else dt.datetime.now(dt.timezone.utc)
    stand = iso(daten['stand'])
    if FORMAT == 'woche' and not a.jetzt and jetzt.astimezone(MU).weekday() not in SENDETAGE:
        # z. B. ein stark verspäteter GitHub-Zeitplan: keine Sendung an einem anderen Tag (wäre eine Doppel-Ausgabe)
        print(f'Heute ({WOCHENTAGE["de"][jetzt.astimezone(MU).weekday()]}) ist kein Sendetag – keine Sendung.',
              file=sys.stderr)
        return 0
    if jetzt - stand > dt.timedelta(hours=36):
        print(f'Daten veraltet (Stand {daten["stand"]}) – keine Sendung.', file=sys.stderr)
        return 2
    for sprache in a.sprachen.split(','):
        print(json.dumps(erzeuge(daten, sprache.strip(), a.stimmen, a.ausgabe, jetzt), ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
