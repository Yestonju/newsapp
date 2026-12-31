# Handoff: Dreiblatt

Stand: 31.12.2026 (Wien). Diese Datei reicht, um ohne den alten Chat weiterzuarbeiten.
Sie ist öffentlich: keine Namen, privaten E-Mails, Zugangswörter oder Angaben zur Zielperson eintragen.

## 1. Ziel
Private, kostenlose News-Web-App für iPhone und Windows-PC, genutzt von zwei Personen.
Drei Ausgaben am Tag: 8, 14 und 20 Uhr (Wien). Leitsatz: "Ich möchte einfach up to date sein mit dem, was so passiert."

- App: https://yestonju.github.io/newsapp/
- Repo: https://github.com/Yestonju/newsapp (öffentlich), Arbeitszweig `bau`, live ist `main`
- Läufe: https://github.com/Yestonju/newsapp/actions/workflows/news.yml

## 2. Stand (31.12.2026, vormittags)

**Online und in Benutzung.** Die Nutzerin mag App und Design. Sie hat oft keine mobilen Daten, Offline-Lesen ist ihr
wichtigster Wunsch. Seit dem 22.12. wurde am Code nichts geändert, seitdem kamen nur automatische Ausgaben dazu.

**Ausgaben geprüft:** Vom 22.12. 20 Uhr bis 31.12. 8 Uhr fehlt keine einzige. Die Online-Liste passt dazu.
- Die 20-Uhr-Ausgabe war bis 29.12. jeden Tag vor 19:50 Uhr fertig.
- Die 8-Uhr-Ausgabe kommt unterschiedlich: am 29.12. um 6:30 Uhr, am 30.12. erst um 11:17 Uhr. An dem Tag steht im
  Protokoll vom PC vor 11:28 Uhr kein Eintrag, der PC war also vermutlich aus.
- Die 20-Uhr-Ausgabe vom 30.12. kam erst am 31.12. um 0:25 Uhr: Der Lauf von 18:40 Uhr wartete bei GitHub fast
  5 Stunden, bis er begann. Im Protokoll vom PC fehlt der Start um 18:50 Uhr, siehe nächster Punkt.
- **Umzug:** Der Projektordner liegt seit 30.12. 18:15 Uhr in `bot-projects`. Die Windows-Aufgabe zeigte bis 31.12.
  8:54 Uhr noch auf den alten Ordner und tat nichts. Der Pfad ist berichtigt, der Lauf um 8:54 Uhr war fehlerfrei.
  Nach einem weiteren Umzug den Pfad in der Aufgabe "Dreiblatt Ausgaben" wieder anpassen.

**Ganze Artikel online:** 104 von 132 Meldungen in der 8-Uhr-Ausgabe vom 31.12. (GitHub-Protokoll). Je Bereich nur
im Testlauf auf dem PC ohne KI gezählt (103 von 129, alle 57 Quellen erreichbar): Jeder Bereich hat welche. Schwach sind Umwelt (2 von 8, vor allem klimareporter) und Bildung (2 von 7, vor allem Der Standard
Karriere).

**Tests am 30.12.:** alle bestanden, 315 in Python und 117 in Node.

**Zuletzt gebaut (22.12.):**
- **Ganze Artikel offline:** Knopf "Ganzen Artikel lesen", Leseansicht `app/js/lesen.js`, Texte aus `fetcher/volltext.py`.
- **16 neue Quellen**, damit jeder Bereich ganze Artikel hat. Testlauf ohne KI: 121 von 137 Meldungen.
- **Speicherstand** unten in der App, "braucht Internet" an Links, "Teilen und in Leseliste sichern" (nur iPhone).
- **Zuverlässiger Start vom PC**, siehe unten.

### Wie Ausgaben starten
Der Zeitplan von GitHub ist unzuverlässig: 17. bis 21.12. kamen Starts 3 bis 6 Stunden zu spät (die 8-Uhr-Ausgabe
fehlte täglich), am 22.12. ab 2:21 Uhr gar keine mehr. Deshalb zwei Wege (Entscheidung des Auftraggebers):
- **Sicherer Weg, wenn der PC an ist:** Windows-Aufgabe "Dreiblatt Ausgaben", um 8:00, 12:50, 18:50 Uhr und 2 Minuten
  nach der Anmeldung. Öfter will er nicht. Verpasste Zeiten holt Windows nach. Sie startet
  `werkzeuge/ausgabe-starten.ps1 -NurWennNoetig` und tut nichts, wenn die Ausgabe da ist oder gebaut wird.
  Das Skript lädt einen leeren Commit in den Zweig `start` hoch, `start.yml` startet "News" auf `main`. Kein Token
  nötig. Erprobt: Der Bau begann nach 5 Sekunden. Protokoll: `werkzeuge/ausgabe-starten.log` (nicht im Repo).
- **Auffangnetz, wenn der PC aus ist:** der stündliche Zeitplan in `news.yml`.

## 3. Nächste Schritte
1. **Umwelt und Bildung stärken:** Dort haben nur wenige Meldungen ganze Artikel. Neue Quellen suchen, wenn der
   Auftraggeber es will. Die Zahl steht als "Volltexte: x von y" im GitHub-Protokoll (nur angemeldet).
2. **8-Uhr-Ausgabe:** Bei ausgeschaltetem PC kann sie Stunden zu spät kommen. Nur ändern, wenn es ihn stört.
3. **Laufzeit im Blick behalten:** Mehr deutsche Quellen bedeuten mehr Meldungen für die KI. Es bleibt bei höchstens
   60 Aufrufen, der Rest bekommt Wichtigkeit 3.
4. **Rückmeldung vom iPhone:** Leseansicht, Zurück-Geste, Flugmodus, Leseliste. Die App nach dem Update zweimal öffnen.
5. **klimareporter** erlaubt nicht-kommerziellen Projekten die Nutzung "gern" auf Anfrage. Der Auftraggeber könnte fragen.
6. Notizen aus der App als Feedback auswerten, wenn er sie schickt.

**Fehlt eine Ausgabe:** erst `werkzeuge/ausgabe-starten.log` lesen. Sofort starten:
`powershell -ExecutionPolicy Bypass -File werkzeuge\ausgabe-starten.ps1`
Claude Code fragt vor diesem Befehl nach einer Freigabe, weil er einen Zweig überschreibt. Das ist richtig so.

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
- **Ganze Artikel nur kopieren**, die KI bekommt den Text nie. Private, nicht-kommerzielle Nutzung reicht als Erlaubnis,
  solange der Anbieter Programme nicht ausdrücklich verbietet. Fehlen in einem Bereich ganze Artikel, neue Quellen suchen.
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
- `"volltext"`: `feed` (ganzer Text steht im Feed) oder `seite` (wird von der Artikelseite geholt).
- Neue Quellen: Bedingungen und robots.txt lesen. Ein ausdrückliches Verbot von Programmen schließt sie aus.
  Sperren (401, 403, robots.txt) nie umgehen.
- **Ohne ganzen Artikel:** Der Standard, Golem, Ärzteblatt (verbieten Programme), Spektrum, BMJ, EFSA (blockieren),
  klimareporter (Zustimmung nötig), Bildungsserver (nur kurze Hinweise), PLOS (Zusammenfassung).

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
