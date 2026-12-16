"""Vorauswahl: alte, zukünftige, werbliche und doppelte Meldungen entfernen. Nur Standardbibliothek."""
import re
from datetime import datetime, timedelta
from urllib.parse import parse_qsl, urlencode, urlsplit

from fetcher.feeds import Meldung

HAUPTBEREICHE = ["medizin", "psychologie", "wissenschaft", "weltpolitik"]
BEREICHE = HAUPTBEREICHE + ["inland", "europa", "wirtschaft", "technik", "ki", "weltraum", "umwelt", "recht",
                            "kultur", "sport", "gesellschaft", "ernaehrung", "bildung", "geschichte"]
LANGSAM = {"ernaehrung", "bildung", "geschichte", "psychologie", "umwelt", "weltraum"}  # bis 7 Tage
MAX_ALTER = timedelta(hours=24)
MAX_ALTER_LANGSAM = timedelta(days=7)
MAX_ZUKUNFT = timedelta(hours=1)

# ---------------------------------------------------------------- Werbung

_WERBUNG = re.compile(
    r"(?<![^\W_])(anzeige|advertorial|gewinnspiel|im\s+test|kaufberatung|rabatt|gutschein|sponsored)(?![^\W_])",
    re.I)
# "Anzeige" im Sinne von Strafanzeige ist keine Werbung.
_POLIZEI_DANACH = re.compile(r"\s+(gegen|wegen|erstattet|erstatten|erstattete)(?![^\W_])", re.I)
_POLIZEI_DAVOR = re.compile(r"(erstattet|erstatten|erstattete|erstattest)\s+(eine\s+|die\s+|der\s+)?$", re.I)


def ist_werbung(titel: str) -> bool:
    for m in _WERBUNG.finditer(titel):
        if m.group(1).lower() == "anzeige" and (
                _POLIZEI_DANACH.match(titel, m.end()) or _POLIZEI_DAVOR.search(titel[:m.start()])):
            continue
        return True
    return False


# ---------------------------------------------------------------- Doppelte

_TRACKING = re.compile(r"^(utm_.*|fbclid|gclid|dclid|msclkid|mc_[a-z]+|ref|ref_src|cmpid|wt_[a-z_]+|xtor|"
                       r"at_[a-z_]+|piwik_[a-z_]+|_ga|igshid|ocid|ito|spm|source|campaign)$", re.I)


def normiere_url(url: str) -> str:
    t = urlsplit(url.strip())
    host = t.netloc.lower().removeprefix("www.")
    pfad = t.path.rstrip("/")
    abfrage = sorted((k, v) for k, v in parse_qsl(t.query, keep_blank_values=True) if not _TRACKING.match(k))
    return f"{host}{pfad}" + (f"?{urlencode(abfrage)}" if abfrage else "")


_STOPP = set("""der die das den dem des ein eine einen einem einer eines und oder aber auch als auf aus bei bis für
mit nach von vor zum zur zum über unter nicht noch nur wie wird werden wurde sind ist war hat haben sich sie wir ihr
the and for with from that this are was were has have not but its into over after about than more new out
""".split())
_WORT = re.compile(r"[^\W_]+")
MIN_GEMEINSAM = 3
MIN_ANTEIL = 0.5


def _woerter(titel: str) -> frozenset:
    return frozenset(w for w in _WORT.findall(titel.lower()) if len(w) > 2 and w not in _STOPP)


def _aehnlich(a: frozenset, b: frozenset) -> bool:
    if not a or not b:
        return False
    gemeinsam = len(a & b)
    return gemeinsam >= MIN_GEMEINSAM and gemeinsam / min(len(a), len(b)) >= MIN_ANTEIL


# ---------------------------------------------------------------- Vorauswahl

def _im_fenster(m: Meldung, jetzt: datetime) -> bool:
    grenze = MAX_ALTER_LANGSAM if m.bereich in LANGSAM else MAX_ALTER
    return -MAX_ZUKUNFT <= jetzt - m.zeit <= grenze


def vorauswahl(meldungen: list[Meldung], jetzt: datetime) -> dict[str, list[tuple[Meldung, int]]]:
    """Alle 18 Bereiche als Schlüssel. Je Bereich Paare (Meldung, Zahl verschiedener Quellen zum Ereignis).
    Vorrang bei Doppelten: Quelle mit KI, dann Reihenfolge der Eingabe (= Reihenfolge in sources.json)."""
    kandidaten = [m for m in meldungen if _im_fenster(m, jetzt) and not ist_werbung(m.titel)]
    urls = [normiere_url(m.url) for m in kandidaten]
    woerter = [_woerter(m.titel) for m in kandidaten]

    eltern = list(range(len(kandidaten)))

    def wurzel(i):
        while eltern[i] != i:
            eltern[i] = eltern[eltern[i]]
            i = eltern[i]
        return i

    def verbinde(i, j):
        eltern[max(wurzel(i), wurzel(j))] = min(wurzel(i), wurzel(j))

    nach_url, nach_wort = {}, {}
    for i, (u, ws) in enumerate(zip(urls, woerter)):
        if u in nach_url:
            verbinde(i, nach_url[u])
        else:
            nach_url[u] = i
        zaehler = {}
        for w in ws:
            for j in nach_wort.get(w, ()):
                zaehler[j] = zaehler.get(j, 0) + 1
        for j, n in zaehler.items():
            if n >= MIN_GEMEINSAM and _aehnlich(ws, woerter[j]):
                verbinde(i, j)
        for w in ws:
            nach_wort.setdefault(w, []).append(i)

    gruppen: dict[int, list[int]] = {}
    for i in range(len(kandidaten)):
        gruppen.setdefault(wurzel(i), []).append(i)

    ergebnis = {b: [] for b in BEREICHE}
    for mitglieder in sorted(gruppen.values(), key=min):
        bester = min(mitglieder, key=lambda i: (not kandidaten[i].ki, i))
        quellen = {kandidaten[i].quelle for i in mitglieder}
        m = kandidaten[bester]
        ergebnis.setdefault(m.bereich, []).append((m, len(quellen)))
    return ergebnis
