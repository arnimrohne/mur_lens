---
name: lernvideo
description: Produziert aus einem Dossier der Gazet Morisyen ein vertontes Lernvideo der Reihe „Gazet Morisyen erklärt“ (DE/EN/FR) – Themenwahl, Storyboard, animierte Grafiken, Aussprache, Prüfungen, Vorschaubild, YouTube-Upload und Einbindung ins Dossier. Verwenden, wenn ein Lernvideo, Erklärvideo, Storyboard oder Themenvorschlag für ein Video gewünscht ist (z. B. „Erstelle ein Lernvideo zum Dossier Energie“, „Welches Thema als nächstes Video?“).
---

# Lernvideo „Gazet Morisyen erklärt“

Ein Lernvideo erklärt ein Dossier (`dossiers.json` auf dem Branch `zeitung-daten`) in einigen Minuten:
Sprecherstimme (Deutsch: ElevenLabs „Helmut“, EN/FR: Piper), jede Aussage eine eigene Grafik-Animation, leiser Musikteppich,
Vor- und Abspann der Sendung, Untertitel als SRT. Drei Sprachfassungen (DE, EN, FR) mit eigenem Vorschaubild.

**Fertige Videos (Referenz für Code und Stil):**

| Modul | Titel | YouTube (DE/EN/FR) |
|---|---|---|
| `sendung/lernvideos/wasser.py` | Warum auf Mauritius das Wasser knapp wird | 4UtA-XNTAlg / -Qen4qRrVa8 / 5VevmSjwUPg |
| `sendung/lernvideos/chagos.py` | Das Chagos-Archipel | 3SqoGX7-2x4 / FI0PJYwzKe8 / yGBMnBbjX_4 |

Das Wasser-Video läuft auf YouTube besonders gut: Es erklärt ein Problem, das die Zuschauer **im Alltag spüren**
(Wasser kommt nicht aus dem Hahn), mit klaren Zahlen und einer verständlichen Ursache-Wirkung-Kette.
`chagos.py` ist das aktuellere Modul (24 Szenen, Regionalkarte, gezeichnetes Vorschaubild) und der beste
Ausgangspunkt für neuen Code.

## Zusammenarbeit mit dem Menschen

- Sprache: **Deutsch**. Er arbeitet oft vom Handy mit Screenshots; Anleitungen für Web-Oberflächen Schritt für Schritt.
- **Freigaben** vor jedem nächsten Schritt: Thema/Titel → Storyboard → Pilot → volle DE-Fassung → EN → FR →
  Vorschaubilder → Upload (öffentlich) → Einbinden ins Dossier.
- Ergebnisse zum Ansehen schicken (Video, Kontaktbogen, Vorschaubild), nicht nur beschreiben.
- Rückmeldungen genau umsetzen. Probleme an der Ursache beheben, nicht umgehen (Beispiel: ein Wort, das Piper
  schlecht spricht, nicht einfach aus dem Text streichen; erst die Ursache suchen und, wenn eine Umformulierung
  nötig ist, Varianten zum Anhören vorlegen).
- Git: Arbeitsbranch laut Sitzungsvorgaben; Änderungen per PR mit Squash-Merge auf `main` (nach Freigabe),
  danach `main` in den Arbeitsbranch mergen. `zeitung-daten` nur für Datenänderungen, die der Mensch will
  (z. B. Video ins Dossier eintragen). Niemals Schlüssel oder Secrets in den Chat.

## Automatischer Modus (geplanter Auftrag „Lernvideo-Produktion“)

Der Herausgeber hat entschieden: Für jedes Dossier ohne Video entsteht das Lernvideo **vollautomatisch** – ohne
Freigaben, bis öffentlich auf YouTube und im Dossier eingebunden. **Höchstens ein Video pro Lauf.** Statt der
Freigaben gelten die Pflichtprüfungen unten; was nicht besteht, wird behoben oder der Lauf bricht ab, **bevor**
etwas hochgeladen wird. Es geht nie Ungeprüftes online.

1. **Auswahl:** in `dossiers.json` (Branch `zeitung-daten`) das älteste Dossier ohne `video` mit genug Inhalt
   (Zahlen, Chronik, Quellen). Kein passendes → Lauf endet („Kein Dossier ohne Video“). Liegt für ein Dossier schon ein
   Branch `lernvideo/<id>` ohne Merge vor, dort weitermachen statt neu anzufangen.
   **Nicht doppelt produzieren:** Zeigt ein Modul in `sendung/lernvideos/` (auf `main` oder einem anderen Branch,
   `git grep DOSSIER_URL $(git for-each-ref --format='%(refname)' refs/remotes/origin)`) per `DOSSIER_URL` auf dieses
   Dossier (auch mit `#Anker`), arbeitet schon jemand daran (z. B. der Lernvideo-Chat) → Dossier überspringen.
   Ausnahme: eigene Arbeit (Branch `lernvideo/<id>`, gemergt, aber Upload/Einbinden noch offen) → nur diese Schritte
   nachholen.
2. **Branch** `lernvideo/<dossier-id>` von `main`. Modul `sendung/lernvideos/<id>.py` nach dem Muster von `chagos.py`.
3. **Inhalt:** Storyboard (als Datei `sendung/lernvideos/<id>-storyboard.md` mit Quellen je Szene),
   Vollständigkeits-Abgleich. Zusätzlich recherchierte, belegte Inhalte zuerst ins Dossier auf `zeitung-daten`
   übernehmen (Python, `ensure_ascii=False, indent=1`, nur dieses Dossier, `stand` aktualisieren), dann ins Video.
   Neutral, nur Belegtes, jede Seite mit ihrer eigenen Position.
4. **Deutscher Ton – Prüfung mit zwei Erkennungsmodellen (Pflicht):**
   - **Stimme:** Deutsch spricht immer ElevenLabs „Helmut – Clear and Confident“ (`lernvideo.STANDARD_ELEVENLABS`,
     Tempo 1,06; Wunsch des Herausgebers vom 28.12.2026, für Dossier-Videos und Shorts). In der Cloud-Sitzung mit
     `ELEVENLABS_API_KEY=proxy-injected` aufrufen (der Proxy setzt den Schlüssel ein; nie einen Schlüssel in den Chat).
     Ein anderes Tempo nur ausnahmsweise im Modul (`ELEVENLABS_EINSTELLUNGEN`). Fehlt der Zugang, abbrechen statt mit
     Piper weiterzumachen.
   - Vorher gezielt: alle Eigennamen, Orts- und Fremdwörter, Abkürzungen, Zahlen und Daten des Textes auflisten.
     Helmut liest keine Lautschrift aus `aussprache.json`: Spricht er ein Wort falsch, im Modul eine gesprochene
     Schreibweise setzen (`ELEVENLABS_SPRECHEN = {'de': {'Cavadee': 'Kawadi', '64.000': 'vierundsechzigtausend'}}`;
     Bild und Untertitel behalten die richtige Schreibweise). Für EN/FR (Piper) die Phoneme
     (`PiperVoice.phonemize`) prüfen und fehlende Einträge in `aussprache.json` (espeak-Stil) ergänzen.
   - Tonspur mit `--nur-ton` erzeugen und **dieselbe Aufnahme zweimal prüfen**:
     `lernvideo_pruefen.py aussprache --sprache de --ton … --zeitplan …` (Whisper `medium`) und noch einmal mit
     `--modell large-v3` (auf der CPU über 10 Minuten für ein langes Video: im Hintergrund oder mit langem Timeout).
   - **Als Fehler gilt nur eine Stelle, die beide Modelle beanstanden** (derselbe Satz, dasselbe Wort oder dieselbe
     Wortgruppe). Meldet nur ein Modell eine Stelle, ist es ein Verhörer der Erkennung: Die Stimme spricht bei jedem
     Durchlauf minimal anders, und die Erkennung verhört sich jedes Mal an anderen Wörtern (Erfahrung aus Dezember
     2026: ein Modell allein kam nie auf 0).
   - Nicht als Fehler zählen, auch wenn beide Modelle sie melden: reine Schreibweisen (Zahl- und Datumsformate,
     Getrennt-/Zusammenschreibung, gleich klingende Wörter wie „alerter“/„alertez“), die Webadresse und Eigennamen,
     deren Phoneme geprüft und richtig sind.
   - Je Fehler: Ursache suchen, gesprochene Schreibweise (DE) bzw. `aussprache.json` (EN/FR) ergänzen oder Satz umformulieren, Ton neu, erneut mit
     beiden Modellen prüfen. Höchstens 4 Runden je Satz. Bleibt danach ein Fehler: nicht hochladen, abbrechen.
   - Im Bericht nennen: die behobenen Stellen und alle Stellen, die nach dieser Regel stehen geblieben sind.
   - Rhythmus: keine Sätze über ca. 25 Wörter, kein Doppelpunkt nach Lautschrift, `pause_nach` 1,2–1,6 s vor neuen
     Abschnitten.
5. **EN, FR:** gleiche Satzzahl (`satzzahl`), Ton erzeugen, `aussprache` je Sprache mit beiden Modellen (Regel wie
   DE), Eigennamen unter `en` / `fr` in `aussprache.json` ergänzen.
6. **Bild:** `layout` und `wortsync` je Sprache ohne Befund; Kontaktbogen je Sprache selbst ansehen (Überlappungen,
   deutsche Reste, Zahlformate). Vorschaubild (gezeichnet, schlicht) erzeugen und ansehen.
7. **Ablegen und mergen:** Tonspuren mit `--ton-ablegen` (`--zeitplan`), alles committen, PR nach `main`, Squash-Merge.
8. **Upload:** Workflow `lernvideo.yml` (`video=<id>`, `sprachen=de,en,fr`, `hochladen=true`, `sichtbarkeit=public`,
   `freigegebener_ton=true`) per `gh api` starten, Lauf abwarten, Protokoll prüfen (drei IDs, „Vorschaubild gesetzt“;
   bei 429 später erneut mit `nur_sichtbarkeit=true`).
9. **Einbinden:** Vorschaubilder als JPEG nach `public/bilder/lernvideo-<id>-<sprache>.jpg` (PR, Merge), dann im
   Dossier `video.youtube` und `video.vorschau` setzen (`zeitung-daten`).
10. **Bericht** (letzte Nachricht, Deutsch, kurz): Thema, drei YouTube-Links, Länge, behobene Aussprache-Stellen,
    verbleibende Auffälligkeiten, Pfad der deutschen Tonspur (`sendung/lernvideos/ton/…-de-sprecher.opus`) zum
    Nachhören. Die SRT-Dateien nicht erwähnen und nicht mitliefern.
    Bei Abbruch: woran es scheitert, was schon erledigt ist (Branch), nichts hochgeladen.

## Themenwahl (wenn der Mensch fragt, welches Video als nächstes)

Vorschläge aus den vorhandenen Dossiers und häufigen Themen der Zeitung machen, je mit kurzer Begründung:
- **Alltagsnähe**: Betrifft es viele Menschen direkt (Wasser, Strom, Preise, Löhne, Renten, Verkehr, Zyklone)?
- **Erklärbedarf**: Gibt es ein „Warum?“, das die Nachrichten nicht beantworten (Ursachen, Zusammenhänge, Geschichte)?
- **Belegbarkeit**: Hat das Dossier genug Zahlen und Quellen für Grafiken?
- **Haltbarkeit**: Bleibt das Video einige Monate richtig (Stand im Titel, siehe Datierung)?
Gibt es noch kein Dossier, zuerst eins vorschlagen (die Dossier-Recherche schreibt es, oder es wird mit dem Menschen
erstellt); das Video folgt dem Dossier, nie umgekehrt.

## Dateien und Werkzeuge

| Datei | Zweck |
|---|---|
| `sendung/lernvideo.py` | Baukasten: Zeichenhilfen (Cairo für Formen, Pillow für Texte), `Szene`, Ton, Musik, SRT, Zusammenbau |
| `sendung/lernvideos/<name>.py` | **ein Modul je Video** (Aufbau unten) |
| `sendung/lernvideo_vorschau.py` | Vorschaubild 1280×720 aus `VORSCHAU` und `VORSCHAU_FOTO` bzw. `vorschau_grafik()` |
| `sendung/lernvideo_pruefen.py` | Prüfungen: `satzzahl`, `kontaktbogen`, `timing`, `transkript`, `aussprache`, `worte`, `wortsync`, `layout` |
| `sendung/lernvideo_upload.py` | Upload direkt in den Kanal (keine Playlist), Vorschaubild, Sichtbarkeit |
| `.github/workflows/lernvideo.yml` | von Hand starten: `video`, `sprachen`, `hochladen`, `sichtbarkeit`, `nur_sichtbarkeit` |
| `sendung/aussprache.json` | Aussprache-Verzeichnis für Piper (Sendung, EN/FR der Videos): deutsch, `franzoesisch`, `englisch`, `nicht_trennen` |
| `sendung/erzeuge_sendung.py` | liefert Sprecher (`Sprecher`), Zahlen- und Datumsaussprache, `lautschrift_bereinigen`, Farben, Schriften |
| `lib/zeitung/orte.json`, `inseln.json` | Orte und Inselumrisse (Natural Earth, gemeinfrei) für Karten |
| `sendung/requirements-lernvideo.txt` | Pakete (pycairo, qrcode, mido …); System: ffmpeg, fluidsynth, fluid-soundfont-gm, libcairo2-dev |

**Einrichtung in einer frischen Sitzung:**
```
pip install -r sendung/requirements-lernvideo.txt
sudo apt-get install -y ffmpeg fluidsynth fluid-soundfont-gm libcairo2-dev   # falls nicht vorhanden
mkdir -p /tmp/stimmen && cd /tmp/stimmen && B=https://huggingface.co/rhasspy/piper-voices/resolve/main
for v in de/de_DE/thorsten/high/de_DE-thorsten-high fr/fr_FR/siwis/medium/fr_FR-siwis-medium en/en_GB/cori/high/en_GB-cori-high; do
  n=$(basename $v); curl -sfL -o $n.onnx $B/$v.onnx; curl -sfL -o $n.onnx.json $B/$v.onnx.json; done
git fetch origin zeitung-daten && git show FETCH_HEAD:dossiers.json > /tmp/dossiers.json   # aktueller Dossier-Stand
```
Für die Transkript-Prüfung faster-whisper in einer eigenen venv (`python3 -m venv /tmp/fw && /tmp/fw/bin/pip install
faster-whisper "av>=14"`); Audio notfalls per ffmpeg als 16-kHz-Array übergeben.

**Erst der Ton, dann das Bild.** `lernvideo.py` arbeitet in zwei Schritten:
1. **Tonspur:** alle Szenen am Stück sprechen (`tonspur()`). Daraus entsteht der **Zeitplan**: Beginn und Dauer jeder
   Szene, Beginn jedes Satzes. Gespeichert als `<stamm>-zeitplan.json` und `<stamm>-sprecher.wav`.
2. **Animation:** alle Szenen in einem Durchgang entlang des Zeitplans (`animation()`), mit **Überblendung**
   (`UEBERGANG`, 0,6 s) mitten in der Sprechpause zwischen zwei Szenen statt Abblende auf Schwarz.

```
cd sendung
python3 lernvideo.py --video <name> --sprache de --stimmen /tmp/stimmen --ausgabe <ordner> --nur-ton   # 1) nur Ton (MP3 + SRT) zum Probehören
python3 lernvideo.py --video <name> --sprache de --stimmen /tmp/stimmen --ausgabe <ordner>             # Ton + Bild
python3 lernvideo.py … --zeitplan <ordner>/<stamm>-zeitplan.json                                       # 2) nur Bild neu, Ton bleibt
```
`--nur 3 4` rechnet nur diese Szenen. Mit `--zeitplan` bleiben Tonspur und Untertitel exakt gleich; der Text der
Szenen darf sich dann nicht geändert haben (sonst bricht das Programm ab: Ton neu erzeugen).

**Freigegebene Tonspur ablegen:** Hat der Mensch den Ton einer Sprache freigegeben, mit `--ton-ablegen` (zusammen mit
`--nur-ton` oder `--zeitplan`, ohne `--nur`) nach `sendung/lernvideos/ton/<STAMM>-<sprache>-sprecher.opus` und
`…-zeitplan.json` legen und committen. Mit `--freigegebener-ton` (Standard im Workflow) rechnen Sitzung und Workflow
genau diese Aufnahme; fehlt sie oder weicht der Text ab, bricht der Lauf ab. Ältere Videos ohne abgelegten Ton:
Workflow mit `freigegebener_ton=false`. Nach jeder Textänderung: Ton neu erzeugen, freigeben lassen, neu ablegen.

**Rhythmus** wird im Ton festgelegt, bevor animiert wird: Pause nach jeder Szene über `Szene(…, pause_nach=1.4)`
(Standard `NACH` = 0,7 s; länger z. B. vor einem neuen Abschnitt oder nach einer wichtigen Zahl), Satzpausen kommen
aus der Sprachausgabe. Die MP3 dem Menschen zum Anhören schicken und erst nach Freigabe von Aussprache und Rhythmus
die Animation rechnen.

## Aufbau eines Video-Moduls

- Kopf: `STAMM` (Dateiname), `STAND_DATUM`, `DOSSIER_URL`.
- Szenen-Funktionen `szene_…(t, s) -> Image` (t = Sekunden in der Szene, s = `Szene` mit `satz_start(i)`).
- `SZENEN`: Liste von `Szene(nr, deutscher Sprechertext, Quelle, Funktion, …)`; die Quelle (Kurzname) erscheint oben rechts.
- `TEXTE = {'en': {nr: text}, 'fr': {…}}`: **gleiche Satzzahl und Reihenfolge** wie Deutsch (Animationen hängen an
  Satzanfängen).
- `UI = {'en': {'deutscher Bildtext': 'english'}, 'fr': {…}}`: alle Bildtexte; im Code immer `L('…')`.
- `VORSCHAU` (Titel/Untertitel je Sprache), `VORSCHAU_FOTO` (Pfad) **oder** `vorschau_grafik(breite, hoehe)`.
- `YOUTUBE` (Titel, Beschreibung, Tags je Sprache), `QUELLEN` (Liste für die Beschreibung), ggf. `FOTO_SEITE`.
- Der Abspann (Dossier-Hinweis, QR-Code) hängt an der letzten Szene (`SZENEN[-1].nr`).
- Zahlen über `zahl_de` / `prozent` (Formate je Sprache), Sprache über `lv.SPRACHE`.
- Neue Zeichenhelfer, die mehrere Videos brauchen, in `lernvideo.py` aufnehmen (z. B. `regionalkarte`,
  `entfernung_km`, `karten` mit automatisch passender Überschrift). Danach alte Videos stichprobenartig neu rendern
  und Bilder vorher/nachher vergleichen.

## Ablauf

1. **Dossier lesen** (aktueller Stand von `zeitung-daten`): kurz, warum, entwicklung, chronik, akteure, zahlen,
   grafiken, offen, quellen.
2. **Storyboard als Dokument** (Claude Docs): Titelvorschläge DE/FR/EN mit Empfehlung, Eckdaten, Abschnitt
   „Datierung und neue Fassungen“, Tabelle `Nr. | Zeit | Sprechertext | Grafik-Animation | Quelle`, Quellen,
   nächste Schritte.
3. **Vollständigkeits-Abgleich** (unten), dem Menschen nennen, was ergänzt wurde; Freigabe einholen.
4. **Ton zuerst**: Sprechertexte schreiben, mit `--nur-ton` die ganze DE-Tonspur erzeugen, Transkript prüfen,
   MP3 schicken. Aussprache und Rhythmus (`pause_nach`) korrigieren, bis der Mensch den Ton freigibt.
   Freigegebenen Ton mit `--ton-ablegen` ins Repository legen.
5. **Pilot**: Vorspann und Szenen 1–5 entlang des freigegebenen Zeitplans animieren (`--zeitplan`), prüfen,
   schicken, Rückmeldung einarbeiten.
6. **Alle Szenen** animieren, Kontaktbogen prüfen, volles DE-Video schicken.
7. **Korrekturen** (Timing, Darstellung; Bild neu mit `--zeitplan`), erneut prüfen und schicken.
8. **EN, dann FR**: je zuerst Ton (`--nur-ton`, Transkript), dann Bild; Texte und `UI`, `ANKER` (EN/FR-Spalte),
   Wortzeiten (`worte`), Pflichtprüfung `layout` + `wortsync` (siehe Prüfungen), erst dann schicken.
9. **Vorschaubilder** DE/EN/FR schicken.
10. **Merge und Upload** über den Workflow (nach Freigabe; abgelegte Tonspuren mit committen), Videos gehen direkt **öffentlich** online
   (Google-Prüfung abgeschlossen; deshalb erst hochladen, wenn alle Sprachfassungen freigegeben sind).
   Die SRT-Dateien nicht mitliefern (der Herausgeber braucht sie nicht).
11. **Sichtbarkeit nachträglich ändern** nur auf Wunsch (`nur_sichtbarkeit=true`, z. B. `sichtbarkeit=private`).
12. **Ins Dossier einbinden** (nach Freigabe): Vorschaubilder als JPEG nach `public/bilder/lernvideo-<name>-<sprache>.jpg`
    (PR auf main), dann im Dossier auf `zeitung-daten`:
    `"video": {"youtube": {"de": "<id>", "en": "<id>", "fr": "<id>"}, "vorschau": {"de": "/bilder/…", …}}`
    (Datei mit Python bearbeiten, `json.dump(..., ensure_ascii=False, indent=1)`, nichts sonst ändern).
    Die Seite zeigt das Video in der gewählten Sprache mit Zwei-Klick-Einbettung (youtube-nocookie).

## Vollständigkeits-Abgleich (vor dem Pilot und vor der Produktion)

- **Alles erfasst?** Jeden Dossier-Abschnitt mit dem Storyboard abgleichen. Fehlt eine belegte Aussage, wird sie
  eine Szene, oder der Verzicht wird begründet.
- **Alles belegt?** Jede Zahl und Aussage braucht eine Quelle aus dem Dossier. Neues aus anderen Quellen (Seite
  selbst öffnen) kommt zuerst ins Dossier (nur mit Freigabe), damit Video und Dossier übereinstimmen.
- **Widersprüche offen benennen**: unterschiedliche Zahlen getrennt zeigen, im Storyboard vermerken.
- **Neutralität** bei politischen Themen: jede Seite mit eigener belegter Position, ohne Wertung; Betroffene
  (z. B. Vertriebene) mit belegten Aussagen zu Wort kommen lassen.
- **Länge folgt dem Inhalt**: nichts auffüllen, nichts Belegtes weglassen.
- Grafiken zeigen nur Zahlen aus den Quellen; ohne Einzelwerte nur die Tendenz.

## Datierung

Ein YouTube-Video lässt sich nicht ergänzen: Titelkarte und Abspann zeigen den Stand, gesprochen wird
„Stand: Ende <Monat> <Jahr>“, der YouTube-Titel nennt den Monat. Neue Fassung nur bei gravierenden Änderungen;
die alte bleibt online und verweist auf die neue.

## Gestaltung (bewährt)

- Navy-Verlauf der Sendung, Mint für Wasser/Positives, Rot für Warnung/Hervorhebung, Schriften der Sendung,
  Kopfzeile „GAZET MORISYEN ERKLÄRT“ links, „Quelle: …“ rechts, Flaggenlinie unten.
- **Eine Aussage = eine Grafik.** Elemente bauen sich in 0,4–1,5 s auf und hängen am **Satzanfang**
  (`s.satz_start(i)`), nicht an festen Sekunden. Die Animation folgt dem Ton, nie umgekehrt.
- **Übergänge:** Szenen überblenden ineinander (in der Sprechpause). Damit das ruhig wirkt, steht die Grafik am
  Szenenende fertig da; wiederkehrende Elemente (z. B. Karte) möglichst an derselben Stelle wie in der nächsten Szene
  zeichnen, dann wirkt der Wechsel wie eine Fortsetzung. `zeichne(t)` muss auch für t etwas über `s.dauer` hinaus
  ein sinnvolles Bild liefern (Überblendung).
- Zustände nicht nur über Farbe zeigen (z. B. Schieber mit Handrad).
- Kästen und Beschriftungen dürfen nicht überlaufen oder auf Pfeilen/Linien sitzen: lange Texte (vor allem FR)
  umbrechen oder Schrift verkleinern; im Kontaktbogen jeder Sprache prüfen.
- Karten: `regionalkarte()` für den westlichen Indischen Ozean, Insel-Piktogramme aus `inseln.json`; Ortsnamen mit
  Hinweislinien, wenn sie dicht liegen; fehlende Orte in `orte.json` ergänzen (Lage vorher prüfen).
- Fotos nur mit freier Lizenz (Wikimedia Commons) und Bildnachweis im Bild und in der Beschreibung.
- Abspann: gazet.morisyen.de, Dossier mit Stand, QR-Code zur Dossier-Seite, danach Abspann-Folie der Sendung.
- Untertitel **nicht** einbrennen (SRT für YouTube). Musikteppich etwa 20 dB unter der Stimme.

**Vorschaubild:** links groß der Titel, rechts ein Foto oder eine gezeichnete Grafik, die das Thema auf einen Blick
zeigt (Chagos: Mauritius als Umriss im gestrichelten Rahmen, Diego Garcia als roter Punkt mittig im Rahmen).
Schlicht halten; heikle Symbole (z. B. Militär) nur nach Rücksprache – beim Chagos-Video wurde eine Landebahn wieder
entfernt.

## Prüfungen (jede Runde)

```
cd sendung
python3 lernvideo_pruefen.py satzzahl --video <name>
python3 lernvideo_pruefen.py kontaktbogen --video <name> --sprache en --ziel bogen-en.png   # ansehen!
python3 lernvideo_pruefen.py timing --mp4 <video> --srt <srt> --ziel timing.png --suche "<Satzanfang>" …
python3 lernvideo_pruefen.py transkript --mp4 <video> --sprache de --whisper /tmp/fw/bin/python
```
- Kontaktbogen jeder Sprache: abgeschnittene/überlappende Texte, noch deutsche Wörter, Zahlformat
  (de 92,2 / en 92.2 / fr 92,2; „44 %“ vs. „44%“).
- Timing: Element 0,3 s vor dem Satz noch nicht da, 1,2 s danach sichtbar.
- Transkript: Namen, Zahlen, Daten, Fremdwörter. Whisper verhört sich bei Eigennamen; im Zweifel die Phoneme prüfen
  (`PiperVoice.phonemize`) und dem Menschen kurze Hörproben (einzelne Sätze als WAV/MP4) schicken.

### Pflichtprüfung vor jedem Review, für jede Sprache (Wunsch des Menschen)

Vor jedem Video, das dem Menschen zum Review geschickt wird, in **jeder** Sprache:
```
cd sendung
python3 lernvideo_pruefen.py layout   --video <name> --sprache <de|en|fr> [--zeitplan <zeitplan.json>]
python3 lernvideo_pruefen.py wortsync --video <name> --sprache <de|en|fr> [--zeitplan <zeitplan.json>]
```
- **layout** (Textüberstand): Text über dem Bildrand, über dem Rand seines Kastens (Karten, runde Boxen, PIL-Kästen),
  sich überdeckende Texte. Muss „Kein Text steht über.“ melden. Lange Titel mit `passend(…)` (schrumpft die Schrift)
  oder Umbruch (`es.umbrechen`) lösen, nie nur für Deutsch prüfen: EN/FR sind länger.
- **wortsync** (Schnitt auf Wort): Jeder Einsatz einer Grafik wird mit dem gesprochenen Wort verglichen. Meldet
  Einsätze in einer Sprechpause, Wort-Anker, die sich nicht finden lassen, und verworfene Stützpunkte. Ziel:
  „0 Hinweise“. Danach die Liste (Wort vor/nach dem Einsatz) kurz durchsehen, ob Deutsch und Fassung dasselbe Wort
  meinen.
- **Einsatzzeiten** stehen im Modul nur einmal, an der deutschen Tonspur: immer `phase(t, T(s, <Sekunden>), …)`, nie
  eine nackte Zahl. `lernvideo.T` bildet über Satzgrenzen und `ANKER` (deutsches, englisches, französisches Wort je
  Szene) auf die Wörter der anderen Sprache ab. Reihenfolge der Wörter im EN/FR-Text wie im Deutschen halten (sonst
  meldet wortsync „Anker nicht gefunden“) oder den Anker weglassen.
- **Wortzeiten** je Sprache aus der freigegebenen Tonspur erzeugen und mit committen (danach ist alles ohne
  Spracherkennung reproduzierbar, auch im Workflow):
  `python3 lernvideo_pruefen.py worte --video <name> --sprache <s> --ton <sprecher.wav|opus> --zeitplan <zeitplan.json>
  --whisper /tmp/fw/bin/python` → `lernvideos/ton/<STAMM>-<s>-worte.json`. Nach jeder Änderung am Ton neu.
- Die Spracherkennung liefert je Lauf leicht andere Wörter; Anker nie auf Eigennamen setzen, die sie verhört.

## Aussprache (Stolperfallen)

- Deutsch (Helmut, ElevenLabs): Lautschrift wirkt nicht. Falsch gesprochene Wörter über `ELEVENLABS_SPRECHEN` im
  Modul lösen; Zahlen, die er falsch liest, ausgeschrieben übergeben. Die Punkte unten gelten für Piper (EN/FR).

- Lautschrift in `aussprache.json` nur im **espeak-Stil**, wie die Stimme trainiert wurde (`r` statt `ʁ`; z. B.
  „Tarife“ `[[ tarˈiːfə ]]`, „Großbritannien“ `[[ ɡrˈoːsbritˈaniən ]]`). Vorher mit `PiperVoice.phonemize` vergleichen.
- `lautschrift_bereinigen()` (in `erzeuge_sendung.py`) zerlegt Zeichen wie „ç“ (NFD), weil das zusammengesetzte
  Zeichen im Training nicht vorkam (klang abgehackt), und hält ein Komma direkt nach `]]` im Block, weil Piper sonst
  Komma und Pause verschluckt.
- **Kein Doppelpunkt direkt nach Lautschrift**: Piper liest ihn in EN/FR als „colon“ vor – Komma verwenden.
- Satztrennung: „26. November“ ist kein Satzende (`saetze_trennen` beachtet das).
- Wortfugen-Trennung zerlegt Fremdwörter („Ser Vice“): Lautschrift-Eintrag oder `nicht_trennen`.
- Eigennamen je Sprache eintragen (deutsch, `franzoesisch`, `englisch`), z. B. Jugnauth, Ramgoolam, Diego Garcia,
  Chagos, London, Malediven.
- Grenzen der Stimme offen sagen: Manche Wörter (z. B. „nordöstlich“) klingen trotz Lautschrift nicht perfekt;
  dann Varianten zum Anhören anbieten und den Menschen entscheiden lassen.
- Webadresse wird gesprochen als „gazet punkt/dot/point morisyen punkt/dot/point D E“.

## Upload und YouTube

- Workflow „Lernvideo“: `video=<name>`, `sprachen=de,en,fr`, `hochladen=true`. Videos öffentlich (Standard `sichtbarkeit=public`), Kategorie Bildung,
  synthetische Inhalte markiert, keine Playlist; vorhandene Titel werden übersprungen.
- **Untertitel:** Der Workflow lädt keine Untertitel hoch (der Upload per API bräuchte `youtube.force-ssl`, das dem
  Zugang fehlt), und die SRT-Dateien werden dem Herausgeber nicht mitgeliefert (Entscheidung vom 26.12.2026). Sie
  entstehen weiter beim Rendern und liegen im Artefakt `lernvideo-<name>` des Laufs, falls sie doch gebraucht werden.
- Videos löschen (nur auf ausdrücklichen Wunsch des Herausgebers, endgültig): erst mit `nur_sichtbarkeit=true` und
  `sichtbarkeit=private` auf privat stellen, dann den Workflow mit `loeschen=<id>,<id>` starten. Das Skript löscht nur
  Videos, die auf privat stehen.
- Sichtbarkeit nachträglich ändern: `nur_sichtbarkeit=true` mit `sichtbarkeit=…` (rendert nicht, lädt nichts neu, setzt
  Sichtbarkeit und Vorschaubild).
- **YouTube-Upload-Limit** (HTTP 400 `uploadLimitExceeded`): Der Kanal darf nur etwa 10 Videos in 24 Stunden
  hochladen, gezählt pro Kalendertag (Neustart um Mitternacht US-Westküste = 12:00 Uhr Mauritius); die
  Nachrichtensendung braucht mittwochs und freitags je 3 (Upload gegen 22:30 Uhr Mauritius). Deshalb **jede
  Fassung nur einmal hochladen** – Probeläufe ohne Upload (`hochladen=false`). Bei diesem Fehler nicht wiederholen,
  sondern im Bericht melden; der nächste Lauf startet den Workflow erneut (schon hochgeladene Titel werden
  übersprungen) und bindet das Video danach ins Dossier ein.
- **YouTube-Limit für Vorschaubilder** (HTTP 429 „uploaded too many thumbnails recently“): einige Stunden warten und
  mit `nur_sichtbarkeit=true` erneut setzen; ggf. eine Erinnerung für später anlegen.
- Workflows über `gh api` starten: `gh api -X POST repos/arnimrohne/mur_lens/actions/workflows/lernvideo.yml/dispatches
  -f ref=main -f 'inputs[video]=<name>' -f 'inputs[sprachen]=de,en,fr' -f 'inputs[hochladen]=true'`;
  Lauf und Protokoll mit `gh api …/actions/runs`, `…/runs/<id>/jobs`, `…/jobs/<id>/logs` prüfen.
