"""Vorauswahl: alte, zukünftige, werbliche und doppelte Meldungen entfernen. Nur Standardbibliothek."""
import re
from dataclasses import replace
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
mit nach gegen von vor vom zum zur über unter nicht noch nur wie wird werden wurde sind ist war hat haben sich sie wir ihr
the and for with from that this are was were has have not but its into over after about than more new out
""".split())
# Rahmenwörter kommen in sehr vielen Überschriften vor und sagen nichts über das Ereignis.
_RAHMEN = set("""zahl steigt steigen sinkt sinken beschließt beschließen beschlossen einigt stimmt gewinnt bleibt bleiben
unverändert neue neuer neues neuen zeigt zeigen gezeigt laut mehr weniger wegen droht soll sollen kommt gibt geht nun
jetzt erneut deutlich weiter weitere erstmals bericht warnt warnen meldet melden schlägt
""".split())
_WORT = re.compile(r"[^\W_]+")
_ZAHL = re.compile(r"[0-9]+(?:[.,][0-9]+)*")
MIN_GEMEINSAM = 3
MIN_ANTEIL_KLEINER = 0.8  # gemeinsame Wörter / Wörter des kürzeren Titels
MIN_ANTEIL_GROESSER = 0.5  # gemeinsame Wörter / Wörter des längeren Titels
_ENDUNGEN = ("ens", "en", "es", "er", "e", "n", "s")


def _stamm(w: str) -> str:
    if len(w) > 5:
        for e in _ENDUNGEN:
            if w.endswith(e):
                return w[:-len(e)]
    return w


def _woerter(titel: str) -> frozenset:
    """Inhaltswörter: ohne Stoppwörter und Rahmenwörter, grob auf den Wortstamm gekürzt. Zahlen zählen mit."""
    ergebnis = set()
    for w in _WORT.findall(titel.lower()):
        if w.isdigit():
            ergebnis.add(w)
        elif len(w) > 2 and w not in _STOPP and w not in _RAHMEN:
            ergebnis.add(_stamm(w))
    return frozenset(ergebnis)


def _zahlen(titel: str) -> frozenset:
    return frozenset(_ZAHL.findall(titel))


def _aehnlich(a: frozenset, b: frozenset, za: frozenset = frozenset(), zb: frozenset = frozenset()) -> bool:
    """Gleiches Ereignis? Strenger als nötig: eine verpasste Doppelte ist besser als eine falsche Zusammenlegung.
    Verschiedene Zahlen (keine Teilmenge der anderen) verbieten die Zusammenlegung."""
    if not a or not b:
        return False
    if za and zb and not (za <= zb or zb <= za):
        return False
    gemeinsam = len(a & b)
    return (gemeinsam >= MIN_GEMEINSAM and gemeinsam / min(len(a), len(b)) > MIN_ANTEIL_KLEINER
            and gemeinsam / max(len(a), len(b)) >= MIN_ANTEIL_GROESSER)


# ---------------------------------------------------------------- Bereich KI

def _w(muster: str, flags=re.I) -> re.Pattern:
    """Ganzes Wort oder Wortteil mit Bindestrich (KI-Modell)."""
    return re.compile(rf"(?<![^\W_]){muster}(?![^\W_])", flags)


_KI_STARK = [
    _w("KI", 0), _w("AI", 0),
    _w(r"k(?:ü|ue)nstlich\w*\s+intelligen\w*"), _w(r"chatbots?"), _w(r"sprachmodell\w*"),
    _w(r"openai(?:s)?"), _w(r"chatgpt(?:s)?"), _w(r"anthropic(?:s)?"), _w(r"deepmind(?:s)?"),
    _w(r"machine\s+learning"), _w(r"maschinell\w*\s+lern\w*"),
]
_KI_SCHWACH = [_w("claude"), _w("gemini"), _w("mistral"), _w("copilot")]
_KI_ZUSATZ = [_w(r"modell\w*"), _w(r"app"), _w(r"assistent\w*"), _w(r"google"), _w(r"microsoft")]


def ist_ki_thema(titel: str, text: str = "") -> bool:
    """Titel handelt von künstlicher Intelligenz. Mehrdeutige Namen (Claude, Gemini, Mistral, Copilot)
    brauchen einen zweiten Hinweis in Titel oder Text."""
    if any(p.search(titel) for p in _KI_STARK):
        return True
    schwach = [p for p in _KI_SCHWACH if p.search(titel)]
    if not schwach:
        return False
    gesamt = f"{titel}\n{text}"
    if any(p.search(gesamt) for p in _KI_STARK + _KI_ZUSATZ):
        return True
    return any(p.search(gesamt) for p in _KI_SCHWACH if p not in schwach) or len(schwach) > 1


# ---------------------------------------------------------------- Vorauswahl

def _im_fenster(m: Meldung, jetzt: datetime) -> bool:
    grenze = MAX_ALTER_LANGSAM if m.bereich in LANGSAM else MAX_ALTER
    return -MAX_ZUKUNFT <= jetzt - m.zeit <= grenze


def _url_oder_none(m: Meldung):
    try:
        return normiere_url(m.url)
    except ValueError:  # z. B. "https://[abc/x"
        return None


def vorauswahl(meldungen: list[Meldung], jetzt: datetime) -> dict[str, list[tuple[Meldung, int]]]:
    """Alle 18 Bereiche als Schlüssel. Je Bereich Paare (Meldung, Zahl verschiedener Quellen zum Ereignis).
    Technik-Meldungen über künstliche Intelligenz wandern nach ki (Bereich ki hat keine eigenen Feeds).
    Vorrang bei Doppelten: Quelle ohne Anteilsgrenze, dann mit KI, dann die neueste, dann Eingabereihenfolge."""
    kandidaten, urls = [], []
    for m in meldungen:
        if not _im_fenster(m, jetzt) or ist_werbung(m.titel):
            continue
        u = _url_oder_none(m)
        if u is None:
            continue
        if m.bereich == "technik" and ist_ki_thema(m.titel, m.text):
            m = replace(m, bereich="ki")
        kandidaten.append(m)
        urls.append(u)
    woerter = [_woerter(m.titel) for m in kandidaten]
    zahlen = [_zahlen(m.titel) for m in kandidaten]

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
            if n >= MIN_GEMEINSAM and _aehnlich(ws, woerter[j], zahlen[i], zahlen[j]):
                verbinde(i, j)
        for w in ws:
            nach_wort.setdefault(w, []).append(i)

    gruppen: dict[int, list[int]] = {}
    for i in range(len(kandidaten)):
        gruppen.setdefault(wurzel(i), []).append(i)

    def rang(i):
        m = kandidaten[i]
        return (m.max_anteil < 1.0, not m.ki, -m.zeit.timestamp(), i)

    ergebnis = {b: [] for b in BEREICHE}
    for mitglieder in sorted(gruppen.values(), key=min):
        bester = min(mitglieder, key=rang)
        quellen = {kandidaten[i].quelle for i in mitglieder}
        m = kandidaten[bester]
        ergebnis.setdefault(m.bereich, []).append((m, len(quellen)))
    return ergebnis
