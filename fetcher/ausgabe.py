"""Eine Ausgabe bauen und speichern. Nur Standardbibliothek.

Format: siehe .superpowers/sdd/PLAN/task-5-brief.md. Lesbare Ausgaben liegen in `ausgabe/` und werden nie
committet; die Verschlüsselung nach `app/data/` ist ein eigener Schritt.
"""
import json
import os
import re
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from fetcher.auswahl import BEREICHE, HAUPTBEREICHE
from fetcher.feeds import Meldung
from fetcher.texte import Text

WIEN = ZoneInfo("Europe/Vienna")
AUFBEWAHREN_TAGE = 7
MAX_SPALTE = 3
MAX_THEMA = 8
MAX_AUSSERDEM = 3
_DATEI = re.compile(r"^(\d{4}-\d{2}-\d{2})-(08|14|20)\.json$")


def slot(jetzt: datetime) -> str:
    """Ausgabe-Kennung in Wiener Zeit: 05:00-10:59 -08, 11:00-16:59 -14, sonst -20 (nach Mitternacht Vortag)."""
    if jetzt.tzinfo is None:
        raise ValueError("jetzt braucht eine Zeitzone")
    lokal = jetzt.astimezone(WIEN)
    h = lokal.hour
    tag = lokal.date()
    if h < 5:
        tag -= timedelta(days=1)
    nr = "08" if 5 <= h < 11 else "14" if 11 <= h < 17 else "20"
    return f"{tag.isoformat()}-{nr}"


def _schluessel(eintrag):
    """Sortierschlüssel: wichtig, Quellenzahl, Zeit (je absteigend). eintrag = (Meldung, Anzahl, Text)."""
    m, n, t = eintrag
    return (-t.wichtig, -n, -m.zeit.timestamp())


def baue(slot_id: str, auswahl: dict, texte: dict[str, Text], jetzt: datetime | None = None) -> dict:
    """Wählt die Titelseite und die Themen aus. Meldungen ohne Text in `texte` entfallen."""
    jetzt = jetzt or datetime.now(timezone.utc)
    je_bereich = {}
    for b in BEREICHE:
        liste = [(m, n, texte[m.id]) for m, n in auswahl.get(b, []) if m.id in texte]
        je_bereich[b] = sorted(liste, key=_schluessel)

    oben_kand = [je_bereich[b][0] for b in HAUPTBEREICHE if je_bereich[b]]
    oben = sorted(oben_kand, key=_schluessel)
    verwendet = {e[0].id for e in oben}

    spalten = {}
    for b in HAUPTBEREICHE:
        rest = [e for e in je_bereich[b] if e[0].id not in verwendet][:MAX_SPALTE]
        spalten[b] = rest
        verwendet |= {e[0].id for e in rest}

    uebrige = [je_bereich[b][0] for b in BEREICHE if b not in HAUPTBEREICHE and je_bereich[b]
               and je_bereich[b][0][2].wichtig >= 3 and je_bereich[b][0][0].id not in verwendet]
    ausserdem = sorted(uebrige, key=_schluessel)[:MAX_AUSSERDEM]

    themen = {b: je_bereich[b][:MAX_THEMA] for b in BEREICHE}

    def ids(liste):
        return [e[0].id for e in liste]

    titelseite = {"oben": ids(oben), "ausserdem": ids(ausserdem), "spalten": {b: ids(spalten[b]) for b in HAUPTBEREICHE}}
    themen_ids = {b: ids(themen[b]) for b in BEREICHE}

    gebraucht = set(titelseite["oben"]) | set(titelseite["ausserdem"])
    gebraucht |= {i for liste in titelseite["spalten"].values() for i in liste}
    gebraucht |= {i for liste in themen_ids.values() for i in liste}
    meldungen = {}
    for b in BEREICHE:
        for m, n, t in je_bereich[b]:
            if m.id in gebraucht:
                meldungen[m.id] = {
                    "bereich": m.bereich, "titel": t.titel, "text": t.text, "quelle": m.quelle, "url": m.url,
                    "zeit": m.zeit.astimezone(timezone.utc).isoformat(), "sprache": m.sprache, "ki": t.ki,
                    "wichtig": t.wichtig,
                }
    return {"id": slot_id, "erstellt": jetzt.astimezone(WIEN).isoformat(timespec="seconds"),
            "titelseite": titelseite, "themen": themen_ids, "meldungen": meldungen}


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


def ausgaben_in(ordner: Path) -> list[str]:
    """Kennungen aller Ausgaben im Ordner, neueste zuerst. Fremde Dateien zählen nicht."""
    if not ordner.is_dir():
        return []
    return sorted((m.group(0)[:-5] for p in ordner.iterdir() if (m := _DATEI.match(p.name))), reverse=True)


def speichere(ausgabe: dict, ordner: Path) -> None:
    """Schreibt die Ausgabe über eine Zwischendatei, löscht Ausgaben über 7 Tage (nach Slot-Datum),
    erneuert index.json. Fremde Dateien bleiben unberührt."""
    ordner = Path(ordner)
    ordner.mkdir(parents=True, exist_ok=True)
    _schreibe_atomar(ordner / f"{ausgabe['id']}.json", ausgabe)
    heute = date.fromisoformat(ausgabe["id"][:10])
    for kennung in ausgaben_in(ordner):
        if date.fromisoformat(kennung[:10]) < heute - timedelta(days=AUFBEWAHREN_TAGE):
            (ordner / f"{kennung}.json").unlink()
    _schreibe_atomar(ordner / "index.json", {"ausgaben": ausgaben_in(ordner)})
