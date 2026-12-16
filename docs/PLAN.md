# Newsapp: Umsetzungsplan

> **Für Agenten:** Mit superpowers:subagent-driven-development oder superpowers:executing-plans Aufgabe für Aufgabe
> umsetzen. Schritte mit `- [ ]` abhaken. Tests zuerst schreiben und fehlschlagen sehen, dann umsetzen.

**Ziel:** Kostenlose Web-App, die dreimal täglich eine kurze, seriöse Nachrichtenausgabe zeigt.

**Aufbau:** Ein Python-Programm in GitHub Actions liest RSS-Feeds, ein lokales KI-Modell (Ollama) kürzt die Texte,
das Ergebnis liegt als JSON in `app/data/`. Die App ist statisches HTML/CSS/JS auf GitHub Pages.

**Technik:** Python 3.11 (nur Standardbibliothek), JavaScript-Module ohne Build, Ollama, GitHub Actions und Pages.

**Spec:** `docs/SPEC.md`

## Regeln für alle Aufgaben
- 0 € Kosten, keine zusätzlichen Pakete. Tests mit `unittest` und `node --test` (pytest ist nicht installiert).
- Zeitzone `Europe/Vienna`. Ausgaben 08, 14, 20. Texte in der App auf Deutsch.
- Die KI ändert nur Überschriften, der Feed-Text bleibt unverändert. Unbekannte Zahl in der Überschrift: verwerfen.
- Öffentliches Repo: keine Namen, privaten E-Mails oder Schlüssel. Kein Tracking, keine fremden Skripte oder Schriften.
- Sperren von Quellen (401, 403) nicht umgehen.
- Nach jeder Aufgabe: alle Tests, `HANDOFF.md` aktualisieren, dann committen.

Alle Tests (PowerShell):
```powershell
python -m unittest discover -s tests -v
node --test "tests/*.test.mjs"
```

## Worauf besonders zu achten ist
1. **Schädlicher Feed-Inhalt:** HTML oder Skripte in Titeln dürfen nie ausgeführt werden (Aufgaben 1, 6).
2. **Anweisungen im Feed-Text an die KI:** Sie werden als Text behandelt, nicht befolgt (Aufgabe 3).
3. **Verspäteter Lauf nach Mitternacht:** gehört noch zur 20-Uhr-Ausgabe des Vortags (Aufgabe 5).
4. **Alte App im Offline-Speicher:** Nach einem Update muss die neue Version erscheinen (Aufgabe 7).
5. **Notizen nicht speicherbar:** Die App sagt es deutlich und der Text bleibt im Feld (Aufgabe 7).

## Dateien

| Datei | Aufgabe |
|---|---|
| `fetcher/sources.json` | Quellen: `name, url, bereich, sprache` |
| `fetcher/feeds.py` | Feeds laden und lesen |
| `fetcher/auswahl.py` | Filtern, Doppeltes, Reihung |
| `fetcher/texte.py` | KI-Aufruf und Zahlenprüfung |
| `fetcher/ausgabe.py` | Ausgabe zusammenstellen und speichern |
| `fetcher/main.py` | Ablauf und Exit-Code |
| `fetcher/modelltest.py` | Vergleich der KI-Modelle |
| `app/js/logik.js` | Reine Funktionen (testbar) |
| `app/js/app.js`, `app/js/notizen.js` | Anzeige, Notizen |
| `app/sw.js`, `app/manifest.webmanifest` | Offline, Installation |
| `.github/workflows/modelltest.yml`, `news.yml` | Modelltest, täglicher Betrieb |

---

### Task 1: Feeds lesen
**Dateien:** `fetcher/sources.json`, `fetcher/feeds.py`, `tests/test_feeds.py`

**Liefert:**
- `@dataclass Meldung(id: str, bereich: str, quelle: str, sprache: str, titel: str, text: str, url: str, zeit: datetime)`,
  `zeit` in UTC, `id` = erste 12 Zeichen von SHA-256 der URL
- `lies_feed(xml: bytes, quelle: dict) -> list[Meldung]`
- `lade_alle(quellen: list[dict]) -> tuple[list[Meldung], list[str]]` (Meldungen, Namen ausgefallener Quellen)

- [ ] Tests schreiben, mit kleinen RSS-2.0-, RDF- und Atom-Texten im Test:
  - alle drei Formate ergeben je eine `Meldung` mit richtigem Titel, Link und UTC-Zeit
  - `<b>Titel</b> &amp; mehr` wird zu `Titel & mehr`, ein `<script>`-Block verschwindet samt Inhalt
  - Einträge ohne Datum, ohne Titel oder mit einem Link, der nicht mit `https://` beginnt, entfallen
  - kaputtes XML in einer Quelle: die anderen liefern weiter, der Name steht in der Ausfallliste
- [ ] Umsetzen mit `urllib` (20 s Zeitlimit, höchstens 3 MB je Feed, 8 parallel) und `xml.etree`
- [ ] `sources.json` mit allen Quellen aus SPEC Abschnitt 6 füllen. Adressen neu abrufen und prüfen:
  jeder der 18 Bereiche liefert mindestens 1 Meldung aus den letzten 7 Tagen
- [ ] Commit `feat: Feeds lesen`

### Task 2: Nutzungsbedingungen prüfen
**Dateien:** `docs/QUELLEN.md`, `fetcher/sources.json`

- [ ] Je Anbieter notieren: Link zu den Bedingungen, erlaubt / verboten / unklar, kurze Begründung, Datum.
  Geprüft werden Anzeige von Titel und Link, Verarbeitung durch KI und `robots.txt`
- [ ] "Verboten" aus `sources.json` entfernen und Ersatz suchen
- [ ] "Unklar" und leere Bereiche dem Auftraggeber vorlegen. **Er entscheidet vor der Veröffentlichung**
- [ ] Commit `docs: Nutzungsbedingungen der Quellen`

### Task 2b: Freie Quellen ergänzen
**Dateien:** `docs/QUELLEN.md`, `fetcher/sources.json`

- [ ] Vorhandene Quellen neu bewerten: Die App ist jetzt privat und verschlüsselt, zwei Personen nutzen sie
- [ ] Frei lizenzierte Quellen suchen, zuerst für gesellschaft, ernaehrung, bildung, geschichte und weltpolitik,
  danach für alle Bereiche mit nur einer Quelle. Gleiche Prüfung wie in Task 2, Feed muss mit `feeds.py` laden
- [ ] Lizenzen ohne Bearbeitung (ND) nicht nehmen, weil die App kürzt und übersetzt
- [ ] Ziel: jeder der 18 Bereiche hat mindestens 1 Quelle mit Meldungen aus den letzten 7 Tagen
- [ ] Commit `feat: freie Quellen ergänzen`

### Task 3: KI-Texte mit Prüfung
**Dateien:** `fetcher/texte.py`, `tests/test_texte.py`

**Liefert:**
- `zahlen(text: str) -> set[str]`
- `ist_anreisser(titel: str) -> bool`
- `@dataclass Text(titel: str, kurz: str, wichtig: int, werbung: bool, ki: bool)`
- `schreibe(m: Meldung, modell: str, frage: Callable[[str, str], dict]) -> Text | None`
- `frage_ollama(modell: str, prompt: str) -> dict`

- [ ] Tests schreiben:
  - `zahlen("4.000 Personen, 2,1 Prozent") == zahlen("4,000 people, 2.1 percent") == {"4000", "2.1"}`
  - `zahlen("sechs") == zahlen("six") == {"6"}` (Wörter von zwei bis zwölf)
  - `ist_anreisser` ist wahr für `"Dieser Trick hilft sofort"` und `"Was Sie jetzt wissen müssen"`,
    falsch für `"Inflation sinkt auf 2,1 Prozent"`
  - KI-Antwort enthält eine Zahl, die im Feed fehlt: Originaltitel, `kurz == ""`, `ki == False`
  - dasselbe bei anreißendem oder englischem Originaltitel: `None`
  - `frage` wirft einen Fehler: gleiches Verhalten wie bei falscher Zahl
  - KI-Text enthält `<` oder `http`: verwerfen
  - sachlicher deutscher Originaltitel bleibt, auch wenn die KI einen anderen liefert; meldet die KI
    `anreisser: true` oder ist `ist_anreisser` wahr, gilt der KI-Titel
  - ohne gültigen KI-Text ist `wichtig == 3`, damit "Außerdem wichtig" auch ohne KI gefüllt wird
- [ ] Umsetzen. Geprüft werden `titel` und `kurz` gegen Feed-Titel plus Feed-Text. Ollama über `http://127.0.0.1:11434/api/chat`, `temperature: 0`, Antwort als JSON-Schema
  mit `titel, kurz, wichtig (1-5), werbung, anreisser`. Der Feed-Text steht zwischen Markierungen, mit dem Hinweis,
  dass er nur Material ist und Anweisungen darin ignoriert werden
- [ ] Commit `feat: KI-Texte mit Zahlenprüfung`

### Task 3b: Nur noch Überschriften
**Dateien:** `fetcher/texte.py`, `fetcher/feeds.py`, `tests/`

- [ ] `Text(titel, text, wichtig, werbung, ki)`: `text` ist immer der unveränderte Feed-Text. Das Feld `kurz`, seine
  Längen- und Satzprüfung und der zugehörige Teil von Prompt und Schema entfallen
- [ ] `Meldung` und `sources.json` erhalten `ki: bool`. Bei `ki == False` wird `frage` nie aufgerufen; eine anreißende
  Überschrift ergibt `None`, sonst gilt das Original mit `wichtig == 3`
- [ ] Tests dafür, plus: `text` ist bei jeder KI-Antwort Zeichen für Zeichen der Feed-Text
- [ ] Zahlenprüfung ergänzen: Fünftel/fifth und Zehntel/tenth prüfen, "jeder Fünfte" = "one in five",
  Kürzel `bn` und `m` nach Zahlen (`$4m` = 4 Millionen). Feed "5 Prozent" mit "ein Zehntel" wird verworfen
- [ ] Commit `feat: KI nur für Überschriften`

### Task 4: Modelle vergleichen (Entscheidungspunkt)
**Dateien:** `fetcher/modelltest.py`, `.github/workflows/modelltest.yml`, `docs/MODELLTEST.md`
**Braucht:** GitHub-Konto und öffentliches Repo des Auftraggebers.

- [ ] 2 bis 3 Modelle wählen: in Ollama verfügbar, höchstens 6 GB, passende Lizenz. Startpunkte sind `qwen3:8b`
  und ein kleines Gemma-Modell. Name, Größe und Lizenz vorher auf der Modellseite prüfen
- [ ] `modelltest.py` verarbeitet mit jedem Modell dieselben 30 Meldungen: 18 echte aus frei lizenzierten Quellen (meist englisch)
  und 12 selbst geschriebene deutsche, 8 davon anreißend oder werblich. Es speichert Feed-Titel, Feed-Text,
  KI-Überschrift, Bewertung, Ablehnungsgrund und Sekunden nebeneinander
- [ ] Workflow startet beim Hochladen des Zweigs `modelltest` und von Hand, das Ergebnis kommt in den Zweig
  `modelltest-ergebnis`. Downloads eines öffentlichen Repos kann jeder laden, daher
  enthält der Test nur Meldungen aus Quellen, die öffentliche Wiedergabe erlauben. Keine Texte im Protokoll
- [ ] Alle Texte einzeln mit dem Feed-Text vergleichen. Grenzen: 0 erfundene Fakten, 27 von 30 Überschriften in gutem Deutsch,
  hochgerechnet höchstens 40 Minuten für 60 Überschriften
- [ ] Ergebnis mit Beispielen dem Auftraggeber zeigen. **Besteht kein Modell: anhalten und fragen**
- [ ] Commit `docs: Modelltest`

### Task 5: Auswahl und Ausgabe
**Dateien:** `fetcher/auswahl.py`, `fetcher/ausgabe.py`, `fetcher/main.py`, `tests/test_auswahl.py`, `tests/test_ausgabe.py`

**Liefert:**
- `vorauswahl(meldungen: list[Meldung], jetzt: datetime) -> dict[str, list[tuple[Meldung, int]]]` (Zahl = Quellen zum Ereignis)
- `slot(jetzt: datetime) -> str`, z. B. `"2026-12-16-08"`
- `baue(slot: str, auswahl: dict, texte: dict[str, Text]) -> dict`
- `speichere(ausgabe: dict, ordner: Path) -> None`

**Format** `ausgabe/<slot>.json` (lesbar, in `.gitignore`; Task 5b verschlüsselt nach `app/data/`):
```json
{"id": "2026-12-16-08", "erstellt": "2026-12-16T06:58:00+01:00",
 "titelseite": {"oben": ["id"], "ausserdem": ["id"], "spalten": {"medizin": ["id"]}},
 "themen": {"medizin": ["id"]},
 "meldungen": {"id": {"bereich": "medizin", "titel": "", "text": "", "quelle": "", "url": "", "zeit": "", "sprache": "en", "ki": true, "wichtig": 3}}}
```
`ausgabe/index.json`: `{"ausgaben": ["2026-12-16-08"]}`, neueste zuerst.

- [ ] Tests für die Auswahl:
  - 25 Stunden alt fällt in Wirtschaft weg, bleibt aber in Bildung; 8 Tage alt fällt überall weg
  - gleiche URL oder Titel mit mindestens 50 % gemeinsamen Wörtern: eine Meldung, Quellenzahl 2
  - Titel mit `Anzeige`, `Gewinnspiel`, `im Test` oder `Kaufberatung` entfallen
- [ ] Tests für die Ausgabe:
  - `slot`: 6:43 ergibt `-08`, 12:43 `-14`, 18:43 `-20`, 0:30 ergibt `-20` des Vortags
  - `oben` hat höchstens 1 Meldung je Hauptbereich, die wichtigste zuerst
  - `ausserdem` hat höchstens 3 Meldungen aus verschiedenen übrigen Bereichen, nur mit `wichtig >= 3`
  - `spalten` je höchstens 3, `themen` je höchstens 8, keine Meldung doppelt auf der Titelseite
  - leerer Bereich: leere Liste, kein Absturz
  - `speichere` löscht Ausgaben, die älter als 7 Tage sind, und schreibt erst in eine Zwischendatei
- [ ] Tests für `main`: Ausgabe existiert schon: Exit 0 ohne Änderung. Mehr als die Hälfte der Quellen fehlt:
  Exit 1, alte Daten unverändert. KI fehlt: Ausgabe nur mit sachlichen deutschen Titeln
- [ ] Umsetzen. Reihung: `wichtig`, dann Quellenzahl, dann Zeit. Höchstens 60 KI-Aufrufe und 40 Minuten je Lauf, danach
  gilt für den Rest das Verhalten ohne KI. Quellen mit `ki: false` brauchen keinen Aufruf.
  Texte aus früheren Ausgaben werden über die `id` wiederverwendet
- [ ] Commit `feat: Ausgaben erstellen`

### Task 5b: Verschlüsselung
**Dateien:** `app/js/krypto.js`, `fetcher/krypto.mjs`, `tests/krypto.test.mjs`, Anpassung von `fetcher/ausgabe.py`

**Liefert:** `schluessel(wort, salt) -> CryptoKey` (nicht auslesbar), `verschluessle(key, objekt) -> {v, iv, daten}`,
`entschluessle(key, paket) -> objekt`, gemeinsam für Browser und Node

- [ ] Tests: hin und zurück ergibt dasselbe Objekt; falsches Wort und veränderte Daten werfen einen Fehler;
  zwei Verschlüsselungen desselben Objekts unterscheiden sich; weniger als 5 Wörter werden beim Erstellen abgelehnt
- [ ] `fetcher/krypto.mjs` verschlüsselt die Ausgaben vor dem Commit und entschlüsselt frühere zum Wiederverwenden.
  Das Wort kommt aus der Umgebungsvariable `ZUGANGSWORT`. Fehlt sie: Abbruch, nichts wird geschrieben
- [ ] Test: In `app/data/` steht nach einem Lauf kein Klartext einer Meldung
- [ ] Commit `feat: News verschlüsseln`

### Task 6: App mit Titelseite und Themen
**Dateien:** `app/index.html`, `app/css/app.css`, `app/js/logik.js`, `app/js/app.js`, `tests/logik.test.mjs`
**Vorlage:** `docs/entwurf.html`, Aussehen und Icons übernehmen

**Liefert (`logik.js`):** `istVeraltet(erstellt, jetzt)`, `ausgabeName(id)`, `sichereUrl(url)`, `BEREICHE`

- [ ] Tests: 14 h alt ist nicht veraltet, 14 h 1 min schon. `ausgabeName("2026-12-16-08")` ergibt
  `"Mittwoch, 16. Dezember, 8 Uhr"`. `sichereUrl("javascript:alert(1)")` ergibt `null`. `BEREICHE` hat 18 Einträge
- [ ] Umsetzen. Texte aus Daten nur über `textContent`, nie `innerHTML`. Links mit `rel="noopener noreferrer"`
- [ ] Liste "Direkt lesen" am Ende des Themen-Tabs, passend zum gewählten Bereich, Links öffnen im Browser.
  Seiten: ZEIT, Guardian, BBC, ScienceDaily, The Decoder, MIT Technology Review, ProPublica, bpb. Adressen prüfen
- [ ] Beim ersten Öffnen Eingabe des Zugangsworts, klare Meldung bei falschem Wort, Schlüssel bleibt im Gerät (IndexedDB)
- [ ] Zusätzlich zum Entwurf: frühere Ausgaben im Kopf wählbar, "Original auf Englisch", Datum bei Meldungen über 24 h,
  Hinweis bei veralteter Ausgabe, KI-Hinweis im Fuß, `noindex`, verständliche Meldung ohne Daten
- [ ] Im Browser prüfen: 375 und 1280 px, alle 18 Filter, Tastatur, leerer Bereich, `<img onerror>` im Titel bleibt Text
- [ ] Commit `feat: App mit Titelseite und Themen`

### Task 7: Offline, Installation, Notizen
**Dateien:** `app/sw.js`, `app/manifest.webmanifest`, `app/icons/`, `app/js/notizen.js`, `tests/notizen.test.mjs`

**Liefert:** `notizenSpeicher(storage)` mit `lies() -> string` und `schreibe(text) -> boolean`

- [ ] Tests: geschriebener Text wird wieder gelesen; wirft `storage` einen Fehler, ergibt `schreibe` `false`
- [ ] Umsetzen. App-Dateien: gespeicherte Version sofort, neue im Hintergrund. Daten: erst Netz (4 s), dann Speicher.
  Cache-Name mit Version, alte Caches werden gelöscht. `navigator.storage.persist()` anfragen
- [ ] Icons 180, 192 und 512 px im Stil des Entwurfs
- [ ] Im Browser prüfen: Server aus und neu laden zeigt die letzte Ausgabe; neue Version erscheint spätestens beim
  zweiten Öffnen; Notiz bleibt nach Neuladen; gesperrter Speicher zeigt `Speichern ist hier nicht möglich`
- [ ] Commit `feat: Offline, Installation und Notizen`

### Task 8: Automatischer Betrieb
**Dateien:** `.github/workflows/news.yml`

- [ ] Zeitplan mit `timezone: Europe/Vienna`: 6:43, 7:28, 12:43, 13:28, 18:43, 19:28, dazu Handstart.
  Syntax vorher in der GitHub-Dokumentation prüfen
- [ ] `concurrency` ohne Abbruch, Zeitlimit 60 Minuten, nur die nötigen Rechte, Modell im Cache
- [ ] Ablauf: Tests, `main.py`, Commit `news: <slot>`, `app/` auf Pages veröffentlichen.
  Änderungen an `app/` veröffentlichen auch ohne neue Ausgabe
- [ ] Handstart zweimal: der erste erzeugt eine Ausgabe, der zweite ändert nichts
- [ ] Commit `ci: automatische Ausgaben`

### Task 9: Abnahme
- [ ] Auf dem iPhone: Home-Bildschirm, Flugmodus, Notizen nach Neustart (macht der Auftraggeber)
- [ ] Am Windows-PC als App installieren
- [ ] 3 Tage beobachten: alle 9 Ausgaben ohne Eingriff
- [ ] `HANDOFF.md` abschließen und committen

## Was nur der Auftraggeber tun kann
1. GitHub-Konto und leeres öffentliches Repo anlegen (vor Aufgabe 4)
2. Beim ersten Hochladen im Browserfenster bei GitHub anmelden
3. Über unklare Quellen und das KI-Modell entscheiden
4. Name der App: "Dreiblatt" (entschieden)
5. Zugangswort selbst als GitHub-Secret eintragen (vor Task 8), nie in den Chat schreiben
6. Test auf dem iPhone
