"""
YouTube-Vorschaubild (1280×720) für ein Lernvideo „Gazet Morisyen erklärt“; Texte und Foto kommen aus dem Video-Modul.

    python3 lernvideo_vorschau.py --video wasser --sprache de --ziel vorschau.png
"""

from __future__ import annotations

import argparse
import importlib
from pathlib import Path

from PIL import Image, ImageDraw

import erzeuge_sendung as es

W, H = 1280, 720



def vorschau_hoch(video, sprache: str, ziel: Path) -> None:
    """Vorschaubild für ein Short (HOCHFORMAT im Modul): 1080 × 1920, oben die Grafik, darunter der Titel."""
    t = video.VORSCHAU[sprache]
    b, h = 1080, 1920
    bild = es.verlauf(es.NAVY, es.NAVY_TIEF).resize((b, h))
    grafik = video.vorschau_grafik(b, 900)
    maske = Image.new('L', (b, 900), 255)
    mz = ImageDraw.Draw(maske)
    for y in range(300):  # unten weich in Navy
        mz.line([0, 899 - y, b, 899 - y], fill=round(255 * (y / 300) ** 1.5))
    bild.paste(grafik, (0, 180), maske)
    z = ImageDraw.Draw(bild)
    links = 80
    logo = es.logo_weiss(84)
    bild.paste(logo, (links, 70), logo)
    es.gesperrt(z, (links + 104, 96), t['reihe'], es.mono(30, True), es.HELLBLAU, 0.12)
    y = 1100
    groesse = 132
    while groesse > 80 and max(z.textlength(zl, font=es.titel_schrift(groesse)) for zl in t['titel']) > b - 2 * links - 40:
        groesse -= 4
    f = es.titel_schrift(groesse)
    zeile = round(groesse * 1.12)
    z.rectangle([links, y + 14, links + 14, y + zeile * len(t['titel']) - 20], fill=es.ROT_TV)
    for i, zl in enumerate(t['titel']):
        z.text((links + 40, y + i * zeile), zl, font=f, fill=es.WEISS)
    y2 = y + zeile * len(t['titel']) + 50
    fz = es.titel_schrift(76)
    zb = z.textlength(t['zahl'], font=fz)
    z.rounded_rectangle([links + 40, y2, links + 40 + zb + 52, y2 + 104], radius=16, fill=es.ROT_TV)
    z.text((links + 66, y2 + 8), t['zahl'], font=fz, fill=es.WEISS)
    zeilen = es.umbrechen(z, t['zahl_text'], es.titel_schrift(44), b - (links + 40 + zb + 80) - links)
    for i, zl in enumerate(zeilen):
        z.text((links + 40 + zb + 80, y2 + 52 - len(zeilen) * 26 + i * 52), zl, font=es.titel_schrift(44), fill=es.WEISS)
    es.gesperrt(z, (links + 42, y2 + 160), t['stand'], es.mono(30, True), es.HELLBLAU, 0.12)
    for i, farbe in enumerate(es.FLAGGE):
        z.rectangle([round(i * b / 4), h - 16, round((i + 1) * b / 4), h], fill=farbe)
    bild.save(ziel)


def vorschau(video, sprache: str, ziel: Path) -> None:
    if getattr(video, 'HOCHFORMAT', False):
        vorschau_hoch(video, sprache, ziel)
        return
    t = video.VORSCHAU[sprache]
    bild = es.verlauf(es.NAVY, es.NAVY_TIEF).resize((W, H))
    # rechts: Foto (VORSCHAU_FOTO) oder eine gezeichnete Grafik (vorschau_grafik()), nach links weich in Navy
    if getattr(video, 'VORSCHAU_FOTO', None):
        foto = Image.open(video.VORSCHAU_FOTO).convert('RGB')
    else:
        foto = None
    fh = H
    breite = 720
    if foto is None:  # gezeichnete Grafik, schon passend 720 × 720
        ausschnitt = video.vorschau_grafik(breite, fh)
    else:
        fw = round(foto.width * fh / foto.height)
        foto = foto.resize((fw, fh), Image.LANCZOS)
        x0 = (fw - breite) // 2 + 80
        ausschnitt = foto.crop((x0, 0, x0 + breite, fh))
        ausschnitt = Image.blend(Image.new('RGB', ausschnitt.size, es.NAVY_TIEF), ausschnitt, 0.82)  # etwas abdunkeln
    maske = Image.new('L', (breite, fh), 255)
    mz = ImageDraw.Draw(maske)
    for x in range(420):
        mz.line([x, 0, x, fh], fill=round(255 * (x / 420) ** 1.8))
    bild.paste(ausschnitt, (W - breite, 0), maske)
    z = ImageDraw.Draw(bild)
    links = 60
    logo = es.logo_weiss(70)
    bild.paste(logo, (links, 48), logo)
    es.gesperrt(z, (links + 88, 70), t['reihe'], es.mono(26, True), es.HELLBLAU, 0.12)
    # Titel groß
    f = es.titel_schrift(86)
    y = 170
    z.rectangle([links, y + 10, links + 12, y + 3 * 100 - 16], fill=es.ROT_TV)
    for i, zeile in enumerate(t['titel']):
        z.text((links + 34, y + i * 100), zeile, font=f, fill=es.WEISS, stroke_width=2, stroke_fill=es.NAVY_TIEF)
    # Kennzahl als rotes Schild
    y2 = y + 3 * 100 + 30
    fz = es.titel_schrift(64)
    zb = z.textlength(t['zahl'], font=fz)
    z.rounded_rectangle([links + 34, y2, links + 34 + zb + 44, y2 + 86], radius=14, fill=es.ROT_TV)
    z.text((links + 56, y2 + 6), t['zahl'], font=fz, fill=es.WEISS)
    z.text((links + 34 + zb + 66, y2 + 26), t['zahl_text'], font=es.titel_schrift(34), fill=es.WEISS, stroke_width=3,
           stroke_fill=es.NAVY_TIEF)
    es.gesperrt(z, (links + 36, y2 + 116), t['stand'], es.mono(24, True), es.HELLBLAU, 0.12)
    z.text((W - 16, H - 30), t['foto'], font=es.mono(15), fill=es.WEISS, anchor='rs', stroke_width=2,
           stroke_fill=(0, 0, 0))
    for i, farbe in enumerate(es.FLAGGE):
        z.rectangle([round(i * W / 4), H - 12, round((i + 1) * W / 4), H], fill=farbe)
    bild.save(ziel)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--video', default='wasser', help='Modul in lernvideos/')
    p.add_argument('--sprache', choices=['de', 'en', 'fr'], default='de')
    p.add_argument('--ziel', type=Path, required=True)
    a = p.parse_args()
    vorschau(importlib.import_module(f'lernvideos.{a.video}'), a.sprache, a.ziel)
    print(a.ziel)
