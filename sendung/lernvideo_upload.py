#!/usr/bin/env python3
"""
Lädt ein Lernvideo „Gazet Morisyen erklärt“ (Modul in lernvideos/) auf YouTube hoch (Standard: öffentlich) – direkt in den Kanal, in keine Playlist.
Setzt das Vorschaubild. Untertitel werden nicht hochgeladen (dem Zugang fehlt die Berechtigung dafür).

Zugangsdaten wie bei der Sendung aus YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (GitHub-Secrets).
Bereits hochgeladene Titel werden übersprungen (nur das Vorschaubild wird aufgefrischt).

    python lernvideo_upload.py --video wasser --ausgabe <ordner> [--sprachen de,en,fr] [--sichtbarkeit public]
    python lernvideo_upload.py --video wasser --ausgabe . --sichtbarkeit public --nur-sichtbarkeit   # nur veröffentlichen
    python lernvideo_upload.py --loeschen <id>,<id>   # private Videos endgültig löschen
"""

from __future__ import annotations

import argparse
import importlib
import os
import sys
from pathlib import Path

from youtube_upload import dienst, mit_wiederholung, setze_vorschau, vorhandene_uploads

KATEGORIE_BILDUNG = '27'  # Education
VIDEO = None  # Video-Modul aus lernvideos/, wird in main() gesetzt


def beschreibung(m: dict) -> str:
    quellen = '\n'.join(f'- {name}: {url}' for name, url in VIDEO.QUELLEN)
    foto = f"\n\n{m['foto']}\n{VIDEO.FOTO_SEITE}" if m.get('foto') else ''
    return f"{m['text']}\n\n{m['quellen']}:\n{quellen}{foto}\n\n{m['ki']}"


def status(sichtbarkeit: str) -> dict:
    return {'privacyStatus': sichtbarkeit, 'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': True,
            'license': 'youtube', 'embeddable': True}


def setze_sichtbarkeit(yt, video_id: str, sichtbarkeit: str, sprache: str) -> None:
    """Ändert die Sichtbarkeit eines vorhandenen Videos (z. B. privat → öffentlich)."""
    jetzt = mit_wiederholung(lambda: yt.videos().list(part='status', id=video_id))['items'][0]['status']['privacyStatus']
    if jetzt == sichtbarkeit:
        print(f'  {sprache}: schon {sichtbarkeit}')
        return
    mit_wiederholung(lambda: yt.videos().update(part='status', body={'id': video_id, 'status': status(sichtbarkeit)}))
    neu = mit_wiederholung(lambda: yt.videos().list(part='status', id=video_id))['items'][0]['status']['privacyStatus']
    print(f'  {sprache}: Sichtbarkeit {jetzt} → {neu} (https://youtu.be/{video_id})')
    if neu != sichtbarkeit:
        raise RuntimeError(f'YouTube hat die Sichtbarkeit nicht auf {sichtbarkeit} gesetzt (steht auf {neu})')


def lade_hoch(yt, ordner: Path, sprache: str, vorhanden: dict[str, str], sichtbarkeit: str = 'private',
              nur_sichtbarkeit: bool = False) -> str:
    from googleapiclient.http import MediaFileUpload

    m = VIDEO.YOUTUBE[sprache]
    video = ordner / f"{m['datei']}.mp4"
    if m['titel'] in vorhanden:
        video_id = vorhanden[m['titel']]
        print(f'  {sprache}: schon hochgeladen → https://youtu.be/{video_id}')
        setze_sichtbarkeit(yt, video_id, sichtbarkeit, sprache)
        if nur_sichtbarkeit:  # Vorschaubild trotzdem setzen (z. B. nachreichen, wenn YouTube es abgelehnt hatte)
            setze_vorschau(yt, video_id, ordner / f'vorschau-{sprache}.png', sprache)
            return video_id
    elif nur_sichtbarkeit:
        raise RuntimeError(f'kein Video mit dem Titel „{m["titel"]}“ im Kanal gefunden')
    else:
        body = {
            'snippet': {'title': m['titel'], 'description': beschreibung(m), 'tags': m['tags'],
                        'categoryId': KATEGORIE_BILDUNG, 'defaultLanguage': sprache, 'defaultAudioLanguage': sprache},
            'status': status(sichtbarkeit),
        }
        anfrage = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(
            str(video), mimetype='video/mp4', chunksize=8 * 1024 * 1024, resumable=True))
        antwort = None
        while antwort is None:
            fortschritt, antwort = anfrage.next_chunk()
            if fortschritt:
                print(f'  {sprache}: {int(fortschritt.progress() * 100)} %')
        video_id = antwort['id']
        print(f'  {sprache}: hochgeladen → https://youtu.be/{video_id} ({sichtbarkeit})')
    setze_vorschau(yt, video_id, ordner / f'vorschau-{sprache}.png', sprache)
    return video_id


def loesche(yt, video_ids: list[str]) -> int:
    """Löscht einzelne Videos endgültig – nur solche, die schon auf „privat“ stehen (Schutz vor Versehen)."""
    fehler = 0
    for video_id in video_ids:
        try:
            treffer = mit_wiederholung(lambda: yt.videos().list(part='snippet,status', id=video_id)).get('items', [])
            if not treffer:
                print(f'  {video_id}: nicht gefunden (schon gelöscht?)')
                continue
            titel, stand = treffer[0]['snippet']['title'], treffer[0]['status']['privacyStatus']
            if stand != 'private':
                print(f'  {video_id}: NICHT gelöscht, steht auf {stand} („{titel}“) – erst auf privat stellen', file=sys.stderr)
                fehler += 1
                continue
            mit_wiederholung(lambda: yt.videos().delete(id=video_id))
            print(f'  {video_id}: gelöscht („{titel}“)')
        except Exception as f:  # noqa: BLE001 – die übrigen trotzdem versuchen
            print(f'  {video_id}: FEHLER {f}', file=sys.stderr)
            fehler += 1
    return 1 if fehler else 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ausgabe', type=Path)
    p.add_argument('--sprachen', default='de,en,fr')
    p.add_argument('--video', default='wasser', help='Modul in lernvideos/')
    p.add_argument('--sichtbarkeit', choices=['private', 'unlisted', 'public'], default='public')
    p.add_argument('--nur-sichtbarkeit', action='store_true',
                   help='nichts hochladen, nur die Sichtbarkeit der vorhandenen Videos setzen')
    p.add_argument('--loeschen', default='',
                   help='nichts hochladen: diese Video-IDs (kommagetrennt) endgültig löschen, nur wenn sie privat sind')
    a = p.parse_args()
    if not a.loeschen and not a.ausgabe:
        p.error('--ausgabe fehlt')
    global VIDEO
    VIDEO = importlib.import_module(f'lernvideos.{a.video}')
    if not all(os.environ.get(k) for k in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN')):
        print('YouTube-Zugang nicht eingerichtet – Upload übersprungen.')
        return 0
    yt = dienst()
    if a.loeschen:
        return loesche(yt, [v.strip() for v in a.loeschen.split(',') if v.strip()])
    vorhanden = vorhandene_uploads(yt)
    fehler = []
    for sprache in [s.strip() for s in a.sprachen.split(',') if s.strip()]:
        try:
            lade_hoch(yt, a.ausgabe, sprache, vorhanden, a.sichtbarkeit, a.nur_sichtbarkeit)
        except Exception as f:  # noqa: BLE001 – die anderen Sprachen trotzdem hochladen
            print(f'  {sprache}: FEHLER {f}', file=sys.stderr)
            fehler.append(sprache)
    return 1 if fehler else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(main())
