# Handoff

## Current Goal
Newsapp (Web-App für iPhone und Windows) mit Ausgaben um 8, 14 und 20 Uhr, kostenlos über GitHub.

## Done
- Design-Entwurf fertig und freigegeben (nur Beispieltexte), inklusive "Außerdem wichtig"
- Quellen für alle 18 Bereiche technisch geprüft (16.12.2026)
- `docs/SPEC.md` geschrieben und freigegeben
- `docs/PLAN.md` geschrieben (9 Aufgaben)
- Aufgabe 1 fertig: `fetcher/feeds.py`, `fetcher/sources.json` (38 Quellen, 18 Bereiche), Tests in `tests/test_feeds.py`

## Next
1. Aufgabe 2 aus dem Plan
2. Vor Aufgabe 4: GitHub-Konto und öffentliches Repo vom Auftraggeber

## Known Issues
- KI-Modell nicht festgelegt, deutsche Textqualität ungetestet
- Nutzungsbedingungen der Feeds ungeprüft
- Offen: App-Name, GitHub-Konto, "Inland" = Österreich ist eine Annahme
- Nichts auf einem echten iPhone getestet
- Git-Identität ist nur lokal und neutral gesetzt, GitHub ist nicht verbunden

## Key Files
- `fetcher/feeds.py`: `Meldung`, `lies_feed`, `lade_alle`
- `docs/SPEC.md`: was gebaut wird und warum
- `docs/PLAN.md`: Aufgaben mit Tests
- `docs/anforderungen.txt`: alle Anfragen
- `docs/entwurf.html`: Design-Vorlage, kein fertiger App-Code
