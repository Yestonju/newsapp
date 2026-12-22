"""Eine Ausgabe erstellen: Feeds lesen, auswählen, Überschriften prüfen, speichern.

Aufruf: python -m fetcher.main [--modell NAME]   (oder Umgebungsvariable NEWS_MODELL)
Umgebungsvariable NEWS_MAX_MINUTEN: Zeit für alle KI-Aufrufe zusammen (Standard 40, Grenzen 5 bis 60).
Ausgabe im Protokoll nur mit Zahlen, Quellennamen und Fehlerarten, nie mit Überschriften oder Texten.
Exit 0: Ausgabe geschrieben oder existiert schon. Exit 1: zu viele Quellen ausgefallen oder nichts übrig.
"""
import argparse
import contextlib
import io
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from fetcher import ausgabe, auswahl, volltext
from fetcher.feeds import Meldung, lade_alle, lade_quellen, pruefsumme
from fetcher.texte import Text, frage_ollama, schreibe

ORDNER = Path(__file__).resolve().parent.parent / "ausgabe"
MAX_AUFRUFE = 60
MAX_MINUTEN = 40
MAX_MINUTEN_GRENZEN = (5, 60)
MAX_KANDIDATEN = 12
FEHLER_IN_FOLGE = 3


def max_sekunden() -> int:
    """Zeit für alle KI-Aufrufe: MAX_MINUTEN oder NEWS_MAX_MINUTEN (ganze Minuten, auf die Grenzen gesetzt)."""
    roh = os.environ.get("NEWS_MAX_MINUTEN", "").strip()
    minuten = MAX_MINUTEN
    if roh:
        try:
            minuten = int(roh)
        except ValueError:
            print(f"NEWS_MAX_MINUTEN ist keine ganze Zahl: {MAX_MINUTEN} Minuten", file=sys.stderr)
    unten, oben = MAX_MINUTEN_GRENZEN
    return max(unten, min(oben, minuten)) * 60


class _KeineKi(Exception):
    pass


def _keine_ki(modell, prompt):
    raise _KeineKi()


def _ohne_ki(m: Meldung) -> Text | None:
    """Verhalten ohne KI laut texte.schreibe (Regeln bleiben dort). Dessen Protokollzeile wird unterdrückt."""
    with contextlib.redirect_stderr(io.StringIO()):
        return schreibe(m, "", _keine_ki)


def _lies_ausgabe(pfad: Path) -> dict[str, tuple[str, int, bool, bool, str]]:
    """Meldungen einer früheren Ausgabe: id -> (titel, wichtig, ki, bewertet, pruefsumme). Wirft ValueError, wenn die Datei
    kein gültiges Format hat. Einträge mit leerem Titel werden nicht übernommen."""
    daten = json.loads(pfad.read_text(encoding="utf-8"))
    if not isinstance(daten, dict) or not isinstance(daten.get("meldungen"), dict):
        raise ValueError("Format")
    ergebnis = {}
    for id_, x in daten["meldungen"].items():
        if not isinstance(x, dict):
            raise ValueError("Format")
        titel, wichtig, ki, bewertet = x.get("titel"), x.get("wichtig"), x.get("ki"), x.get("bewertet", False)
        if (not isinstance(titel, str) or type(wichtig) is not int or not 1 <= wichtig <= 5
                or type(ki) is not bool or type(bewertet) is not bool):
            raise ValueError("Format")
        if titel.strip():
            summe = x.get("pruefsumme")  # fehlt in älteren Ausgaben: leer, dann keine Wiederverwendung
            ergebnis[id_] = (titel, wichtig, ki, bewertet, summe if isinstance(summe, str) else "")
    return ergebnis


def frueher(ordner: Path) -> dict[str, tuple[str, int, bool, bool, str]]:
    """id -> (titel, wichtig, ki, bewertet, pruefsumme) aus der neuesten früheren Ausgabe, die die Meldung enthält.
    Ungültige Dateien werden übersprungen; im Protokoll steht nur der Dateiname."""
    gefunden = {}
    for kennung in ausgabe.ausgaben_in(ordner):
        try:
            eintraege = _lies_ausgabe(ordner / f"{kennung}.json")
        except (OSError, ValueError, RecursionError):  # JSONDecodeError ist ein ValueError
            print(f"Frühere Ausgabe {kennung}.json übersprungen: ungültig", file=sys.stderr)
            continue
        for id_, e in eintraege.items():
            gefunden.setdefault(id_, e)
    return gefunden


def _kandidaten(vor: dict, schon: set) -> list[Meldung]:
    """Meldungen für KI-Aufrufe in Reihum-Reihenfolge: Hauptbereiche zuerst, je Bereich nach Quellenzahl, Zeit."""
    je_bereich = {}
    for b in auswahl.BEREICHE:
        liste = [(m, n) for m, n in vor.get(b, []) if m.ki and m.id not in schon]
        liste.sort(key=lambda e: (-e[1], -e[0].zeit.timestamp()))
        je_bereich[b] = [m for m, _ in liste[:MAX_KANDIDATEN]]
    ergebnis = []
    for runde in range(MAX_KANDIDATEN):
        for b in auswahl.BEREICHE:  # BEREICHE beginnt mit den Hauptbereichen
            if runde < len(je_bereich[b]):
                ergebnis.append(je_bereich[b][runde])
    return ergebnis


def erstelle_texte(vor: dict, modell: str | None, frage, uhr, alt: dict, sekunden: float) -> dict[str, Text]:
    """Texte je Meldung, höchstens `sekunden` für KI-Aufrufe. Frühere KI-Ergebnisse gelten nur, wenn Originaltitel
    und Text gleich geblieben sind. Quellen ohne KI zeigen immer die aktuelle Überschrift."""
    texte: dict[str, Text] = {}
    alle = [m for liste in vor.values() for m, _ in liste]
    for m in alle:
        if not m.ki or m.id not in alt:
            continue
        titel, wichtig, ki, bewertet, summe = alt[m.id]
        if bewertet and summe == pruefsumme(m):
            texte[m.id] = Text(titel, m.text, wichtig, False, ki, bewertet)
    offen = [m for m in alle if m.id not in texte]
    reihum = _kandidaten(vor, set(texte))
    start = uhr()
    zustand = {"aufrufe": 0, "fehler": 0, "tot": modell is None, "langsamster": 0.0}

    def echt(name, prompt):
        zustand["aufrufe"] += 1
        beginn = uhr()
        try:
            antwort = frage(name, prompt)
        except Exception as e:
            zustand["fehler"] += 1
            if zustand["fehler"] >= FEHLER_IN_FOLGE and not zustand["tot"]:
                zustand["tot"] = True
                print(f"Ollama nicht erreichbar ({type(e).__name__}) nach {FEHLER_IN_FOLGE} Fehlern in Folge: "
                      "keine weiteren KI-Aufrufe in diesem Lauf", file=sys.stderr)
            raise
        finally:
            zustand["langsamster"] = max(zustand["langsamster"], uhr() - beginn)
        zustand["fehler"] = 0
        return antwort

    mit_ki = set()
    for m in reihum:
        uebrig = sekunden - (uhr() - start)
        if (zustand["tot"] or zustand["aufrufe"] >= MAX_AUFRUFE
                or uebrig <= 0 or uebrig < zustand["langsamster"]):  # der nächste Aufruf könnte nicht fertig werden
            break
        mit_ki.add(m.id)
        t = schreibe(m, modell, echt)
        if t is not None:
            texte[m.id] = t
    for m in offen:
        if m.id in mit_ki:
            continue
        t = _ohne_ki(m) if m.ki else schreibe(m, modell or "", _keine_ki)
        if t is not None:
            texte[m.id] = t
    return {i: t for i, t in texte.items() if not t.werbung}


def main(argv=None, *, jetzt=None, lade=None, frage=None, ordner=None, uhr=None) -> int:
    p = argparse.ArgumentParser(prog="fetcher.main")
    p.add_argument("--modell", default=None)
    args = p.parse_args(argv)
    modell = args.modell or os.environ.get("NEWS_MODELL") or None
    jetzt = jetzt or datetime.now(timezone.utc)
    ordner = Path(ordner) if ordner is not None else ORDNER
    lade = lade or lade_alle
    frage = frage or frage_ollama
    uhr = uhr or time.monotonic

    kennung = ausgabe.slot(jetzt)
    if (ordner / f"{kennung}.json").exists():
        print(f"Ausgabe {kennung} existiert schon")
        return 0
    if modell is None:
        print("Kein Modell angegeben (--modell oder NEWS_MODELL): Lauf ohne KI", file=sys.stderr)

    quellen = lade_quellen()
    meldungen, ausgefallen = lade(quellen)
    print(f"Quellen: {len(quellen)}, ausgefallen: {len(ausgefallen)}, Meldungen gelesen: {len(meldungen)}")
    if ausgefallen:
        print("Ausgefallen: " + ", ".join(ausgefallen))
    if len(ausgefallen) * 2 > len(quellen):
        print(f"Fehler: {len(ausgefallen)} von {len(quellen)} Quellen ausgefallen, keine neue Ausgabe",
              file=sys.stderr)
        return 1

    vor = auswahl.vorauswahl(meldungen, jetzt)
    texte = erstelle_texte(vor, modell, frage, uhr, frueher(ordner), max_sekunden())
    fertig = ausgabe.baue(kennung, vor, texte, jetzt)
    if not fertig["meldungen"]:
        print("Fehler: keine Meldung übrig, keine neue Ausgabe", file=sys.stderr)
        return 1
    try:
        anzahl_vt = volltext.ergaenze(fertig, quellen)
    except Exception as e:
        print(f"Volltexte übersprungen: {type(e).__name__}", file=sys.stderr)
        anzahl_vt = sum(1 for m in fertig["meldungen"].values() if m.get("volltext"))
    ausgabe.speichere(fertig, ordner)
    print(f"Ausgabe {kennung}: {len(fertig['meldungen'])} Meldungen, "
          f"{sum(1 for t in texte.values() if t.ki)} mit KI-Überschrift")
    print(f"Volltexte: {anzahl_vt} von {len(fertig['meldungen'])}")
    print("Je Bereich: " + ", ".join(f"{b} {len(ids)}" for b, ids in fertig["themen"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
