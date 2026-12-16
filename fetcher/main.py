"""Eine Ausgabe erstellen: Feeds lesen, auswählen, Überschriften prüfen, speichern.

Aufruf: python -m fetcher.main [--modell NAME]   (oder Umgebungsvariable NEWS_MODELL)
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

from fetcher import ausgabe, auswahl
from fetcher.feeds import Meldung, lade_alle, lade_quellen
from fetcher.texte import Text, frage_ollama, schreibe

ORDNER = Path(__file__).resolve().parent.parent / "ausgabe"
MAX_AUFRUFE = 60
MAX_SEKUNDEN = 40 * 60
MAX_KANDIDATEN = 12
FEHLER_IN_FOLGE = 3


class _KeineKi(Exception):
    pass


def _keine_ki(modell, prompt):
    raise _KeineKi()


def _ohne_ki(m: Meldung) -> Text | None:
    """Verhalten ohne KI laut texte.schreibe (Regeln bleiben dort). Dessen Protokollzeile wird unterdrückt."""
    with contextlib.redirect_stderr(io.StringIO()):
        return schreibe(m, "", _keine_ki)


def _lies_ausgabe(pfad: Path) -> dict[str, tuple[str, int, bool, bool]]:
    """Meldungen einer früheren Ausgabe: id -> (titel, wichtig, ki, bewertet). Wirft ValueError, wenn die Datei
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
            ergebnis[id_] = (titel, wichtig, ki, bewertet)
    return ergebnis


def frueher(ordner: Path) -> dict[str, tuple[str, int, bool, bool]]:
    """id -> (titel, wichtig, ki, bewertet) aus der neuesten früheren Ausgabe, die die Meldung enthält.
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


def erstelle_texte(vor: dict, modell: str | None, frage, uhr, alt: dict) -> dict[str, Text]:
    texte: dict[str, Text] = {}
    alle = [m for liste in vor.values() for m, _ in liste]
    for m in alle:
        if m.id in alt and (alt[m.id][3] or not m.ki):  # nur bewertete KI-Ergebnisse, Quellen ohne KI immer
            titel, wichtig, ki, bewertet = alt[m.id]
            texte[m.id] = Text(titel, m.text, wichtig, False, ki, bewertet)
    offen = [m for m in alle if m.id not in texte]
    reihum = _kandidaten(vor, set(texte))
    start = uhr()
    zustand = {"aufrufe": 0, "fehler": 0, "tot": modell is None}

    def echt(name, prompt):
        zustand["aufrufe"] += 1
        try:
            antwort = frage(name, prompt)
        except Exception as e:
            zustand["fehler"] += 1
            if zustand["fehler"] >= FEHLER_IN_FOLGE and not zustand["tot"]:
                zustand["tot"] = True
                print(f"Ollama nicht erreichbar ({type(e).__name__}) nach {FEHLER_IN_FOLGE} Fehlern in Folge: "
                      "keine weiteren KI-Aufrufe in diesem Lauf", file=sys.stderr)
            raise
        zustand["fehler"] = 0
        return antwort

    mit_ki = set()
    for m in reihum:
        if zustand["tot"] or zustand["aufrufe"] >= MAX_AUFRUFE or uhr() - start >= MAX_SEKUNDEN:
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
    texte = erstelle_texte(vor, modell, frage, uhr, frueher(ordner))
    fertig = ausgabe.baue(kennung, vor, texte, jetzt)
    if not fertig["meldungen"]:
        print("Fehler: keine Meldung übrig, keine neue Ausgabe", file=sys.stderr)
        return 1
    ausgabe.speichere(fertig, ordner)
    print(f"Ausgabe {kennung}: {len(fertig['meldungen'])} Meldungen, "
          f"{sum(1 for t in texte.values() if t.ki)} mit KI-Überschrift")
    print("Je Bereich: " + ", ".join(f"{b} {len(ids)}" for b, ids in fertig["themen"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
