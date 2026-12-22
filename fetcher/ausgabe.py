"""Eine Ausgabe bauen und speichern. Nur Standardbibliothek.

Format: siehe Rückgabe von `baue` und tests/test_ausgabe.py. Lesbare Ausgaben liegen in `ausgabe/` und werden nie
committet; die Verschlüsselung nach `app/data/` ist ein eigener Schritt.
"""
import json
import os
import re
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from fetcher.auswahl import BEREICHE, HAUPTBEREICHE
from fetcher.feeds import Meldung, pruefsumme
from fetcher.texte import Text

WIEN = ZoneInfo("Europe/Vienna")
AUFBEWAHREN_TAGE = 7
MAX_SPALTE = 3
MAX_THEMA = 8
MAX_AUSSERDEM = 3
_DATEI = re.compile(r"^(\d{4}-\d{2}-\d{2})-(08|14|20)\.json$")


def slot(jetzt: datetime) -> str:
    """Ausgabe-Kennung in Wiener Zeit: 05:00-11:59 -08, 12:00-17:59 -14, sonst -20 (nach Mitternacht Vortag)."""
    if jetzt.tzinfo is None:
        raise ValueError("jetzt braucht eine Zeitzone")
    lokal = jetzt.astimezone(WIEN)
    h = lokal.hour
    tag = lokal.date()
    if h < 5:
        tag -= timedelta(days=1)
    nr = "08" if 5 <= h < 12 else "14" if 12 <= h < 18 else "20"
    return f"{tag.isoformat()}-{nr}"


def _schluessel(eintrag):
    """Sortierschlüssel: wichtig, Quellenzahl, offline lesbar, Zeit (je absteigend). eintrag = (Meldung, Anzahl, Text)."""
    m, n, t = eintrag
    return (-t.wichtig, -n, not m.offline, -m.zeit.timestamp())


def _host(m: Meldung) -> str:
    try:
        return (urlsplit(m.url).hostname or "").removeprefix("www.")
    except ValueError:
        return ""


def _schlechtester_ueberzaehliger(eintraege: list) -> str | None:
    """Id der am niedrigsten gereihten Meldung eines Hosts mit Anteilsgrenze, dessen Grenze überschritten ist."""
    je_host: dict[str, list] = {}
    for e in eintraege:
        if e[0].max_anteil < 1.0:
            je_host.setdefault(_host(e[0]), []).append(e)
    for host, liste in je_host.items():
        grenze = min(e[0].max_anteil for e in liste)
        if len(liste) > int(grenze * len(eintraege) + 1e-9):
            return max(liste, key=_schluessel)[0].id
    return None


def _titelseite(je_bereich: dict, gesperrt: set):
    """Wählt oben, spalten und ausserdem. Rückgabe: (oben, spalten, ausserdem) als Listen von Einträgen."""
    frei = {b: [e for e in je_bereich[b] if e[0].id not in gesperrt] for b in BEREICHE}
    oben = sorted([frei[b][0] for b in HAUPTBEREICHE if frei[b]], key=_schluessel)
    verwendet = {e[0].id for e in oben}
    spalten = {}
    for b in HAUPTBEREICHE:
        spalten[b] = [e for e in frei[b] if e[0].id not in verwendet][:MAX_SPALTE]
        verwendet |= {e[0].id for e in spalten[b]}
    uebrige = [frei[b][0] for b in BEREICHE if b not in HAUPTBEREICHE and frei[b]
               and frei[b][0][2].wichtig >= 3 and frei[b][0][0].id not in verwendet]
    return oben, spalten, sorted(uebrige, key=_schluessel)[:MAX_AUSSERDEM]


def baue(slot_id: str, auswahl: dict, texte: dict[str, Text], jetzt: datetime | None = None) -> dict:
    """Wählt die Titelseite und die Themen aus. Meldungen ohne Text in `texte` entfallen.
    Quellen mit Anteilsgrenze (max_anteil) zählen je Host: höchstens dieser Anteil der Titelseite und der ganzen
    Ausgabe, abgerundet. Überzählige, am niedrigsten gereihte fallen weg, die nächsten rücken nach."""
    jetzt = jetzt or datetime.now(timezone.utc)
    alle = {b: sorted([(m, n, texte[m.id]) for m, n in auswahl.get(b, []) if m.id in texte], key=_schluessel)
            for b in BEREICHE}
    gesperrt: set = set()  # fällt aus der ganzen Ausgabe
    nicht_vorn: set = set()  # fällt nur von der Titelseite
    while True:
        je_bereich = {b: [e for e in alle[b] if e[0].id not in gesperrt] for b in BEREICHE}
        oben, spalten, ausserdem = _titelseite(je_bereich, nicht_vorn)
        vorn = oben + ausserdem + [e for b in HAUPTBEREICHE for e in spalten[b]]
        schlecht = _schlechtester_ueberzaehliger(vorn)
        if schlecht:
            nicht_vorn.add(schlecht)
            continue
        themen = {b: je_bereich[b][:MAX_THEMA] for b in BEREICHE}
        belegt = {e[0].id: e for e in vorn}
        for b in BEREICHE:
            belegt.update({e[0].id: e for e in themen[b]})
        schlecht = _schlechtester_ueberzaehliger(list(belegt.values()))
        if schlecht:
            gesperrt.add(schlecht)
            continue
        break

    def ids(liste):
        return [e[0].id for e in liste]

    titelseite = {"oben": ids(oben), "ausserdem": ids(ausserdem), "spalten": {b: ids(spalten[b]) for b in HAUPTBEREICHE}}
    meldungen = {}
    for b in BEREICHE:
        for m, n, t in je_bereich[b]:
            if m.id in belegt:
                meldungen[m.id] = {
                    "bereich": m.bereich, "titel": t.titel, "text": t.text, "quelle": m.quelle, "url": m.url,
                    "zeit": m.zeit.astimezone(timezone.utc).isoformat(), "sprache": m.sprache, "ki": t.ki,
                    "wichtig": t.wichtig, "bewertet": t.bewertet,
                    "autor": m.autor, "lizenz": m.lizenz, "lizenz_url": m.lizenz_url,
                    "volltext": list(m.volltext),
                    "pruefsumme": pruefsumme(m) if m.ki else "",  # für die Wiederverwendung in main.py
                }
    return {"id": slot_id, "erstellt": jetzt.astimezone(WIEN).isoformat(timespec="seconds"),
            "titelseite": titelseite, "themen": {b: ids(themen[b]) for b in BEREICHE}, "meldungen": meldungen}


def _schreibe_atomar(ziel: Path, inhalt: dict) -> None:
    fd, tmp = tempfile.mkstemp(dir=ziel.parent, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(inhalt, f, ensure_ascii=False, indent=1)
            f.write("\n")
        os.replace(tmp, ziel)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _datum(dateiname: str) -> date | None:
    m = _DATEI.match(dateiname)
    if not m:
        return None
    try:
        return date.fromisoformat(m.group(1))
    except ValueError:  # z. B. 2026-99-99
        return None


def ausgaben_in(ordner: Path) -> list[str]:
    """Kennungen aller Ausgaben im Ordner, neueste zuerst. Fremde Dateien und ungültige Namen zählen nicht."""
    if not ordner.is_dir():
        return []
    return sorted((p.name[:-5] for p in ordner.iterdir() if _datum(p.name) is not None), reverse=True)


def _aufraeumen(ordner: Path, heute: date) -> None:
    """Löscht Ausgaben über 7 Tage (nach Slot-Datum) und liegengebliebene Zwischendateien. Fehler beim Löschen
    einer Datei stoppen nichts."""
    for p in list(ordner.glob(".tmp-*.json")):
        try:
            p.unlink()
        except OSError:
            pass
    for kennung in ausgaben_in(ordner):
        if _datum(kennung + ".json") < heute - timedelta(days=AUFBEWAHREN_TAGE):
            try:
                (ordner / f"{kennung}.json").unlink()
            except OSError:
                pass


def speichere(ausgabe: dict, ordner: Path) -> None:
    """Schreibt die Ausgabe über eine Zwischendatei, räumt auf (siehe `_aufraeumen`) und erneuert index.json.
    Der Index wird immer geschrieben, auch wenn das Aufräumen scheitert. Fremde Dateien bleiben unberührt."""
    ordner = Path(ordner)
    ordner.mkdir(parents=True, exist_ok=True)
    _schreibe_atomar(ordner / f"{ausgabe['id']}.json", ausgabe)
    try:
        _aufraeumen(ordner, date.fromisoformat(ausgabe["id"][:10]))
    finally:
        _schreibe_atomar(ordner / "index.json", {"ausgaben": ausgaben_in(ordner)})
