# Handoff: Dreiblatt

Stand: 22.12.2026 (Wien). Diese Datei reicht, um ohne den alten Chat weiterzuarbeiten.
Sie ist öffentlich: keine Namen, privaten E-Mails, Zugangswörter oder Angaben zur Zielperson eintragen.

## 1. Ziel
Private, kostenlose News-Web-App für iPhone und Windows-PC, genutzt von zwei Personen.
Drei Ausgaben am Tag: 8, 14 und 20 Uhr (Wien). Leitsatz: "Ich möchte einfach up to date sein mit dem, was so passiert."

- App: https://yestonju.github.io/newsapp/
- Repo: https://github.com/Yestonju/newsapp (öffentlich), Arbeitszweig `bau`, live ist `main`
- Läufe: https://github.com/Yestonju/newsapp/actions/workflows/news.yml

## 2. Stand

**Fertig und online:** alle Aufgaben 1 bis 8 aus `docs/PLAN.md`. Offen ist nur Aufgabe 9 (Abnahme).

| Datum | Was | Ergebnis |
|---|---|---|
| 16.12., 19:31 | Ausgabe 20 Uhr, Start von Hand | online, KI-Teil 38 Minuten |
| 17.12., 6:43 und 7:28 | automatische Starts | **von GitHub ausgelassen**, kein Lauf entstanden |
| 17.12., 8:49 | Ausgabe 8 Uhr, Start von Hand | gebaut (40 Minuten), Veröffentlichen scheiterte, danach nachgeholt, online |

**17. bis 22.12.:** GitHub startete alle Läufe 3 bis 6 Stunden zu spät. 14 und 20 Uhr erschienen täglich, die 8-Uhr-Ausgabe
seit dem 17.12. nie. Deshalb seit 22.12. stündliche Starts und neue Grenzen (siehe unten).
**Am 22.12. kam seit 2:21 Uhr kein einziger geplanter Start an**, auch nicht nach der Umstellung (Stand 16:45 Uhr).
Deshalb gibt es zwei Wege (Entscheidung des Auftraggebers, 22.12.):
- **Sicherer Weg, wenn der PC an ist:** Die Windows-Aufgabe "Dreiblatt Ausgaben" prüft um 8:00, 12:50 und 18:50 Uhr
  und nach der Anmeldung, ob eine fällige Ausgabe fehlt (öfter will der Auftraggeber nicht). Verpasste Zeiten holt
  Windows nach. Fehlt sie, startet die Aufgabe sie mit `werkzeuge/ausgabe-starten.ps1 -NurWennNoetig`.
  Das Skript lädt einen leeren Commit in den Zweig `start` hoch, `start.yml` startet daraufhin "News" auf `main`.
  Kein Token nötig. Protokoll: `werkzeuge/ausgabe-starten.log` (nicht im Repo).
- **Auffangnetz, wenn der PC aus ist:** der stündliche Zeitplan von GitHub in `news.yml`, oft um Stunden verspätet.

**Neu am 22.12.: ganze Artikel offline.** Feld `volltext` in `sources.json`, `fetcher/volltext.py`, Leseansicht
`app/js/lesen.js`, "Teilen und in Leseliste sichern" (nur iPhone) über das Teilen-Menü, Speicherstand im Fuß der App.
Die Nutzerin mag App und Design. Sie hat oft keine mobilen Daten, Offline-Lesen ist ihr wichtigster Wunsch.

Tests beim letzten Commit: Python und Node ohne Fehler.

## 3. Nächste Schritte
1. **Prüfen, ob die 8-Uhr-Ausgabe jetzt täglich vor 8 Uhr erscheint.** Abfrage ohne Anmeldung:
   `https://api.github.com/repos/Yestonju/newsapp/actions/runs?event=schedule`.
2. **Fehlt eine Ausgabe:** zuerst `werkzeuge/ausgabe-starten.log` lesen. Sofort starten:
   `powershell -ExecutionPolicy Bypass -File werkzeuge\ausgabe-starten.ps1`
3. **iPhone-Test durch den Auftraggeber:** Start über das Icon ohne Safari-Leiste; Zugangswort nur einmal nötig;
   Notiz bleibt nach dem Schließen; Ausgabe im Flugmodus lesbar; Tastatur verdeckt "Alles kopieren" nicht.
   Er schrieb einmal nur "failed". Gemeint war sehr wahrscheinlich der rote Lauf, nicht das iPhone.
4. **3 Tage beobachten:** alle 9 Ausgaben ohne Eingriff, dazu die Zeile "Volltexte: x von y" im Protokoll.
5. Danach die Notizen aus der App als Feedback auswerten, wenn der Auftraggeber sie schickt.

### Ausgabe von Hand nachholen
GitHub, Actions, "News", "Run workflow", Zweig `main`. Der Auftraggeber muss dafür angemeldet sein.
Die Uhrzeit bestimmt die Ausgabe: 5:00 bis 11:59 ist 8 Uhr, 12:00 bis 17:59 ist 14 Uhr, 18:00 bis 4:59 ist 20 Uhr. Dauer etwa 45 Minuten.

## 4. Entscheidungen des Auftraggebers
- Web-App mit GitHub, **0 € Kosten**, das iPhone braucht keinen laufenden PC.
- Name: **Dreiblatt**. Ordner, Repo und Webadresse heißen weiter `newsapp`.
- Design nach `docs/entwurf.html`: dunkles Holzbraun statt Schwarz, eckig, Zeitung, nichts Werbliches.
- Titelseite mit Medizin, Psychologie, Wissenschaft, Weltpolitik, dazu "Außerdem wichtig" aus den übrigen Bereichen.
- 18 Bereiche mit Icon-Knöpfen, keine Knöpfe für einzelne Firmen.
- **Privat:** News verschlüsselt, lesbar nur mit Zugangswort. Dafür mehr Quellen, plus frei lizenzierte.
- **Die KI ändert nur Überschriften.** Der Text darunter bleibt original, auch englisch. Werbung fliegt überall raus.
- Verbotene Quellen nicht über Umwege holen (Browser, Yahoo). Stattdessen Liste "Direkt lesen", passend zum Bereich.
- Der Standard: Die Drittel-Grenze gilt für Titelseite und ganze Ausgabe, **nicht** je Bereich.
- Notizen nur auf dem Gerät, mit "Alles kopieren". Sie beeinflussen die App nicht.
- `HANDOFF.md` statt `NOTES.md`. Jede neue Anfrage als Aufforderung mit 1-2 Zeilen in `docs/anforderungen.txt`.
- **Antigravity (`agy`) nur, wenn er es in der Aufgabe ausdrücklich verlangt.** Sonst Sonnet-5.6-Subagenten.
- Bauen mit Subagenten, aber gut verteilt: parallel, wo Dateien getrennt sind. Kleine Korrekturen mit Tests selbst
  prüfen, einen zweiten Prüfer nur bei Sicherheit, Quellenrechten und Datenverlust.
- Hochladen von Code und Planung ins öffentliche Repo ist erlaubt. Lesbare News nie.

**Antworten an den Auftraggeber:** Deutsch, direkt, kurz, ohne Fachwörter. Ergebnis zuerst, nummerierte Schritte,
höchstens eine Frage am Ende mit klarer Empfehlung. Probleme offen sagen.

## 5. So funktioniert es
1. `news.yml` startet (Zeitplan oder Hand). Gibt es die Ausgabe schon, endet der Bau sofort.
2. `node fetcher/krypto.mjs entschluesseln`: frühere Ausgaben aus `app/data/` nach `ausgabe/` (lesbar, in `.gitignore`).
3. Ollama lädt `gemma4:12b` (aus dem Cache, 8 GB).
4. `python -m fetcher.main`: 57 Feeds lesen, filtern, Doppeltes entfernen, KI-Überschriften, Ausgabe bauen.
5. `node fetcher/krypto.mjs verschluesseln`: nach `app/data/<JJJJ-MM-TT-08|14|20>.json`.
6. Commit `news: <Ausgabe>` auf `main`, danach veröffentlicht ein zweiter Job `app/` auf GitHub Pages.

Scheitert Programm oder Verschlüsselung, wird nichts committet und die alte Ausgabe bleibt online. Fehlt nur die KI,
entsteht die Ausgabe ohne sie: Dann fehlen die meisten englischen Meldungen, vor allem Psychologie.

### Wichtige Werte
| Wert | Wo |
|---|---|
| Starts jede Stunde um :17, dazu 0 bis 7 Uhr um :47. Ist die Ausgabe da, endet der Lauf nach etwa 1 Minute | `news.yml`, geprüft in `tests/test_workflow.py` |
| Ganzer Artikel ab 120 Wörtern, höchstens 80.000 Zeichen, 130 Seiten, 5 Minuten | `fetcher/volltext.py` |
| Modell `gemma4:12b`, KI-Zeit 50 Minuten (`NEWS_MAX_MINUTEN`), Bau-Job 90 Minuten | `news.yml` |
| 300 Sekunden je KI-Aufruf | `fetcher/texte.py` |
| höchstens 60 KI-Aufrufe, nach 3 Fehlern in Folge ohne KI weiter | `fetcher/main.py` |
| 24 Stunden Alter, 3 Tage bei Medizin, Gesellschaft, Kultur, 7 Tage bei Ernährung, Bildung, Geschichte, Psychologie, Umwelt, Weltraum | `fetcher/auswahl.py` |
| 8 Meldungen je Bereich, Ausgaben 7 Tage behalten | `fetcher/ausgabe.py` |
| "Veraltet"-Hinweis nach 14 Stunden | `app/js/logik.js` |

### Verschlüsselung
- AES-256-GCM, Schlüssel aus dem Zugangswort mit PBKDF2-SHA-256 und 600.000 Runden, Ausgabe-Name als Zusatzdaten.
- Das Zugangswort steht nur als GitHub-Secret `ZUGANGSWORT` und beim Auftraggeber. Er hat es selbst erzeugt und
  eingetragen. Es ist hier nicht bekannt. **Nie danach fragen, es nie ausgeben lassen.**
- `app/data/schluessel.json` (Salt und Prüfwert) **nie ändern oder löschen**, sonst sind alle Ausgaben unlesbar.
- Verschlüsselte alte Ausgaben bleiben für immer in der Git-Historie. Wird das Wort bekannt, sind sie alle lesbar.
- Wechsel des Zugangsworts ist nicht eingebaut. Er hieße: neues Secret, `app/data/` leeren, auf allen Geräten neu eingeben.
- `verschluesseln` stoppt, wenn in `ausgabe/` eine Ausgabe fehlt, die jünger als 7 Tage ist. Das ist Absicht.

### App
- Reines HTML, CSS und JavaScript in `app/`, kein Build, strenge Content-Security-Policy, Texte nur über `textContent`.
- **Jede Änderung in `app/` braucht einen neuen `VERSION`-Wert in `app/sw.js`.** Ein Node-Test nennt den richtigen Wert.
- Ein neues App-Modul muss in die Dateiliste in `app/sw.js`, auch das prüft ein Test.
- Doppelklick auf `index.html` funktioniert nicht, die App braucht eine Webadresse oder einen lokalen Server.
- iPhone: ab iOS 16.4. Safari und Home-Bildschirm-App haben getrennte Speicher, daher Zugangswort und Notizen nur
  in der App vom Home-Bildschirm eingeben.

## 6. Quellen
57 Feeds (seit 22.12.2026, davor 41). Vollständige Prüfung mit Zitaten: `docs/QUELLEN.md`. Das ist Recherche, keine Rechtsberatung.

- `"ki": true`: KI darf die Überschrift bearbeiten. `"ki": false` oder fehlend: alles genau wie im Feed.
- `"max_anteil": 0.33`: nur bei den 8 Feeds von Der Standard.
- Neue Quellen brauchen eine klare Erlaubnis. Sperren (401, 403, robots.txt) nie umgehen.

**Draußen, mit Grund:** BBC (verbietet Auslesen des Feeds), Guardian (Bots, Datenbanken, KI), ZEIT und The Decoder
(robots.txt), ScienceDaily (Speichern, Ändern), MIT Technology Review (automatische Abrufe, Speichern), ProPublica
(automatische Übernahme), bpb (Lizenz je Beitrag unklar), arXiv (rohe Studientitel).

**Restrisiken:** Der Standard erlaubt RSS-Elemente für Links, nennt aber keinen App-Abruf. Sicher wäre nur eine
schriftliche Erlaubnis des Verlags. 9 Anbieter sind "unklar", vor allem zur KI.

**Testlauf am 22.12.2026 ohne KI:** 121 von 137 Meldungen mit ganzem Artikel, alle 18 Bereiche gefüllt. Sport hat nur die Sportschau. Der Bereich KI hat keinen eigenen Feed,
er wird aus Technik-Meldungen per Stichwort gefüllt. "Inland" bedeutet Österreich, das ist eine nie widersprochene Annahme.

## 7. KI-Modell
Fünf freie Modelle mit 30 Testmeldungen verglichen, zwei Runden. Berichte im Zweig `modelltest-ergebnis`.

| Modell | Urteil | Zeit für 60 |
|---|---|---|
| **gemma4:12b** | gewählt: kein inhaltlicher Fehler gefunden, etwa 29 von 30 gutes Deutsch | 42 Min. |
| ministral-3:14b | eine falsche Aussage, ein falscher Fachbegriff, sonst gut | 24 Min. |
| gemma4:e2b | schnell, aber holpriges Deutsch | 5 Min. |
| qwen3:8b | verdrehte 3 Meldungen | 19 Min. |
| granite4.2:3b | ließ etwa 9 Titel englisch | 10 Min. |

Verworfen: GitHub Models (seit 30.07.2026 eingestellt), Gemini kostenlos (Bedingungen für die EU unklar).
Neuer Test: Code in einen Zweig `modelltest` hochladen, er startet dann von selbst.

## 8. Entscheidungen des Agenten
Diese Punkte hat der Auftraggeber nicht selbst festgelegt. Er kann sie ändern.
- **Doppelte Meldungen:** Zusammengelegt wird nur, wenn sich Titel nicht widersprechen können. Folge: Dasselbe Ereignis
  kann zweimal erscheinen. Der Grund: Vorher verschwanden verschiedene Meldungen.
- **Ohne KI-Bewertung** gilt Wichtigkeit 3, damit "Außerdem wichtig" gefüllt wird. Die Reihung ist dann schwächer.
- **KI-Zeit 50 statt 40 Minuten**, weil das beste Modell 42 braucht. Eine Ausgabe kann dadurch später kommen.
- **Überschriften wiederverwenden** nur, wenn Originaltitel und Text unverändert sind.
- **EU-Kommission** darf mit KI bearbeitet werden, geschlossen aus ihrem Beschluss zur Weiterverwendung.
- **Öffentlich lesbar** sind nur `index.json` (Namen der Ausgaben), Code, Planung und Quellenliste.
- **Testdaten** im Repo nur aus freien oder selbst geschriebenen Texten, mit Autor und Lizenz.

## 9. Bekannte Grenzen
- Das iPhone lädt Web-Apps nicht im Hintergrund. Die App muss einmal mit Internet geöffnet werden, dann speichert sie.
- Nicht jede Meldung hat den ganzen Artikel. Bilder, Tabellen und Videos fehlen darin.
- GitHub kann Starts verzögern oder auslassen und schaltet Zeitpläne nach 60 Tagen ohne Aktivität ab. Ob die
  `news:`-Commits als Aktivität zählen, sagt GitHub nicht eindeutig.
- Nichts ist bisher bestätigt auf einem echten iPhone oder in Safari getestet.
- Die Zahlenprüfung findet falsche Zahlen, Größenordnungen und Brüche, aber keine vertauschten Aussagen
  ("stieg" statt "fiel") und keine richtige Zahl an falscher Stelle.
- Sehr kurze Titel wie "Brand zerstört Lagerhalle" können mit "... in Linz" zusammengelegt werden.
- Seltene Formen wie "every other", "one in a hundred", "$4mn" oder "20k" führen zu verworfenen Überschriften.
- Ohne KI gelten Titel mit "!" oder Wörtern wie "Schock" als reißerisch und entfallen.
- Französische EU-Meldungen würden ohne Sprachhinweis erscheinen, bisher kam keine vor.
- Ungewöhnliche E-Mail-Schreibweisen im Autorenfeld werden nicht entfernt. Das Feld ist nur verschlüsselt gespeichert.
- Der BMJ-Feed lieferte zeitweise 0 Meldungen, scinexx einmal Fehler 500. Spätere Läufe meldeten keinen Ausfall.
- Frühere Testdaten ohne Autorennamen stehen noch in der öffentlichen Git-Historie.
- Im Themen-Tab fehlt "Direkt lesen" bei Inland und Sport, weil keine Seite passt.

## 10. Arbeiten am Projekt
1. `git pull` vor jeder Arbeit, GitHub committet selbst dreimal am Tag.
2. Auf `bau` arbeiten, Tests zuerst.
3. Alle Tests (PowerShell):
   ```powershell
   python -m unittest discover -s tests
   node --test "tests/*.test.mjs"
   ```
4. Commit, dann `bau` nach `main` hochladen: `git push origin bau:main bau`. Änderungen in `app/` oder `news.yml` gehen
   damit sofort online. `HANDOFF.md` nach jedem größeren Schritt mit aktualisieren.
5. Commits mit `news:` macht nur GitHub.

- Windows, PowerShell 5.1, Python 3.11, Node 24, keine Zusatzpakete. `gh` und Ollama sind auf dem PC nicht installiert.
- Die Anmeldung zum Hochladen ist im Git Credential Manager gespeichert. Die Git-Identität ist im Repo neutral gesetzt.
- Lokale Arbeitsprotokolle und Prüfberichte liegen in `.superpowers/sdd/PLAN/` (nicht im Repo, kann gelöscht werden).

### Lokale Vorschau
Braucht eine lesbare Ausgabe in `ausgabe/` und ein erfundenes Zugangswort, nie das echte:
```powershell
$v = "$env:TEMP\vorschau\newsapp"; New-Item -ItemType Directory -Force $v | Out-Null; Copy-Item app\* $v -Recurse -Force
Remove-Item "$v\data" -Recurse -Force -ErrorAction SilentlyContinue
$env:ZUGANGSWORT = "fünf erfundene wörter zum testen"; node fetcher\krypto.mjs verschluesseln --ausgabe ausgabe --daten "$v\data"
python -m http.server 8792 --bind 127.0.0.1 --directory "$env:TEMP\vorschau"
```
Dann http://127.0.0.1:8792/newsapp/ öffnen.

## 11. Wichtige Dateien
| Datei | Zweck |
|---|---|
| `docs/anforderungen.txt` | alle Wünsche als kurze Aufforderungen |
| `docs/SPEC.md`, `docs/PLAN.md` | was gebaut wurde und in welchen Aufgaben |
| `docs/QUELLEN.md`, `fetcher/sources.json` | Bedingungen und Liste der Quellen |
| `fetcher/feeds.py` | Feeds lesen, Sprache, Autor, Lizenz |
| `fetcher/auswahl.py`, `fetcher/ausgabe.py` | Auswahl und Aufbau der Ausgabe |
| `fetcher/texte.py` | KI-Anweisung, Prüfung von Zahlen und reißerischen Titeln |
| `fetcher/volltext.py` | ganze Artikel aus Feed oder Seite, Beiwerk entfernen |
| `fetcher/main.py`, `fetcher/krypto.mjs` | Ablauf, Verschlüsselung |
| `app/js/app.js`, `daten.js`, `speicher.js` | Start, Laden, Schlüssel im Gerät |
| `app/js/ansicht.js`, `lesen.js`, `logik.js`, `notizen.js` | Anzeige, Leseansicht, reine Funktionen, Notizen |
| `app/sw.js`, `app/js/offline.js` | Offline-Funktion |
| `.github/workflows/news.yml`, `modelltest.yml` | täglicher Betrieb, Modellvergleich |
| `.github/workflows/start.yml`, `werkzeuge/ausgabe-starten.ps1` | Ausgabe sofort vom PC aus starten |
