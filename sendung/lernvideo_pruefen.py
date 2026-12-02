#!/usr/bin/env python3
"""
Prüfwerkzeuge für Lernvideos „Gazet Morisyen erklärt“.

    python3 lernvideo_pruefen.py satzzahl --video wasser
        Gleiche Satzzahl je Szene in DE/EN/FR? (Die Animationen hängen an den Satzanfängen.)
    python3 lernvideo_pruefen.py kontaktbogen --video wasser --sprache en --ziel bogen.png
        Standbild jeder Szene (ohne Ton gerechnet) als Übersicht, um Texte, Überlappungen und Übersetzungen zu sehen.
    python3 lernvideo_pruefen.py timing --mp4 video.mp4 --srt video.en.srt --ziel timing.png [--suche "Together" ...]
        Je Satz (oder nur die gesuchten) ein Bild 0,3 s vor und 1,2 s nach dem Satzanfang: erscheint das Element zum Satz?
    python3 lernvideo_pruefen.py aussprache --sprache de --ton <sprecher.wav> --zeitplan <zeitplan.json> --whisper <python>
        Strenge Sprecher-Prüfung: jeder Satz einzeln transkribiert und Wort für Wort mit dem Text verglichen.
    python3 lernvideo_pruefen.py transkript --mp4 video.mp4 --sprache de [--whisper <python einer venv mit faster-whisper>]
        Transkription mit Zeiten, um Aussprachefehler zu finden (Zahlen, Namen, Fremdwörter).
    python3 lernvideo_pruefen.py worte --video kuestenerosion --sprache en --ton sprecher.wav --zeitplan zeitplan.json
        Wortzeiten je Szene aus der Tonspur (Spracherkennung) nach lernvideos/ton/<STAMM>-<sprache>-worte.json.
        Grundlage für die Einsatzzeiten der Grafiken in EN/FR (lernvideo.T) und für den Wort-Abgleich.
    python3 lernvideo_pruefen.py wortsync --video kuestenerosion --sprache en [--zeitplan zeitplan.json]
        Schnitt auf Wort: Zu jedem Einsatz einer Grafik das gesprochene Wort (deutsch und in der Sprache der Fassung).
        Meldet Einsätze, die weit vor dem nächsten Wort oder in einer Sprechpause liegen, und Wortpaare, die nicht
        zusammenpassen (zur Sichtprüfung).
    python3 lernvideo_pruefen.py layout --video kuestenerosion --sprache en [--zeitplan zeitplan.json]
        Textüberstand: Text über dem Bildrand oder über dem Rand seines Kastens, sich überdeckende Texte.
"""

from __future__ import annotations

import argparse
import tempfile
import json
import importlib
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

import lernvideo as lv


def video_modul(name: str):
    v = importlib.import_module(f'lernvideos.{name}')
    lv.VIDEO = v
    lv.format_setzen(v)
    return v


def satzzahl(a) -> int:
    v = video_modul(a.video)
    fehler = 0
    for szene in v.SZENEN:
        de = len(lv.saetze_trennen(szene.text))
        for sp, texte in v.TEXTE.items():
            n = len(lv.saetze_trennen(texte[szene.nr]))
            if n != de:
                fehler += 1
                print(f'Szene {szene.nr}: de {de} Sätze, {sp} {n} Sätze')
    print('Satzzahl stimmt in allen Szenen.' if not fehler else f'{fehler} Abweichungen.')
    return 1 if fehler else 0


def kontaktbogen(a) -> int:
    v = video_modul(a.video)
    lv.SPRACHE = a.sprache
    bilder = []
    for szene in v.SZENEN:
        szene.saetze = [(0.5, 2.5, ''), (2.8, 5, ''), (5.3, 7, ''), (7.3, 9, ''), (9.3, 11, '')]
        szene.dauer = 12
        bild = szene.zeichne(a.zeit, szene)
        lv.rahmen(bild, szene.quelle, '')
        bilder.append(bild.resize((lv.B // 4, lv.H // 4)))
    spalten = 4 if lv.B > lv.H else 5
    b4, h4 = lv.B // 4, lv.H // 4
    bogen = Image.new('RGB', (b4 * spalten, h4 * ((len(bilder) + spalten - 1) // spalten)))
    for i, b in enumerate(bilder):
        bogen.paste(b, ((i % spalten) * b4, (i // spalten) * h4))
    bogen.save(a.ziel)
    print(a.ziel)
    return 0


def _sek(x: str) -> float:
    h, m, rest = x.split(':')
    s, ms = rest.split(',')
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def timing(a) -> int:
    srt = Path(a.srt).read_text(encoding='utf-8')
    saetze = [(_sek(m.group(1)), m.group(3)) for m in
              re.finditer(r'(\d\d:\d\d:\d\d,\d+) --> (\d\d:\d\d:\d\d,\d+)\n(.+)', srt)]
    if a.suche:
        saetze = [(t, s) for t, s in saetze if any(s.startswith(x) for x in a.suche)]
    bilder = []
    for t, satz in saetze:
        for versatz in (-0.3, 1.2):
            aus = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(max(0.0, t + versatz)), '-i', a.mp4,
                                  '-frames:v', '1', '-vf', 'scale=-2:270', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                                 capture_output=True, check=True).stdout
            from io import BytesIO
            bilder.append(Image.open(BytesIO(aus)).convert('RGB'))
        print(f'{t:7.2f}  {satz[:70]}')
    breite = bilder[0].width if bilder else 480
    bogen = Image.new('RGB', (2 * breite, 270 * len(saetze)))
    for i, b in enumerate(bilder):
        bogen.paste(b, ((i % 2) * breite, (i // 2) * 270))
    bogen.save(a.ziel)
    print(a.ziel)
    return 0


def transkript(a) -> int:
    skript = f'''
import subprocess, numpy as np
from faster_whisper import WhisperModel
roh = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', {a.mp4!r}, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
m = WhisperModel('small', device='cpu', compute_type='int8')
seg, _ = m.transcribe(np.frombuffer(roh, np.float32), language={a.sprache!r})
for s in seg:
    print(f'{{s.start:7.1f}}  {{s.text.strip()}}')
'''
    return subprocess.run([a.whisper, '-c', skript], env={'HF_HUB_DISABLE_XET': '1', **__import__('os').environ}).returncode


# ----------------------------------------------------------------- Wortzeiten, Schnitt auf Wort, Textüberstand

def fassung_einrichten(a):
    """Modul laden, Sprache setzen, Szenen mit Zeitplan (Tonspur) versehen."""
    v = video_modul(a.video)
    lv.SPRACHE = a.sprache
    if a.sprache != 'de':
        for sz in v.SZENEN:
            sz.text = v.TEXTE[a.sprache][sz.nr]
    zp = Path(a.zeitplan) if getattr(a, 'zeitplan', None) else lv.TON_ORDNER / f'{v.STAMM}-{a.sprache}-zeitplan.json'
    lv.zeitplan_laden(v.SZENEN, zp)
    return v


def worte(a) -> int:
    v = video_modul(a.video)
    zp = Path(a.zeitplan)
    skript = f'''
import json, subprocess, numpy as np
from faster_whisper import WhisperModel
z = json.load(open({str(zp)!r}))
m = WhisperModel('small', device='cpu', compute_type='int8')
aus = {{}}
for s in z:
    roh = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(s['start']), '-t', str(s['dauer']), '-i', {a.ton!r},
                          '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    seg, _ = m.transcribe(np.frombuffer(roh, np.float32), language={a.sprache!r}, word_timestamps=True)
    # +0,12 s: die Erkennung setzt Wortanfänge im Schnitt etwas zu früh
    frueh = s['saetze'][0][0] if s['saetze'] else 0.0  # kein Wort vor dem ersten Satz
    aus[s['nr']] = [(round(max(w.start + 0.12, frueh), 2), w.word.strip()) for q in seg for w in q.words
                    if w.word.strip(' .,!?')]
json.dump(aus, open({str(lv.TON_ORDNER / f"{v.STAMM}-{a.sprache}-worte.json")!r}, 'w'), ensure_ascii=False)
print('Wortzeiten gespeichert:', len(aus), 'Szenen')
'''
    return subprocess.run([a.whisper, '-c', skript], env={'HF_HUB_DISABLE_XET': '1', **__import__('os').environ}).returncode


def aussprache(a) -> int:
    """Strenge Sprecher-Prüfung: jeden Satz einzeln transkribieren und Wort für Wort mit dem Text vergleichen.

    Meldet jeden Satz mit abweichenden Wörtern (Text → gehört). Zahlen werden auf beiden Seiten ausgeschrieben
    verglichen. Rückgabe 1, wenn etwas auffällt – dann Ursache suchen (aussprache.json, Umformulierung), Ton neu
    erzeugen und erneut prüfen. Whisper verhört sich bei Eigennamen manchmal selbst: im Zweifel die Phoneme
    prüfen (PiperVoice.phonemize) und anhören."""
    zp = Path(a.zeitplan)
    plan = json.loads(zp.read_text(encoding='utf-8'))
    saetze = [(sz['start'] + von, sz['start'] + bis, text, sz['nr']) for sz in plan for von, bis, text in sz['saetze']]
    eingabe = Path(tempfile.mkdtemp()) / 'saetze.json'
    eingabe.write_text(json.dumps(saetze, ensure_ascii=False), encoding='utf-8')
    skript = f'''
import json, re, subprocess, difflib, numpy as np
from faster_whisper import WhisperModel
try:
    from num2words import num2words
except ImportError:
    num2words = None
SPRACHE = {a.sprache!r}
def norm(t):
    t = t.replace('–', ' ').replace('-', ' ')
    t = re.sub(r'(?<=\\d)[.,  ](?=\\d{{3}}\\b)', '', t)  # Tausenderpunkte
    if num2words:
        t = re.sub(r'\\d+(?:[.,]\\d+)?', lambda m: ' ' + num2words(float(m.group().replace(',', '.')) if
                   re.search('[.,]', m.group()) else int(m.group()), lang=SPRACHE) + ' ', t)
    t = re.sub(r'%', ' prozent ' if SPRACHE == 'de' else ' pour cent ' if SPRACHE == 'fr' else ' per cent ', t)
    return [w for w in re.sub(r"[^\\w' ]", ' ', t.lower()).split() if w]
m = WhisperModel({a.modell!r}, device='cpu', compute_type='int8')
fehler = 0
for von, bis, text, nr in json.load(open({str(eingabe)!r}, encoding='utf-8')):
    roh = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(max(0, von - 0.15)), '-t', str(bis - von + 0.3),
                          '-i', {a.ton!r}, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    seg, _ = m.transcribe(np.frombuffer(roh, np.float32), language=SPRACHE, beam_size=5)
    gehoert = ' '.join(x.text.strip() for x in seg)
    soll, ist = norm(text), norm(gehoert)
    sm = difflib.SequenceMatcher(None, soll, ist)
    diff = [(' '.join(soll[i1:i2]), ' '.join(ist[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
    if diff and sm.ratio() < {a.schwelle}:
        fehler += 1
        print(f'Szene {{nr}}, {{von:6.1f}} s  Übereinstimmung {{sm.ratio():.0%}}')
        print(f'  Text:   {{text}}')
        print(f'  gehört: {{gehoert}}')
        print('  Abweichungen: ' + '; '.join(f'„{{x}}“ → „{{y}}“' for x, y in diff))
print(f'{{len(json.load(open({str(eingabe)!r}, encoding="utf-8")))}} Sätze geprüft, {{fehler}} auffällig.')
raise SystemExit(1 if fehler else 0)
'''
    return subprocess.run([a.whisper, '-c', skript], env={'HF_HUB_DISABLE_XET': '1', **__import__('os').environ}).returncode


def _szenen_durchlaufen(v, zeiten_je_szene, aufruf) -> None:
    for sz in v.SZENEN:
        for f in zeiten_je_szene(sz):
            aufruf(sz, f)


def _abtastzeiten(sz) -> list[float]:
    z = [sz.dauer * f for f in (0.25, 0.45, 0.65, 0.85, 1.0)]
    z += [lv.T(sz, x) for x in (7.0,)] if sz.nr == 30 else []
    return z


def wortsync(a) -> int:
    """Schnitt auf Wort: Einsatzzeiten der Grafiken gegen die gesprochenen Wörter."""
    v = fassung_einrichten(a)
    de_w = lv.worte_laden('de')
    l_w = lv.worte_laden(a.sprache)
    if not l_w:
        print(f'Keine Wortzeiten für {a.sprache} (erst "worte" ausführen).')
        return 2
    anker_fehler = 0
    for sz in v.SZENEN:  # Anker, die sich nicht abbilden lassen
        bericht: list[str] = []
        lv.zeitabbildung(sz, bericht)
        for b in bericht:
            if b.startswith('Anker'):  # echte Lücke; verworfene Stützpunkte sind nur Hinweise
                anker_fehler += 1
            print(f'Szene {sz.nr:2}: {b}')
    starts: dict[int, set[float]] = {}
    ak = {'nr': 0}
    orig = (v.phase, lv.phase)

    def spion(t, start, dauer):
        starts.setdefault(ak['nr'], set()).add(round(start, 2))
        return orig[0](t, start, dauer)

    v.phase = lv.phase = spion
    try:
        for sz in v.SZENEN:
            ak['nr'] = sz.nr
            for t in _abtastzeiten(sz):
                lv.bild_zu(sz, t)
    finally:
        v.phase, lv.phase = orig
    probleme = 0
    for sz in v.SZENEN:
        woerter = l_w.get(sz.nr, [])
        sprech_von = sz.saetze[0][0] if sz.saetze else 0
        sprech_bis = sz.saetze[-1][1] if sz.saetze else sz.dauer
        for st in sorted(starts.get(sz.nr, [])):
            if st < 0.05 or st > sz.dauer:
                continue
            davor = [w for w in woerter if w[0] <= st + 0.02]
            danach = [w for w in woerter if w[0] > st + 0.02]
            wd, wn = (davor[-1] if davor else None), (danach[0] if danach else None)
            hinweis = ''
            auf_wort = wd is not None and st - wd[0] <= 0.45  # Einsatz liegt auf dem Anfang eines Wortes
            if st > sprech_bis + 0.3:
                hinweis = '  <- nach dem letzten Wort'
            elif not auf_wort and wn is not None and wn[0] - st > 0.8 and st >= sprech_von:
                hinweis = f'  <- in einer Pause, {wn[0] - st:.1f} s vor dem nächsten Wort'
            elif not auf_wort and wd is not None and st - wd[0] > 1.0 and wn is not None and wn[0] - st > 0.45:
                hinweis = f'  <- {st - wd[0]:.1f} s nach dem Anfang des letzten Wortes'
            if hinweis:
                probleme += 1
            print(f'Szene {sz.nr:2} {st:6.2f} s  {wd[1] if wd else "-":>18} | {wn[1] if wn else "-":<18}{hinweis}')
    probleme += anker_fehler
    print(f'{probleme} Hinweise zur Prüfung (Einsätze oder Anker).' if probleme else 'Alle Einsätze liegen an einem Wort.')
    return 1 if probleme else 0


def layout(a) -> int:
    """Textüberstand: Rand des Bildes, Rand der Kästen, Überdeckung von Texten."""
    from PIL import ImageDraw

    v = fassung_einrichten(a)
    aktuell = {'text': [], 'kaesten': []}
    t_orig, rb_orig, kb_orig = v.text, v.runde_box, getattr(v, 'karte_box', None)  # karte_box nicht in jedem Modul

    def text_spion(bild, xy, inhalt, f, farbe=(255, 255, 255), anker='la', deckkraft=1.0):
        if deckkraft > 0.3 and inhalt:
            aktuell['text'].append((inhalt, ImageDraw.Draw(bild).textbbox(xy, inhalt, font=f, anchor=anker)))
        return t_orig(bild, xy, inhalt, f, farbe, anker, deckkraft)

    def box_spion(c, x, y, b, h, r):
        if b >= 250 and h >= 100:
            aktuell['kaesten'].append((x, y, x + b, y + h))
        return rb_orig(c, x, y, b, h, r)

    def karte_spion(c, x, y, b, h, alpha, *rest):
        if alpha > 0.5:
            aktuell['kaesten'].append((x, y, x + b, y + h))
        return kb_orig(c, x, y, b, h, alpha, *rest)

    rr_orig = ImageDraw.ImageDraw.rounded_rectangle

    def rr_spion(self, xy, radius=0, fill=None, *args, **kw):
        if fill is not None and (len(fill) < 4 or fill[3] > 12):
            (x0, y0), (x1, y1) = (xy[0], xy[1]), (xy[2], xy[3]) if len(xy) == 4 and not hasattr(xy[0], '__len__') else xy
            if x1 - x0 >= 250 and y1 - y0 >= 100:
                aktuell['kaesten'].append((x0, y0, x1, y1))
        return rr_orig(self, xy, radius, fill, *args, **kw)

    ImageDraw.ImageDraw.rounded_rectangle = rr_spion
    v.text = lv.text = text_spion
    v.runde_box = box_spion
    if kb_orig:
        v.karte_box = karte_spion
    fehler: dict[tuple, str] = {}
    try:
        for sz in v.SZENEN:
            for t in _abtastzeiten(sz):
                aktuell['text'].clear()
                aktuell['kaesten'].clear()
                lv.bild_zu(sz, t)
                tx = list(aktuell['text'])
                for inhalt, (x0, y0, x1, y1) in tx:
                    if x0 < 30 or x1 > lv.B - 30 or y1 > lv.H - 24:
                        fehler[(sz.nr, inhalt, 'Rand')] = f'ragt über den Bildrand ({x0:.0f}..{x1:.0f} px)'
                    for kx0, ky0, kx1, ky1 in aktuell['kaesten']:
                        schnitt = x0 < kx1 and x1 > kx0 and y0 < ky1 and y1 > ky0
                        innen = x0 >= kx0 - 4 and x1 <= kx1 + 4 and y0 >= ky0 - 4 and y1 <= ky1 + 4
                        if schnitt and not innen:
                            fehler[(sz.nr, inhalt, 'Kasten')] = (
                                f'ragt über den Rand seines Kastens (Text {x0:.0f}..{x1:.0f}, Kasten {kx0:.0f}..{kx1:.0f} px)')
                for i, (n1, b1) in enumerate(tx):
                    for n2, b2 in tx[i + 1:]:
                        if b1[0] < b2[2] - 2 and b1[2] > b2[0] + 2 and b1[1] < b2[3] - 2 and b1[3] > b2[1] + 2:
                            fehler[(sz.nr, n1, 'Ueberdeckung ' + n2)] = f'überdeckt „{n2}“'
    finally:
        ImageDraw.ImageDraw.rounded_rectangle = rr_orig
        v.text = lv.text = t_orig
        v.runde_box = rb_orig
        if kb_orig:
            v.karte_box = kb_orig
    for (nr, inhalt, art), meldung in sorted(fehler.items()):
        print(f'Szene {nr:2}: „{inhalt}“ {meldung}')
    print(f'{len(fehler)} Textüberstände.' if fehler else 'Kein Text steht über.')
    return 1 if fehler else 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    u = p.add_subparsers(dest='befehl', required=True)
    s = u.add_parser('satzzahl')
    s.add_argument('--video', default='wasser')
    k = u.add_parser('kontaktbogen')
    k.add_argument('--video', default='wasser')
    k.add_argument('--sprache', default='de')
    k.add_argument('--zeit', type=float, default=7.5, help='Zeitpunkt in der Szene (s), bei Szenendauer 12 s')
    k.add_argument('--ziel', required=True)
    t = u.add_parser('timing')
    t.add_argument('--mp4', required=True)
    t.add_argument('--srt', required=True)
    t.add_argument('--suche', nargs='*')
    t.add_argument('--ziel', required=True)
    r = u.add_parser('transkript')
    r.add_argument('--mp4', required=True)
    r.add_argument('--sprache', default='de')
    r.add_argument('--whisper', default=sys.executable, help='Python mit faster-whisper')
    w = u.add_parser('worte')
    w.add_argument('--video', default='wasser')
    w.add_argument('--sprache', required=True)
    w.add_argument('--ton', required=True, help='Tonspur (wav/opus) der Sprache')
    w.add_argument('--zeitplan', required=True)
    w.add_argument('--whisper', default=sys.executable, help='Python mit faster-whisper')
    au = u.add_parser('aussprache')
    au.add_argument('--sprache', default='de')
    au.add_argument('--ton', required=True, help='Tonspur (wav/opus) der Sprache')
    au.add_argument('--zeitplan', required=True)
    au.add_argument('--whisper', default=sys.executable, help='Python mit faster-whisper (und num2words)')
    au.add_argument('--modell', default='medium', help='Whisper-Modell (medium hört Namen zuverlässiger als small)')
    au.add_argument('--schwelle', type=float, default=0.97, help='Sätze unter dieser Übereinstimmung melden')
    for name in ('wortsync', 'layout'):
        q = u.add_parser(name)
        q.add_argument('--video', default='wasser')
        q.add_argument('--sprache', default='de')
        q.add_argument('--zeitplan', help='Zeitplan der Tonspur (Standard: lernvideos/ton/<STAMM>-<sprache>-zeitplan.json)')
    a = p.parse_args()
    return {'satzzahl': satzzahl, 'kontaktbogen': kontaktbogen, 'timing': timing, 'transkript': transkript,
            'worte': worte, 'wortsync': wortsync, 'layout': layout, 'aussprache': aussprache}[a.befehl](a)


if __name__ == '__main__':
    sys.exit(main())
