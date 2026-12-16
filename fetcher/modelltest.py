"""Modelltest: dieselben 30 Meldungen mit einem Ollama-Modell durch `schreibe` schicken und messen.

Aufruf:
  python -m fetcher.modelltest --modell qwen3:8b --aus tests/daten/modelltest.json [--zeitlimit 300]
  python -m fetcher.modelltest --sammle ergebnis --md docs/MODELLTEST.md --aus tests/daten/modelltest.json
Der zweite Aufruf baut nur den Bericht, auch aus alten Ergebnisdateien und ohne neuen Lauf. Autor und Lizenz kommen
dabei immer aus der Datendatei, zugeordnet nach der Nummer (id).

Das Protokoll (stdout/stderr) zeigt nur Nummern, Zahlen und feste Gründe, nie Texte.
Die Texte stehen nur in den Ergebnisdateien. Nur Standardbibliothek.
"""
import argparse
import hashlib
import html
import io
import json
import re
import sys
import time
from contextlib import redirect_stderr
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from fetcher.feeds import Meldung
from fetcher.texte import frage_ollama, schreibe

ANZAHL = 30
ZIEL_ANZAHL = 60  # Überschriften einer Ausgabe für die Hochrechnung
FESTE_ZEIT = datetime(2026, 1, 1, tzinfo=timezone.utc)
PFLICHT = ("id", "herkunft", "quelle", "bereich", "sprache", "titel", "text", "url", "lizenz", "ki")


# ---------------------------------------------------------------- Daten

def pruefe_items(items) -> list[dict]:
    """Prüft die Datendatei: genau 30 gültige Einträge mit ki=true, eindeutige Nummern. Wirft ValueError."""
    if not isinstance(items, list) or len(items) != ANZAHL:
        raise ValueError(f"erwartet {ANZAHL} Einträge")
    ids = set()
    for x in items:
        if not isinstance(x, dict):
            raise ValueError("Eintrag ist kein Objekt")
        for k in PFLICHT:
            if k not in x:
                raise ValueError(f"Feld fehlt: {k}")
        for k in ("id", "herkunft", "quelle", "bereich", "sprache", "titel", "text", "url", "lizenz"):
            if not isinstance(x[k], str):
                raise ValueError(f"{x.get('id')}: {k} ist kein Text")
        if not x["id"] or x["id"] in ids:
            raise ValueError("Nummer leer oder doppelt")
        ids.add(x["id"])
        if x["herkunft"] not in ("echt", "erfunden"):
            raise ValueError(f"{x['id']}: herkunft")
        if x["sprache"] not in ("de", "en"):
            raise ValueError(f"{x['id']}: sprache")
        if not x["titel"].strip() or not x["lizenz"].strip():
            raise ValueError(f"{x['id']}: Titel oder Lizenz leer")
        if not x["url"].startswith("https://"):
            raise ValueError(f"{x['id']}: url nicht https")
        for k in ("autor", "lizenz_url"):  # Pflicht nur bei freien Lizenzen
            if not isinstance(x.get(k, ""), str):
                raise ValueError(f"{x['id']}: {k} ist kein Text")
        if "CC BY" in x["lizenz"] and not (x.get("autor", "").strip()
                                           and x.get("lizenz_url", "").startswith("https://")):
            raise ValueError(f"{x['id']}: Autor oder Lizenz-Adresse fehlt")
        if x["ki"] is not True:
            raise ValueError(f"{x['id']}: ki muss true sein")
    return items


def lade_items(pfad) -> list[dict]:
    return pruefe_items(json.loads(Path(pfad).read_text(encoding="utf-8")))


def zu_meldung(x: dict) -> Meldung:
    return Meldung(
        id=hashlib.sha256(x["id"].encode("utf-8")).hexdigest()[:12], bereich=x["bereich"], quelle=x["quelle"],
        sprache=x["sprache"], titel=x["titel"], text=x["text"], url=x["url"], zeit=FESTE_ZEIT, ki=x["ki"],
    )


# ---------------------------------------------------------------- Messung

def _grund(stderr: str) -> str:
    """Fester Grund aus der Zeile "<id>: <Grund>" von `schreibe` (steht nur dort, nie Text)."""
    zeilen = [z for z in stderr.splitlines() if ": " in z]
    return zeilen[-1].split(": ", 1)[1].strip() if zeilen else ""


def messe_eine(x: dict, modell: str, frage: Callable[[str, str], dict],
               uhr: Callable[[], float] = time.perf_counter) -> dict:
    """Eine Meldung durch `schreibe`. Die Hülle um `frage` merkt sich Rohantwort und Sekunden."""
    m = zu_meldung(x)
    notiz: dict = {"roh": None, "sekunden": 0.0, "fehler": ""}

    def huelle(mod: str, prompt: str) -> dict:
        start = uhr()
        try:
            a = frage(mod, prompt)
            notiz["roh"] = a
            return a
        except Exception as e:
            notiz["fehler"] = type(e).__name__
            raise
        finally:
            notiz["sekunden"] = round(uhr() - start, 2)

    puffer = io.StringIO()
    with redirect_stderr(puffer):
        t = schreibe(m, modell, huelle)
    grund = _grund(puffer.getvalue())
    if t is not None and t.bewertet:
        status, grund = "angenommen", ""
    else:
        status = "verworfen"
        grund = grund or notiz["fehler"] or "unbekannt"
    roh = notiz["roh"] if isinstance(notiz["roh"], dict) else None
    return {
        "id": x["id"], "herkunft": x["herkunft"], "quelle": x["quelle"], "titel": x["titel"],
        "text": x["text"], "url": x["url"], "lizenz": x["lizenz"],
        "autor": x.get("autor", ""), "lizenz_url": x.get("lizenz_url", ""), "falle": x.get("falle", ""),
        "ki_roh": roh["titel"] if roh and isinstance(roh.get("titel"), str) else None,
        "angezeigt": t.titel if t is not None else None,
        "ki_ueberschrift_gezeigt": bool(t is not None and t.ki),
        "weggelassen": t is None,
        "status": status, "grund": grund,
        "wichtig": roh.get("wichtig") if roh else None,
        "werbung": roh.get("werbung") if roh else None,
        "anreisser": roh.get("anreisser") if roh else None,
        "sekunden": notiz["sekunden"],
    }


def hochrechnung(erste: float, uebrige: list[float], ziel: int = ZIEL_ANZAHL) -> float:
    """Sekunden für `ziel` Überschriften: einmal Laden (erster Aufruf) plus der Mittelwert der übrigen je weiteren."""
    if not uebrige:
        return round(erste, 1)
    return round(erste + sum(uebrige) / len(uebrige) * (ziel - 1), 1)


def messe(modell: str, items: list[dict], frage: Callable[[str, str], dict] = frage_ollama,
          uhr: Callable[[], float] = time.perf_counter, melde: Callable[[str], None] = print) -> dict:
    anfang = uhr()
    ergebnisse = []
    for i, x in enumerate(items, 1):
        e = messe_eine(x, modell, frage, uhr)
        ergebnisse.append(e)
        melde(f"{i}/{len(items)} {x['id']}: {e['status']}, {e['sekunden']} s")
    gesamt = round(uhr() - anfang, 1)
    zeiten = [e["sekunden"] for e in ergebnisse]
    erste = zeiten[0] if zeiten else 0.0
    uebrige = zeiten[1:]
    return {
        "modell": modell,
        "anzahl": len(ergebnisse),
        "gesamt_sekunden": gesamt,
        "erster_aufruf_sekunden": erste,
        "mittel_sekunden_ohne_erste": round(sum(uebrige) / len(uebrige), 2) if uebrige else 0.0,
        "hochrechnung_60_sekunden": hochrechnung(erste, uebrige),
        "angenommen": sum(1 for e in ergebnisse if e["status"] == "angenommen"),
        "verworfen": sum(1 for e in ergebnisse if e["status"] == "verworfen"),
        "meldungen": ergebnisse,
    }


def dateiname(modell: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", modell) + ".json"


# ---------------------------------------------------------------- Bericht

def _zelle(s) -> str:
    """Text für eine Markdown-Tabellenzelle: kein Umbruch, kein |, keine Tags."""
    if s is None:
        return "-"
    s = html.escape(str(s), quote=False)
    return re.sub(r"\s+", " ", s).replace("|", "\\|").strip() or "-"


def _min(sekunden: float) -> str:
    return f"{sekunden / 60:.1f}".replace(".", ",")


def baue_bericht(modelle: list[dict]) -> str:
    """Ein lesbares Markdown aus den Ergebnisdateien aller Modelle."""
    modelle = sorted(modelle, key=lambda r: r["modell"])
    z = ["# Modelltest", "",
         "Dieselben 30 Meldungen mit jedem Modell, auf einem GitHub-Runner (4 Kerne, 16 GB, ohne Grafikchip).",
         "Die Überschrift wird von `schreibe` geprüft: Zahlen müssen im Feed-Text stehen. Die inhaltliche Prüfung "
         "(erfundene Fakten, gutes Deutsch) macht ein Mensch an den Beispielen unten.", "",
         "## Übersicht", "",
         "| Modell | Gesamt (Min.) | 1. Aufruf (s, mit Laden) | Mittel je Meldung (s) | Hochrechnung 60 (Min.) "
         "| angenommen | verworfen |",
         "|---|---|---|---|---|---|---|"]
    for r in modelle:
        z.append(f"| {_zelle(r['modell'])} | {_min(r['gesamt_sekunden'])} | {r['erster_aufruf_sekunden']} "
                 f"| {r['mittel_sekunden_ohne_erste']} | {_min(r['hochrechnung_60_sekunden'])} "
                 f"| {r['angenommen']} | {r['verworfen']} |")
    z += ["", "Grenze: höchstens 40 Minuten für 60 Überschriften.", "", "## Meldungen", "",
          "Die KI-Überschriften sind geänderte Fassungen der Originale. KI-Überschriften zu Texten unter CC BY-SA 4.0 "
          "stehen unter derselben Lizenz. Feed-Texte über 500 Zeichen sind gekürzt.", ""]
    if not modelle:
        return "\n".join(z) + "\n"
    nach_modell = [{e["id"]: e for e in r["meldungen"]} for r in modelle]
    for e in modelle[0]["meldungen"]:
        z.append(f"### {_zelle(e['id'])}: {_zelle(e['quelle'])}")
        z.append("")
        z.append(f"- Original-Überschrift: {_zelle(e['titel'])}")
        text = re.sub(r"\s+", " ", e["text"]).strip()
        z.append(f"- Feed-Text: {_zelle(text[:500] + (' ...' if len(text) > 500 else '')) if text else '(leer)'}")
        z.append(f"- Autor: {_zelle(e.get('autor') or 'nicht angegeben')}")
        z.append(f"- Lizenz: {_zelle(e['lizenz'])}" + (f", {_zelle(e['lizenz_url'])}" if e.get("lizenz_url") else ""))
        z.append(f"- Link: {_zelle(e['url'])}")
        if e.get("falle"):
            z.append(f"- Prüfpunkt: {_zelle(e['falle'])}")
        z += ["", "| Modell | Angezeigt | KI-Antwort (roh) | Status | wichtig | Werbung | Anreißer | s |",
              "|---|---|---|---|---|---|---|---|"]
        for r, tabelle in zip(modelle, nach_modell):
            m = tabelle.get(e["id"])
            if m is None:
                z.append(f"| {_zelle(r['modell'])} | - | - | fehlt | - | - | - | - |")
                continue
            status = m["status"] + (f" ({m['grund']})" if m["grund"] else "")
            angezeigt = "(weggelassen)" if m["weggelassen"] else m["angezeigt"]
            z.append(f"| {_zelle(r['modell'])} | {_zelle(angezeigt)} | {_zelle(m['ki_roh'])} | {_zelle(status)} "
                     f"| {_zelle(m['wichtig'])} | {_zelle(m['werbung'])} | {_zelle(m['anreisser'])} "
                     f"| {m['sekunden']} |")
        z.append("")
    return "\n".join(z) + "\n"


def ergaenze(ergebnisse: list[dict], items: list[dict]) -> None:
    """Setzt Autor, Lizenz und Lizenz-Adresse aus der Datendatei ein, zugeordnet nach der Nummer.
    Wirft ValueError, wenn eine Nummer fehlt oder zu einer anderen Adresse gehört."""
    nach_id = {x["id"]: x for x in items}
    for r in ergebnisse:
        for e in r["meldungen"]:
            x = nach_id.get(e["id"])
            if x is None or x["url"] != e["url"]:
                raise ValueError(f"{e['id']}: passt nicht zur Datendatei")
            e.update(autor=x.get("autor", ""), lizenz=x["lizenz"], lizenz_url=x.get("lizenz_url", ""))


def sammle(ordner, ziel_md, items: list[dict]) -> int:
    ergebnisse = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(ordner).glob("*.json"))]
    if not ergebnisse:
        raise ValueError("keine Ergebnisdateien gefunden")
    ergaenze(ergebnisse, items)
    Path(ziel_md).parent.mkdir(parents=True, exist_ok=True)
    Path(ziel_md).write_text(baue_bericht(ergebnisse), encoding="utf-8", newline="\n")
    return len(ergebnisse)


# ---------------------------------------------------------------- Aufruf

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Modelltest mit Ollama")
    p.add_argument("--aus", required=True, help="Datendatei mit den 30 Meldungen")
    p.add_argument("--modell", help="Ollama-Modellname, z. B. qwen3:8b")
    p.add_argument("--nach", help="Ergebnisdatei (Standard: ergebnis/<modell>.json)")
    p.add_argument("--zeitlimit", type=float, default=None,
                   help="Sekunden je KI-Aufruf (Standard: ZEITLIMIT_KI), für große Modelle auf langsamer CPU")
    p.add_argument("--sammle", help="Ordner mit Ergebnisdateien: Bericht bauen statt messen")
    p.add_argument("--md", default="docs/MODELLTEST.md", help="Berichtsdatei für --sammle")
    a = p.parse_args(argv)
    try:
        items = lade_items(a.aus)
        if a.sammle:
            print(f"{sammle(a.sammle, a.md, items)} Modelle im Bericht")
            return 0
        if not a.modell:
            p.error("--modell fehlt")
        if a.zeitlimit is not None and not 0 < a.zeitlimit <= 3600:
            p.error("--zeitlimit muss zwischen 0 und 3600 Sekunden liegen")

        def frage(modell: str, prompt: str) -> dict:
            return frage_ollama(modell, prompt, zeitlimit=a.zeitlimit)

        r = messe(a.modell, items, frage)
        ziel = Path(a.nach) if a.nach else Path("ergebnis") / dateiname(a.modell)
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"{a.modell}: {r['angenommen']} angenommen, {r['verworfen']} verworfen, gesamt {r['gesamt_sekunden']} s, "
              f"1. Aufruf {r['erster_aufruf_sekunden']} s, Hochrechnung 60: {r['hochrechnung_60_sekunden']} s")
        return 0
    except (ValueError, OSError) as e:
        print(f"Fehler: {type(e).__name__}: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
