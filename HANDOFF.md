# Handoff

## Current Goal
"Dreiblatt" (Ordner `newsapp`): private, kostenlose News-Web-App für iPhone und Windows mit Ausgaben um 8, 14 und
20 Uhr. Online seit 16.12.2026: https://yestonju.github.io/newsapp/

## Done
- Quellen geprüft (`docs/QUELLEN.md`), 41 Feeds in `fetcher/sources.json`
- Programm: Feeds lesen, auswählen, KI nur für Überschriften mit Zahlenprüfung, Ausgabe als JSON
- Verschlüsselung (`fetcher/krypto.mjs`, `app/js/krypto.js`), lesbare Ausgaben nur in `ausgabe/` (von Git ignoriert)
- App mit Titelseite, 18 Bereichen, Direktlinks, Notizen, Offline-Funktion
- Automatischer Betrieb (`.github/workflows/news.yml`), erste Ausgabe am 16.12. von Hand gestartet: 38 Minuten mit KI
- KI-Modelltest (`.github/workflows/modelltest.yml`, startet beim Hochladen des Zweigs `modelltest`)
- Abschlussprüfung des ganzen Codes

## Next
1. Prüfen, ob der Zeitplan startet: Am 17.12. ließ GitHub die Starts um 6:43 und 7:28 aus. Seitdem 3 Versuche je Ausgabe
2. Fallen weiter Starts aus, einen anderen Auslöser mit dem Auftraggeber besprechen
3. Ausgabe nachholen: Actions, "News", "Run workflow" (nicht zwischen 11:00 und 12:43 oder 17:00 und 18:43,
   sonst entsteht die nächste Ausgabe zu früh)
4. Test auf dem iPhone, danach 3 Tage beobachten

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
