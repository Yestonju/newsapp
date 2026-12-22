"""Vorauswahl: alte, zukünftige, werbliche und doppelte Meldungen entfernen. Nur Standardbibliothek."""
import re
from dataclasses import replace
from datetime import datetime, timedelta
from urllib.parse import parse_qsl, urlencode, urlsplit

from fetcher.feeds import Meldung
from fetcher.texte import zahlen

HAUPTBEREICHE = ["medizin", "psychologie", "wissenschaft", "weltpolitik"]
BEREICHE = HAUPTBEREICHE + ["inland", "europa", "wirtschaft", "technik", "ki", "weltraum", "umwelt", "recht",
                            "kultur", "sport", "gesellschaft", "ernaehrung", "bildung", "geschichte"]
LANGSAM = {"ernaehrung", "bildung", "geschichte", "psychologie", "umwelt", "weltraum"}  # bis 7 Tage
MAX_ALTER = timedelta(hours=24)
MAX_ALTER_MITTEL = timedelta(days=3)  # Ratgeber und Hintergrund, nicht tagesaktuell
MAX_ALTER_LANGSAM = timedelta(days=7)
MITTEL = frozenset({"medizin", "gesellschaft", "kultur"})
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
_WORT = re.compile(r"[^\W_]+")
MIN_GEMEINSAM = 3
_ENDUNGEN = ("ens", "en", "es", "er", "e", "n", "s")
# Verneinungen und Gegenteile: auf nur einer Seite verhindern sie die Zusammenlegung.
_GEGENTEIL = frozenset("""nicht kein keine keiner keinen keinem keines nie ohne ab gegen gescheitert abgelehnt dementiert
not no never without""".split())
# Wiederholungen und frühere Ämter: ebenfalls ein anderes Ereignis. "ex" steht für "Ex-Minister".
_WIEDERHOLUNG = frozenset("erneut wieder ex".split())
_ORDNUNG = frozenset("""zweite zweiter zweites zweiten zweitem
dritte dritter drittes dritten drittem""".split())


def _stamm(w: str) -> str:
    if w in _ORDNUNG:
        return w[:5]  # zweit, dritt: alle Beugungen sind dasselbe Wort
    if len(w) > 5:
        for e in _ENDUNGEN:
            if w.endswith(e):
                return w[:-len(e)]
    return w


def _woerter(titel: str) -> list[str]:
    """Inhaltswörter in der Reihenfolge ihres ersten Auftretens: ohne Stoppwörter, auf den Wortstamm gekürzt."""
    ergebnis = []
    for w in _WORT.findall(titel.lower()):
        if not (w.isdigit() or (len(w) > 2 and w not in _STOPP)):
            continue
        s = w if w.isdigit() else _stamm(w)
        if s not in ergebnis:
            ergebnis.append(s)
    return ergebnis


def _unterschiede(titel: str) -> frozenset:
    """Wörter, die auf beiden Seiten gleich vorkommen müssen. Ordnungszahlen zählen unabhängig von der Beugung."""
    woerter = _WORT.findall(titel.lower())
    return (frozenset(w for w in woerter if w in _GEGENTEIL or w in _WIEDERHOLUNG)
            | frozenset(_stamm(w) for w in woerter if w in _ORDNUNG))


class _Titel:
    """Vorbereitete Angaben eines Titels für den Vergleich."""

    def __init__(self, m: Meldung):
        self.woerter = _woerter(m.titel)
        self.menge = frozenset(self.woerter)
        self.zahlen = zahlen(m.titel, m.sprache)
        self.unterschiede = _unterschiede(m.titel)


def _gleiches_ereignis(a: _Titel, b: _Titel) -> bool:
    """Streng, damit nichts Falsches zusammenkommt. Alle Bedingungen müssen gelten:
    mindestens 3 gemeinsame Wörter, eine Seite hat nur Wörter der anderen (Teilmenge), gleiche Reihenfolge der
    gemeinsamen Wörter, gleiche Zahlen, keine einseitige Verneinung,
    kein einseitiges Gegenteil, keine einseitige Wiederholung."""
    gemeinsam = a.menge & b.menge
    if len(gemeinsam) < MIN_GEMEINSAM:
        return False
    if not (a.menge <= b.menge or b.menge <= a.menge):
        return False
    if [w for w in a.woerter if w in gemeinsam] != [w for w in b.woerter if w in gemeinsam]:
        return False
    return a.zahlen == b.zahlen and a.unterschiede == b.unterschiede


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
    grenze = (MAX_ALTER_LANGSAM if m.bereich in LANGSAM
              else MAX_ALTER_MITTEL if m.bereich in MITTEL else MAX_ALTER)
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
    titel = [_Titel(m) for m in kandidaten]

    def rang(i):
        m = kandidaten[i]
        return (m.max_anteil < 1.0, not m.ki, -m.zeit.timestamp(), i)

    # Beste zuerst: wer zuerst kommt, ist der behaltene Eintrag seiner Gruppe. Neue Meldungen werden nur mit dem
    # behaltenen Eintrag verglichen (keine Ketten), gleiche Adresse zählt mit jedem Mitglied.
    gruppen: list[list[int]] = []
    nach_url: dict[str, int] = {}
    nach_wort: dict[str, set] = {}  # Wort -> Gruppen, deren behaltener Eintrag es enthält
    for i in sorted(range(len(kandidaten)), key=rang):
        ziel = nach_url.get(urls[i])
        if ziel is None:
            zaehler: dict[int, int] = {}
            for w in titel[i].menge:
                for g in nach_wort.get(w, ()):
                    zaehler[g] = zaehler.get(g, 0) + 1
            for g in sorted(g for g, n in zaehler.items() if n >= MIN_GEMEINSAM):
                if _gleiches_ereignis(titel[i], titel[gruppen[g][0]]):
                    ziel = g
                    break
        if ziel is None:
            ziel = len(gruppen)
            gruppen.append([])
            for w in titel[i].menge:
                nach_wort.setdefault(w, set()).add(ziel)
        gruppen[ziel].append(i)
        nach_url.setdefault(urls[i], ziel)

    ergebnis = {b: [] for b in BEREICHE}
    for mitglieder in sorted(gruppen, key=min):
        m = kandidaten[mitglieder[0]]
        quellen = {kandidaten[i].quelle for i in mitglieder}
        ergebnis.setdefault(m.bereich, []).append((m, len(quellen)))
    return ergebnis
