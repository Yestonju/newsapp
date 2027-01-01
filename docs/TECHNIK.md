# Technik und Hintergrund: Dreiblatt

Nur lesen, wenn die Aufgabe es braucht. Am 01.01.2027 wörtlich aus `HANDOFF.md` hierher verschoben, die Nummern der
Abschnitte sind geblieben. Die Datei ist öffentlich: keine Namen, privaten E-Mails oder Zugangswörter eintragen.

## 5. So funktioniert es
1. `news.yml` startet (Zeitplan oder Hand). Gibt es die Ausgabe schon, endet der Bau sofort.
2. `node fetcher/krypto.mjs entschluesseln`: frühere Ausgaben aus `app/data/` nach `ausgabe/` (lesbar, in `.gitignore`).
3. Ollama lädt `gemma4:12b` (aus dem Cache, 8 GB).
4. `python -m fetcher.main`: 61 Feeds lesen, filtern, Doppeltes entfernen, KI-Überschriften, Ausgabe bauen.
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
61 Feeds (seit 31.12.2026, davor 57). Vollständige Prüfung mit Zitaten: `docs/QUELLEN.md`. Das ist Recherche, keine Rechtsberatung.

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
