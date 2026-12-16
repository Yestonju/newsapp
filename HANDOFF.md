# Handoff

## Current Goal
Newsapp (Web-App für iPhone und Windows) mit Ausgaben um 8, 14 und 20 Uhr, kostenlos über GitHub.

## Done
- Design-Entwurf fertig und freigegeben (nur Beispieltexte), inklusive "Außerdem wichtig"
- Quellen für alle 18 Bereiche technisch geprüft (16.12.2026)
- `docs/SPEC.md` geschrieben und freigegeben
- `docs/PLAN.md` geschrieben (9 Aufgaben)
- Aufgabe 1 fertig: `fetcher/feeds.py`, `fetcher/sources.json`, Tests in `tests/test_feeds.py`
- Aufgabe 2 fertig: Nutzungsbedingungen von 22 Anbietern geprüft (`docs/QUELLEN.md`, 16.12.2026). 16 Feeds entfernt, 22 bleiben. `.gitattributes` (LF) angelegt

## Next
1. Auftraggeber entscheidet über die "unklar"-Anbieter und die leeren Bereiche (Abschnitt "Entscheidung nötig" in `docs/QUELLEN.md`), vor der Veröffentlichung
2. Aufgabe 3 aus dem Plan
3. Vor Aufgabe 4: GitHub-Konto und öffentliches Repo vom Auftraggeber

## Known Issues
- KI-Modell nicht festgelegt, deutsche Textqualität ungetestet
- 15 Anbieter "unklar", fast alle bei KI-Kurztext. Offen: zählt eine öffentliche Seite als "Veröffentlichung"?
- Leere Bereiche in `sources.json`: gesellschaft, ernaehrung, bildung, geschichte. Kein Ersatz gefunden
- BMJ-Feed liefert 0 Meldungen, scinexx-Feed gab zuletzt HTTP 500
- Offen: App-Name, GitHub-Konto, "Inland" = Österreich ist eine Annahme
- Nichts auf einem echten iPhone getestet
- Git-Identität ist nur lokal und neutral gesetzt, GitHub ist nicht verbunden

## Key Files
- `fetcher/feeds.py`: `Meldung`, `lies_feed`, `lade_alle`
- `docs/QUELLEN.md`: Bedingungen je Anbieter, Entscheidungen offen
- `docs/SPEC.md`: was gebaut wird und warum
- `docs/PLAN.md`: Aufgaben mit Tests
- `docs/anforderungen.txt`: alle Anfragen
- `docs/entwurf.html`: Design-Vorlage, kein fertiger App-Code
