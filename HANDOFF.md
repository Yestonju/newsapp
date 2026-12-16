# Handoff

## Current Goal
"Dreiblatt" (Ordner `newsapp`): private, kostenlose News-Web-App für iPhone und Windows mit Ausgaben um 8, 14 und
20 Uhr. Alles ist gebaut, als Nächstes geht sie online.

## Done
- Quellen geprüft (`docs/QUELLEN.md`), 41 Feeds in `fetcher/sources.json`
- Programm: Feeds lesen, auswählen, KI nur für Überschriften mit Zahlenprüfung, Ausgabe als JSON
- Verschlüsselung (`fetcher/krypto.mjs`, `app/js/krypto.js`), lesbare Ausgaben nur in `ausgabe/` (von Git ignoriert)
- App mit Titelseite, 18 Bereichen, Direktlinks, Notizen, Offline-Funktion
- Automatischer Betrieb gebaut (`.github/workflows/news.yml`), auf GitHub noch nie gelaufen
- KI-Modelltest (`.github/workflows/modelltest.yml`, startet beim Hochladen des Zweigs `modelltest`)
- Abschlussprüfung des ganzen Codes

## Next
1. Korrekturen aus der Abschlussprüfung abschließen und prüfen
2. KI-Modell ist gewählt (`gemma4:12b`) und in `news.yml` eingetragen, der erste echte Lauf steht aus
3. Auftraggeber: Secret `ZUGANGSWORT` anlegen, Pages auf "GitHub Actions" stellen
4. `bau` nach `main` übernehmen, "News" von Hand zweimal starten (nicht zwischen 11:00 und 12:43 oder 17:00 und 18:43,
   sonst entsteht die nächste Ausgabe zu früh)
5. Test auf dem iPhone, danach 3 Tage beobachten

## Known Issues
- Nichts auf einem echten iPhone getestet
- Rechtliches Restrisiko bei Der Standard und bei Quellen mit "unklar", siehe `docs/QUELLEN.md`
- Dieselbe Nachricht kann doppelt erscheinen, wenn Quellen sie verschieden formulieren
- Die Zahlenprüfung erkennt vertauschte Aussagen ("stieg" statt "fiel") nicht
- Jede Änderung in `app/` braucht einen neuen Wert `VERSION` in `app/sw.js`, der Test nennt ihn

## Key Files
- `docs/SPEC.md`, `docs/PLAN.md`, `docs/anforderungen.txt`: was, wie, alle Wünsche
- `fetcher/main.py`: Ablauf einer Ausgabe, `fetcher/texte.py`: KI und Prüfung
- `app/js/app.js`, `app/js/ansicht.js`, `app/js/logik.js`: die App
- Tests: `python -m unittest discover -s tests` und `node --test "tests/*.test.mjs"`
