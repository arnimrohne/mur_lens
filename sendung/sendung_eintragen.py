"""Trägt die zuletzt hochgeladene Sendung für die Startseite ein.

Liest `youtube-ergebnis.json` (Video-IDs je Sprache, von youtube_upload.py) und die `*-youtube.json` der Sendung,
legt die Vorschaubilder als JPEG in `<ziel>/bilder/` ab und schreibt `<ziel>/sendung.json`. `<ziel>` ist ein
Checkout des Branches `zeitung-daten`; Committen und Pushen übernimmt der Workflow.

Aufruf: python sendung/sendung_eintragen.py --ausgabe ausgabe --ziel daten-branch
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

BILDER_URL = 'https://raw.githubusercontent.com/arnimrohne/mur_lens/zeitung-daten/bilder'


def kurzer_titel(titel: str) -> str:
    """„Nachrichten aus Mauritius · 11.12. | Gazet Morisyen“ → ohne den Kanalnamen am Ende."""
    return titel.rsplit(' | ', 1)[0].strip()


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ausgabe', required=True, type=Path)
    p.add_argument('--ziel', required=True, type=Path)
    a = p.parse_args()

    ergebnis_pfad = a.ausgabe / 'youtube-ergebnis.json'
    if not ergebnis_pfad.exists():
        print('Kein Upload-Ergebnis – nichts einzutragen.')
        return 0
    ids: dict[str, str] = json.loads(ergebnis_pfad.read_text(encoding='utf-8'))
    if not ids:
        print('Keine Video-IDs – nichts einzutragen.')
        return 0

    bilder = a.ziel / 'bilder'
    bilder.mkdir(parents=True, exist_ok=True)
    datum = ''
    titel: dict[str, str] = {}
    vorschau: dict[str, str] = {}
    for meta_pfad in sorted(a.ausgabe.glob('*-youtube.json')):
        meta = json.loads(meta_pfad.read_text(encoding='utf-8'))
        sprache = meta['sprache']
        if sprache not in ids:
            continue
        datum = max(datum, meta['datum'])
        titel[sprache] = kurzer_titel(meta['titel'])
        quelle = a.ausgabe / meta['vorschau']
        if quelle.exists():
            # Datum im Namen: neue Adresse je Sendung, damit kein Zwischenspeicher das alte Bild zeigt.
            name = f'sendung-{meta["datum"]}-{sprache}.jpg'
            with Image.open(quelle) as bild:
                bild.convert('RGB').resize((1280, 720)).save(bilder / name, 'JPEG', quality=82, optimize=True)
            vorschau[sprache] = f'{BILDER_URL}/{name}'

    # Ältere Vorschaubilder der Sendung entfernen, nur die aktuellen bleiben im Branch.
    aktuell = {u.rsplit('/', 1)[1] for u in vorschau.values()}
    for alt in bilder.glob('sendung-*.jpg'):
        if alt.name not in aktuell:
            alt.unlink()

    sendung = {'datum': datum, 'titel': titel, 'youtube': ids, 'vorschau': vorschau}
    (a.ziel / 'sendung.json').write_text(json.dumps(sendung, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'Eingetragen: Sendung vom {datum} ({", ".join(sorted(ids))})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
