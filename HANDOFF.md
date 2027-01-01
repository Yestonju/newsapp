# Handoff: Dreiblatt

Stand: 01.01.2027 (Wien). Diese Datei reicht, um ohne den alten Chat weiterzuarbeiten.
Sie ist öffentlich: keine Namen, privaten E-Mails, Zugangswörter oder Angaben zur Zielperson eintragen.

Abschnitte 5 bis 9 und 11 stehen in `docs/TECHNIK.md`. Nur bei Bedarf lesen: 5 Ablauf, wichtige Werte, Verschlüsselung
und App, 6 Quellen, 7 KI-Modell, 8 Entscheidungen des Agenten, 9 bekannte Grenzen, 11 wichtige Dateien.
**Immer gilt:** nie nach dem Zugangswort fragen oder es ausgeben, `app/data/schluessel.json` nie ändern oder löschen.
Jede Änderung in `app/` braucht einen neuen `VERSION`-Wert in `app/sw.js`.

## 1. Ziel
Private, kostenlose News-Web-App für iPhone und Windows-PC, genutzt von zwei Personen.
Drei Ausgaben am Tag: 8, 14 und 20 Uhr (Wien). Leitsatz: "Ich möchte einfach up to date sein mit dem, was so passiert."

- App: https://yestonju.github.io/newsapp/
- Repo: https://github.com/Yestonju/newsapp (öffentlich), Arbeitszweig `bau`, live ist `main`
- Läufe: https://github.com/Yestonju/newsapp/actions/workflows/news.yml

## 2. Stand (01.01.2027)

**Online und in Benutzung.** Die Nutzerin mag App und Design. Sie hat oft keine mobilen Daten, Offline-Lesen ist ihr
wichtigster Wunsch.

**Ausgaben geprüft:** Vom 22.12. 20 Uhr bis 01.01.2027 8 Uhr fehlt keine einzige. Die Online-Liste passt dazu.
- Die 20-Uhr-Ausgabe war bis 29.12. jeden Tag vor 19:50 Uhr fertig.
- Die 8-Uhr-Ausgabe kommt unterschiedlich: am 29.12. um 6:30 Uhr, am 30.12. erst um 11:17 Uhr. An dem Tag steht im
  Protokoll vom PC vor 11:28 Uhr kein Eintrag, der PC war also vermutlich aus.
- Die 20-Uhr-Ausgabe vom 30.12. kam erst am 31.12. um 0:25 Uhr: Der Lauf von 18:40 Uhr wartete bei GitHub fast
  5 Stunden, bis er begann. Im Protokoll vom PC fehlt der Start um 18:50 Uhr, siehe nächster Punkt.
- **Umzug:** Der Projektordner liegt seit 30.12. 18:15 Uhr in `bot-projects`. Die Windows-Aufgabe zeigte bis 31.12.
  8:54 Uhr noch auf den alten Ordner und tat nichts. Der Pfad ist berichtigt, der Lauf um 8:54 Uhr war fehlerfrei.
  Nach einem weiteren Umzug den Pfad in der Aufgabe "Dreiblatt Ausgaben" wieder anpassen.

**Ganze Artikel online:** 104 von 132 Meldungen in der 8-Uhr-Ausgabe vom 31.12. (GitHub-Protokoll), noch ohne die
neuen Quellen.

**Neu am 31.12.: 4 Quellen für Umwelt und Bildung** (Mongabay, MDR Wissen Klima, MDR Wissen Bildung,
Wiarda-Blog). Testlauf auf dem PC ohne KI, vorher und nachher: Umwelt 2 von 8, jetzt 7 von 8. Bildung
2 von 7, jetzt 6 von 8. Insgesamt 112 von 130. Mongabay ist englisch und bleibt es.

**Tests am 31.12.:** alle bestanden, 321 in Python und 117 in Node.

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
1. **Neue Quellen online prüfen:** Zeile "Volltexte: x von y" im GitHub-Protokoll der nächsten Ausgabe lesen (nur
   angemeldet, der eingebaute Browser der Claude-App war es am 31.12.: Lauf, "Ausgabe bauen", gleichnamiger Schritt) und in der App bei Umwelt und Bildung nachsehen.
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
