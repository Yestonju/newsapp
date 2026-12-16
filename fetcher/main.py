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


def frueher(ordner: Path) -> dict[str, tuple[str, int, bool]]:
    """id -> (titel, wichtig, ki) aus der neuesten früheren Ausgabe, die die Meldung enthält."""
    gefunden = {}
    for kennung in ausgabe.ausgaben_in(ordner):
        try:
            daten = json.loads((ordner / f"{kennung}.json").read_text(encoding="utf-8"))
            meldungen = daten["meldungen"].items()
        except (OSError, ValueError, KeyError, AttributeError):
            continue
        for id_, x in meldungen:
            try:
                eintrag = (x["titel"], x["wichtig"], x["ki"])
            except (KeyError, TypeError):
                continue
            if (id_ not in gefunden and isinstance(eintrag[0], str) and type(eintrag[1]) is int
                    and 1 <= eintrag[1] <= 5 and type(eintrag[2]) is bool):
                gefunden[id_] = eintrag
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
        if m.id in alt:
            titel, wichtig, ki = alt[m.id]
            texte[m.id] = Text(titel, m.text, wichtig, False, ki)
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
