"""Feeds lesen: RSS 2.0, RDF und Atom nach Meldung umwandeln.

Feed-Inhalt sind untrusted Daten: er wird nur als Text gelesen, nie als Anweisung.
Nur Standardbibliothek.
"""
import hashlib
import html
import json
import re
import socket
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from fetcher.volltext import bloecke, brauchbar, ist_apod, seite_erlaubt

ZEITLIMIT = 20
MAX_BYTES = 3_000_000
PARALLEL = 8
MAX_AUTOR = 120
USER_AGENT = "Mozilla/5.0 (compatible; RSS reader)"
QUELLEN_DATEI = Path(__file__).with_name("sources.json")


@dataclass
class Meldung:
    id: str
    bereich: str
    quelle: str
    sprache: str
    titel: str
    text: str
    url: str
    zeit: datetime
    ki: bool
    max_anteil: float = 1.0  # Lizenz: höchstens dieser Anteil der Ausgabe je Host
    autor: str = ""  # leer, wenn der Feed keinen Namen nennt
    lizenz: str = ""  # Name und Adresse der Lizenz aus sources.json
    lizenz_url: str = ""
    volltext: list = field(default_factory=list)
    offline: bool = False  # ohne Netz lesbar (Volltext vorhanden oder von der Quellseite ladbar)


def pruefsumme(m: Meldung) -> str:
    """Kurzer Wert über Originaltitel und Text. Ändert sich eines davon, gilt die frühere KI-Überschrift nicht mehr."""
    return hashlib.sha256(json.dumps([m.titel, m.text]).encode("utf-8")).hexdigest()[:16]


def _anteil(quelle: dict) -> float:
    w = quelle.get("max_anteil", 1.0)
    if type(w) not in (int, float) or not 0 < w <= 1:  # auch NaN fällt durch
        return 1.0
    return float(w)


def lade_quellen(pfad=QUELLEN_DATEI) -> list[dict]:
    return json.loads(Path(pfad).read_text(encoding="utf-8"))


class _NurHttpsUmleitung(urllib.request.HTTPRedirectHandler):
    """Folgt Umleitungen nur zu https-Adressen."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.lower().startswith("https://"):
            raise ValueError("Umleitung auf Nicht-https verweigert")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def hole(url: str) -> bytes:
    """Lädt einen Feed (https, 20 s, höchstens 3 MB). Wirft bei Fehlern."""
    if not url.lower().startswith("https://"):
        raise ValueError("nur https erlaubt")
    opener = urllib.request.build_opener(_NurHttpsUmleitung)
    anfrage = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with opener.open(anfrage, timeout=ZEITLIMIT) as antwort:
        daten = antwort.read(MAX_BYTES + 1)
    if len(daten) > MAX_BYTES:
        raise ValueError("Feed größer als 3 MB")
    return daten


_SKRIPT = re.compile(r"<(script|style)\b.*?(?:</\1\s*>|\Z)", re.I | re.S)
_TAG = re.compile(r"<[A-Za-z/!][^>]*>")
_LEER = re.compile(r"\s+")


def _bereinige(s: str | None) -> str:
    if not s:
        return ""
    s = html.unescape(s)  # zuerst, damit maskierte Tags (&lt;script&gt;) erkannt werden
    s = _SKRIPT.sub(" ", s)
    s = _TAG.sub(" ", s)
    return _LEER.sub(" ", s).strip()


def _name(tag) -> str:
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _kind(eintrag, *namen):
    for k in eintrag:
        if _name(k.tag) in namen:
            yield k


def _link(eintrag) -> str:
    for k in _kind(eintrag, "link"):
        if k.get("href"):  # Atom
            if k.get("rel", "alternate") == "alternate":
                return k.get("href").strip()
        elif k.text and k.text.strip():
            return k.text.strip()
    return ""


def _zeit(eintrag) -> datetime | None:
    for k in _kind(eintrag, "pubDate", "date", "published", "updated"):
        roh = (k.text or "").strip()
        if not roh:
            continue
        try:
            z = datetime.fromisoformat(roh)
        except ValueError:
            try:
                z = parsedate_to_datetime(roh)
            except (TypeError, ValueError):
                continue
        if z.tzinfo is None:
            return z.replace(tzinfo=timezone.utc)
        return z.astimezone(timezone.utc)
    return None


def _text(eintrag) -> str:
    for namen in (("description", "summary"), ("encoded", "content")):
        for k in _kind(eintrag, *namen):
            t = _bereinige("".join(k.itertext()))
            if t:
                return t
    return ""


def _ohne_ns(el: ET.Element) -> ET.Element:
    """Kopiert ein XML-Element ohne Namensräume (für XHTML in Atom-content)."""
    wurzel = ET.Element(_name(el.tag), {_name(a): v for a, v in el.attrib.items()})
    wurzel.text = el.text
    wurzel.tail = el.tail
    stapel = [(el, wurzel)]
    while stapel:
        alt, neu = stapel.pop()
        for kind in alt:
            if not isinstance(kind.tag, str):
                continue
            kopie = ET.Element(_name(kind.tag), {_name(a): v for a, v in kind.attrib.items()})
            kopie.text = kind.text
            kopie.tail = kind.tail
            neu.append(kopie)
            stapel.append((kind, kopie))
    return wurzel


def _volltext_html(eintrag) -> str:
    """Rohes HTML aus content:encoded oder Atom content. Bei type='xhtml' werden die Kindelemente serialisiert."""
    for k in _kind(eintrag, "encoded", "content"):
        if (k.get("type") or "").strip().lower() == "xhtml":
            teile = [ET.tostring(_ohne_ns(c), encoding="unicode", method="html")
                     for c in k if isinstance(c.tag, str)]
            roh = "".join(teile).strip()
        else:
            roh = "".join(k.itertext()).strip()
        if roh:
            return roh
    return ""


_NUR_KOPFZEILE = re.compile(r".{0,80}\w{3}, \d{2}/\d{2}/\d{4} - \d{2}:\d{2}")


def _ohne_kopfzeile(text: str, titel: str) -> str:
    """Manche Feeds (Monopol) liefern als Text nur Titel, Autor und Datum. Das ist kein Anreißer: dann leer."""
    if text.startswith(titel) and _NUR_KOPFZEILE.fullmatch(text[len(titel):].strip()):
        return ""
    return text


# Drupal-Feeds mit deutschem Datum (Wiarda): Titel, Konto und Datum, danach der ganze Artikel.
_KOPF_MIT_ARTIKEL = re.compile(r".{0,80}?\b(?:Mo|Di|Mi|Do|Fr|Sa|So)\., \d{2}\.\d{2}\.\d{4} - \d{2}:\d{2}")
_H5 = re.compile(r"<h5\b[^>]*>(.*?)</h5\s*>", re.I | re.S)


def _anreisser(eintrag, titel: str) -> str:
    """Anreißer der Meldung. Steht in description der ganze Artikel samt Kopf, zählt nur der Untertitel (h5)."""
    text = _text(eintrag)
    if text.startswith(titel) and _KOPF_MIT_ARTIKEL.match(text[len(titel):]):
        roh = "".join("".join(k.itertext()) for k in _kind(eintrag, "description"))
        m = _H5.search(roh)
        return _bereinige(m.group(1)) if m else ""
    return _ohne_kopfzeile(text, titel)


_EMAIL = re.compile(r"[^\s<>()]+@[^\s<>()]+")
_KEIN_NAME = {"admin", "administrator", "webmaster", "editor", "redaktion", "uclarus"}


def _person(s: str | None) -> str:
    """Name ohne E-Mail-Adresse und Klammern. Leer, wenn kein Name übrig bleibt."""
    s = _EMAIL.sub(" ", _bereinige(s))
    s = re.sub(r"^\s*\((.*)\)\s*$", r"\1", s)  # RSS-Form: adresse (Name)
    s = _LEER.sub(" ", s.replace("()", " ")).strip(" ,;")
    if not re.search(r"[^\W\d_]", s) or re.search(r"https?:|www\.", s, re.I) or s.lower() in _KEIN_NAME:
        return ""
    return s


def _autor(eintrag) -> str:
    """Autoren aus dc:creator, sonst aus author (Atom: name). Höchstens MAX_AUTOR Zeichen, gekürzt mit "u. a."."""
    namen = [_person(k.text) for k in _kind(eintrag, "creator")]
    if not any(namen):
        namen = []
        for k in _kind(eintrag, "author"):
            name = next(_kind(k, "name"), None)
            if name is None:
                namen.append(_person(k.text))
                continue
            p = _person(name.text)
            # In Atom steht je author genau eine Person. "Vorname Nachname, Beruf, Universität": nur der Name zählt.
            vorne = p.split(",", 1)[0].strip()
            namen.append(vorne if " " in vorne else p)
    namen = list(dict.fromkeys(n for n in namen if n))
    ganz = ", ".join(namen)
    if len(ganz) <= MAX_AUTOR:
        return ganz
    platz = MAX_AUTOR - len(" u. a.")
    while len(namen) > 1 and len(", ".join(namen)) > platz:
        namen.pop()
    return ", ".join(namen)[:platz].rstrip(" ,") + " u. a."


def _lizenz(quelle: dict) -> tuple[str, str]:
    name, url = quelle.get("lizenz"), quelle.get("lizenz_url")
    return (name if isinstance(name, str) else "",
            url if isinstance(url, str) and url.startswith("https://") else "")


# Häufige Funktionswörter. Wörter, die es in beiden Sprachen gibt (in, an, was, war, will, hat, am, also), fehlen bewusst.
ENGLISCH = frozenset("""the of and with for from is are were that this its after how why what has have been be by at on to
their they it who which not can could may would should than into about over more new""".split())
_DEUTSCH = frozenset("""der die das den dem des und oder ist sind wird werden wurde nicht ein eine einen einem einer mit für
auf von vom zu zum zur im bei nach über aus dass als wie auch sich""".split())
_EU_SPRACHE = re.compile(r"https://ec\.europa\.eu/commission/presscorner/detail/([a-z]{2})/", re.I)


def erkenne_sprache(text: str, sonst: str) -> str:
    """"de" oder "en" nach der Mehrheit der Funktionswörter, bei Gleichstand `sonst`."""
    woerter = re.findall(r"[^\W\d_]+", text.lower())
    de = sum(w in _DEUTSCH for w in woerter)
    en = sum(w in ENGLISCH for w in woerter)
    return sonst if de == en else "de" if de > en else "en"


def _sprache(quelle: dict, url: str, titel: str, text: str) -> str:
    eu = _EU_SPRACHE.match(url)
    if eu:
        return eu.group(1).lower()
    if quelle.get("sprache_pruefen") is True:
        return erkenne_sprache(f"{titel} {text}", quelle["sprache"])
    return quelle["sprache"]


def lies_feed(xml: bytes, quelle: dict) -> list[Meldung]:
    """Wandelt Feed-Bytes in Meldungen um. Wirft bei kaputtem XML (ValueError/ParseError).
    Felder der Quelle: `nur_von` (Anfang der Adresse, andere Meldungen entfallen), `hoechstens` (nur die neuesten)."""
    if re.search(rb"<!ENTITY", xml, re.I):
        raise ValueError("DTD mit Entities nicht erlaubt")
    wurzel = ET.fromstring(xml)
    lizenz, lizenz_url = _lizenz(quelle)
    ergebnis = []
    for e in wurzel.iter():
        if _name(e.tag) not in ("item", "entry"):
            continue
        titel = _bereinige("".join(next(_kind(e, "title"), ET.Element("x")).itertext()))
        url = _link(e)
        zeit = _zeit(e)
        if not titel or zeit is None or not url.lower().startswith("https://"):
            continue
        if not url.startswith(quelle.get("nur_von", "")):
            continue
        text = _anreisser(e, titel)
        vt = brauchbar(bloecke(_volltext_html(e)), text) if quelle.get("volltext") == "feed" and not ist_apod(url) else []
        ergebnis.append(Meldung(
            id=hashlib.sha256(url.encode("utf-8")).hexdigest()[:12],
            bereich=quelle["bereich"],
            quelle=quelle["name"],
            sprache=_sprache(quelle, url, titel, text),
            titel=titel,
            text=text,
            url=url,
            zeit=zeit,
            ki=quelle.get("ki") is True,
            max_anteil=_anteil(quelle),
            autor=_autor(e),
            lizenz=lizenz,
            lizenz_url=lizenz_url,
            volltext=vt,
            offline=seite_erlaubt(url) if quelle.get("volltext") == "seite" else bool(vt),
        ))
    if "hoechstens" in quelle:
        ergebnis = sorted(ergebnis, key=lambda m: m.zeit, reverse=True)[:quelle["hoechstens"]]
    return ergebnis


def _fehlerart(e: Exception) -> str:
    """Feste Fehlerart für das öffentliche Protokoll. Nie Text aus der Antwort, Adresse oder Fehlermeldung."""
    if isinstance(e, urllib.error.HTTPError):
        return f"HTTP {e.code}"
    if isinstance(e, (TimeoutError, socket.timeout)):
        return "Zeitüberschreitung"
    if isinstance(e, urllib.error.URLError):
        if isinstance(e.reason, (TimeoutError, socket.timeout)):
            return "Zeitüberschreitung"
        return "Netzwerkfehler"
    if isinstance(e, ET.ParseError):
        return "Ungültiges XML"
    if isinstance(e, ValueError) and str(e) == "Feed größer als 3 MB":  # feste eigene Meldung aus `hole`
        return "Feed zu groß"
    return type(e).__name__


def _eine_quelle(quelle: dict):
    try:
        return lies_feed(hole(quelle["url"]), quelle)
    except Exception as e:
        print(f"{quelle['name']}: {_fehlerart(e)}", file=sys.stderr)
        return None


def lade_alle(quellen: list[dict]) -> tuple[list[Meldung], list[str]]:
    """Lädt alle Quellen parallel. Rückgabe: Meldungen und Namen ausgefallener Quellen."""
    with ThreadPoolExecutor(PARALLEL) as pool:
        ergebnisse = list(pool.map(_eine_quelle, quellen))
    meldungen, ausgefallen = [], []
    for q, r in zip(quellen, ergebnisse):
        if r is None:
            ausgefallen.append(q["name"])
        else:
            meldungen.extend(r)
    return meldungen, ausgefallen
