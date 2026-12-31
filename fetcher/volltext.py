"""Volltexte aus HTML-Abschnitten und Quellseiten extrahieren.

HTML- und JSON-Inhalte sind untrusted Daten: sie werden nur als Text gelesen, nie als Anweisung.
Nur Standardbibliothek.
"""
import json
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import urlsplit

MIN_WOERTER = 120
MAX_ZEICHEN = 80_000
PARALLEL = 4
MAX_SEITEN = 130
JE_HOST = 2  # gleichzeitige Seitenabrufe je Host
MAX_SEKUNDEN = 300  # danach werden keine neuen Seiten mehr begonnen

_IGNORIERT = frozenset({
    "script", "style", "noscript", "figure", "figcaption", "picture", "svg",
    "iframe", "video", "audio", "form", "button", "nav", "aside", "header",
    "footer", "table",
})
_LEER_TAGS = frozenset({
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
})
_UEBERSCHRIFTEN = frozenset({"h1", "h2", "h3", "h4", "h5", "h6"})
_GRENZEN = frozenset({
    "div", "blockquote", "li", "article", "main", "section",
    "aside", "nav", "header", "footer", "figure", "table", "form",
})
_SCHLIESST_P = _UEBERSCHRIFTEN | frozenset({
    "p", "div", "ul", "ol", "li", "blockquote", "article", "main", "section",
    "aside", "nav", "header", "footer", "figure", "table", "form", "pre",
    "dl", "address", "details",
})
_FLUSH_TAGS = _SCHLIESST_P | frozenset({"dt", "dd", "summary"})
_LEER = re.compile(r"\s+")
_EU_DETAIL = re.compile(
    r"^https://ec\.europa\.eu/commission/presscorner/detail/([a-z]{2})/([a-z0-9]+)_(\d+)_(\d+)/?(?:[?#].*)?$",
    re.I,
)


class _BlockParser(HTMLParser):
    """Liest geordnete Textblöcke aus HTML, auch bei offenen oder kaputten Tags."""

    def __init__(self, nur_bereich: bool = False):
        super().__init__(convert_charrefs=True)
        self._nur_bereich = nur_bereich
        self._stapel: list[str] = []
        self._puffer: list[str] = []
        self._puffer_art: str | None = None
        self.bloecke: list[list[str]] = []
        self._artikel_listen: list[list[list[str]]] = []
        self._main_listen: list[list[list[str]]] = []
        self._aktiv_artikel: list[list[str]] | None = None
        self._aktiv_main: list[list[str]] | None = None

    def _ist_ignoriert(self) -> bool:
        return any(t in _IGNORIERT for t in self._stapel)

    def _aktuelle_art(self) -> str | None:
        hat_absatz = False
        for t in reversed(self._stapel):
            if t in _UEBERSCHRIFTEN:
                return "h"
            if t == "blockquote":
                return "z"
            if t == "li":
                return "l"
            if t in ("p", "div"):
                hat_absatz = True
        return "p" if hat_absatz else None

    def _fuege_text(self, text: str, art: str) -> None:
        if self._puffer and self._puffer_art != art:
            self._leere()
        if not self._puffer:
            self._puffer_art = art
        self._puffer.append(text)

    def _leere(self) -> None:
        if not self._puffer:
            return
        text = _LEER.sub(" ", "".join(self._puffer)).strip()
        art = self._puffer_art
        self._puffer.clear()
        self._puffer_art = None
        if not text or not art:
            return
        if not self._nur_bereich:
            self.bloecke.append([art, text])
        elif self._aktiv_artikel is not None:
            self._aktiv_artikel.append([art, text])
        elif self._aktiv_main is not None:
            self._aktiv_main.append([art, text])

    def _schliesse_bis(self, ziele: frozenset[str], stopp: frozenset[str]) -> None:
        for i in range(len(self._stapel) - 1, -1, -1):
            t = self._stapel[i]
            if t in ziele:
                self._leere()
                del self._stapel[i:]
                return
            if t in stopp:
                return

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        if tag == "br":
            if not self._ist_ignoriert():
                art = self._aktuelle_art()
                if art is not None:
                    self._fuege_text(" ", art)
            return
        if tag in _LEER_TAGS:
            if tag == "hr" and not self._ist_ignoriert():
                self._schliesse_bis(frozenset({"p"}) | _UEBERSCHRIFTEN, _GRENZEN)
                self._leere()
            return
        if not self._ist_ignoriert():
            if tag in _SCHLIESST_P:
                self._schliesse_bis(frozenset({"p"}) | _UEBERSCHRIFTEN, _GRENZEN)
            if tag == "li":
                self._schliesse_bis(frozenset({"li"}), frozenset({"ul", "ol", "menu"}) | (_GRENZEN - {"li"}))
            if tag in _FLUSH_TAGS:
                self._leere()
            if self._nur_bereich:
                if tag == "article" and self._aktiv_artikel is None:
                    liste: list[list[str]] = []
                    self._artikel_listen.append(liste)
                    self._aktiv_artikel = liste
                elif tag == "main" and self._aktiv_main is None:
                    liste = []
                    self._main_listen.append(liste)
                    self._aktiv_main = liste
        self._stapel.append(tag)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        for i in range(len(self._stapel) - 1, -1, -1):
            if self._stapel[i] == tag:
                if any(t in _FLUSH_TAGS for t in self._stapel[i:]):
                    self._leere()
                del self._stapel[i:]
                if self._nur_bereich:
                    if self._aktiv_artikel is not None and "article" not in self._stapel:
                        self._aktiv_artikel = None
                    if self._aktiv_main is not None and "main" not in self._stapel:
                        self._aktiv_main = None
                return

    def handle_data(self, data: str) -> None:
        if not data or self._ist_ignoriert():
            return
        art = self._aktuelle_art()
        if art is not None:
            self._fuege_text(data, art)


def _woerter(b: list) -> int:
    return sum(len(t.split()) for _, t in b)


def bloecke(html_text: str) -> list[list[str]]:
    """Extrahiert geordnete Textblöcke [art, text] aus HTML. Wirft niemals."""
    if not isinstance(html_text, str) or not html_text:
        return []
    try:
        p = _BlockParser(nur_bereich=False)
        p.feed(html_text)
        p.close()
        p._leere()
        return p.bloecke
    except Exception:
        return []


def _seite_bloecke(html_text: str, article_nur_kaesten: bool = False) -> list[list[str]]:
    """Extrahiert Blöcke aus <article> (falls vorhanden), sonst <main>, sonst leer."""
    if not isinstance(html_text, str) or not html_text:
        return []
    try:
        p = _BlockParser(nur_bereich=True)
        p.feed(html_text)
        p.close()
        p._leere()
        artikel = max(p._artikel_listen, key=_woerter, default=[])
        haupt = max(p._main_listen, key=_woerter, default=[])
        # ESA nutzt <article> auch nur für kleine Kästen, der Text steht dann in <main>. Sonst gilt das nicht:
        # Ein kurzes <article> heißt anderswo Bezahlschranke, und <main> brächte nur Seitenbeiwerk.
        if article_nur_kaesten and _woerter(artikel) < MIN_WOERTER:
            return haupt
        return artikel or haupt
    except Exception:
        return []


def brauchbar(b: list, teaser: str) -> list:
    """Gibt b zurück, wenn es mindestens 120 Wörter, mindestens das 1,5-Fache des Teasers und höchstens
    80000 Zeichen hat, sonst []. Kürzt niemals."""
    if not b:
        return []
    w = _woerter(b)
    t_w = len((teaser or "").split())
    zeichen = sum(len(t) for _, t in b)
    if w >= MIN_WOERTER and w * 2 >= t_w * 3 and zeichen <= MAX_ZEICHEN:
        return b
    return []


# Seitenbeiwerk in Seitentexten. Feed-Texte bleiben immer unverändert (Lizenzen).
_MONATE = "January|February|March|April|May|June|July|August|September|October|November|December"
_DATUMSZEILE = re.compile(
    r"(?:Stand:\s*)?\d{1,2}\.\d{1,2}\.\d{4}(?:\s*[•|,]?\s*\d{1,2}[.:]\d{2}(?:\s*Uhr)?)?"
    r"|Online seit [^.!?]{0,30}?\d{1,2}[.:]\d{2} Uhr"
    rf"|\d{{1,2}} (?:{_MONATE}) \d{{4}}"
    r"|\d{1,2}\. (?:Jänner|Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember) \d{4}"
    r"(?:, \d{1,2}[.:]\d{2} Uhr)?"
)
_KASTEN_DATUM = re.compile(r"(?:[^\W\d_]+ )?\d{2}\.\d{2}\.\d{4}")  # Kopf eines Verweiskastens
_AUTORZEILE = re.compile(r"(?:[Vv]on|By) ")
_SIGNATUR = re.compile(r", (?:tagesschau|sportschau)[^,]*, \d{1,2}\.\d{1,2}\.\d{4}", re.I)
_ORF_ENDE = frozenset({"Mehr zum Thema", "Mehr zum Thema:", "Mehr zu dem Thema:", "Links:", "Link:"})
_OWID_ENDE = frozenset({"Cite this work", "Reuse this work freely"})
_OWID_VERWANDTE = "Continue reading on Our World in Data"
_OWID_ABO = "Get our latest work by email"
_BEIWERK = frozenset({"Anzeige", "Weiterlesen nach der Anzeige", "Videos by heise", "heise online Mediathek", "Peertube",
                      "Empfohlener redaktioneller Inhalt", "Link kopiert!", "Alles zum Thema", "Zum Artikel",
                      "Zum Podcast", "Zur Startseite der Sendung", "Mehr anzeigen Mehr anzeigen"})
_ZUSTIMMUNG = ("Fehler beim API Call", "hessenschau in Google-Ergebnissen", "AUDIO: ", "VIDEO: ",
               "Mit Ihrer Zustimmung wird hier ein externe", "Ich bin damit einverstanden, dass mir externe Inhalte")


def _ohne_vorspann(b: list, titel: str) -> list:
    """Entfernt Dachzeile, Überschrift, Datum und Artikelnummer vor dem ersten Textblock. Findet sich kein
    Textblock, bleibt alles."""
    behalten, datum_gesehen = [], False
    for i, (art, t) in enumerate(b):
        if _DATUMSZEILE.fullmatch(t):
            datum_gesehen = True
        elif t == titel:
            continue
        elif _AUTORZEILE.match(t):
            behalten.append(b[i])
        else:
            n = len(t.split())
            if art == "h":
                ende = datum_gesehen  # nach dem Datum ist es eine Zwischenüberschrift
            else:
                ende = (n >= 12 or (art == "l" and n >= 6)
                        or (n >= 4 and t.rstrip('"”“»«’\')] ').endswith((".", "!", "?"))))
            if ende:
                return behalten + b[i:]
    return b


def _kurzer_punkt(block: list) -> bool:
    return block[0] == "l" and len(block[1].split()) <= 5


def _ohne_nachspann(b: list) -> list:
    """Schneidet die bekannten Anhänge der Quellseiten am Ende ab."""
    # Our World in Data: verwandte Artikel (bis zu den Fußnoten), Zitier- und Nutzungshinweis
    for i, (_, t) in enumerate(b):
        if i and t == _OWID_VERWANDTE:
            weiter = next((j for j in range(i, len(b)) if b[j][1] in _OWID_ENDE | {"Endnotes"}), len(b))
            b = b[:i] + b[weiter:]
            break
    for i, (_, t) in enumerate(b):
        if i and t in _OWID_ENDE:
            b = b[:i]
            break
    # ORF: Überschrift, nach der nur noch eine Liste folgt
    for i in range(len(b) - 2, 0, -1):
        if b[i][1] in _ORF_ENDE and all(art == "l" for art, _ in b[i + 1:]):
            b = b[:i]
            break
    # LTO: Knöpfe und Zitiervorschlag
    if any(t == "Zitiervorschlag" for _, t in b):
        for i, (_, t) in enumerate(b):
            if t in ("Drucken", "Senden", "Zitieren"):
                b = b[:i]
                break
    # ESA: Teilen-Knöpfe und Newsletter
    for i, (_, t) in enumerate(b):
        if i and t == "Share this page":
            b = b[:i]
            break
    # EZB: Kontaktanschrift, davor Schlagwörter
    if b and b[-1][1] == "Media contacts":
        for i in range(len(b) - 2, 0, -1):
            if b[i][1] == "CONTACT":
                b = b[:i]
                if b[-1][1].startswith("Disclaimer Please note"):
                    for j in range(len(b) - 2, 0, -1):
                        if b[j][1] == "Related topics":
                            b = b[:j]
                            break
                break
    # Mongabay: Rückmeldung, Zitierhinweis, Redaktion und Schlagwörter
    if len(b) > 4 and b[-2] == ["h", "Topics"]:
        for i, (_, t) in enumerate(b):
            if i and (t in ("Cite this article", "Credits") or t.startswith("FEEDBACK: Use this form")):
                b = b[:i]
                break
    # Wiarda-Blog: Kommentare von Lesern
    if ["h", "Neuen Kommentar hinzufügen"] in b:
        for i, x in enumerate(b):
            if i and x in (["h", "Kommentare"], ["h", "Neuen Kommentar hinzufügen"]):
                b = b[:i]
                break
    # tagesschau und Sportschau: Sendehinweis und Schlagwörter
    sendung = False
    for i in range(len(b) - 1, 0, -1):
        # NDR und MDR: danach kommen nur noch Sendungen und Schlagwörter
        if b[i][1].startswith("Dieses Thema im Programm") and (
                len(b) - i <= 8 or all(art == "l" for art, _ in b[i + 1:])):
            b, sendung = b[:i], True
            break
    ende = len(b)
    while ende > 1 and _kurzer_punkt(b[ende - 1]):
        ende -= 1
    davor = b[ende - 1][1] if ende else ""
    if ende < len(b) and (sendung or davor.startswith("Quelle:") or _SIGNATUR.search(davor)):
        b = b[:ende]
    return b


def saeubere(b: list, titel: str) -> list:
    """Entfernt Seitenbeiwerk aus den Blöcken einer Quellseite. Nur für volltext="seite". Im Zweifel bleibt ein
    Block erhalten. Ändert keinen Text und nicht die Eingabe."""
    b = [x for x in b if x[1] not in _BEIWERK and not x[1].startswith(_ZUSTIMMUNG)]
    b = _ohne_nachspann(_ohne_vorspann(b, titel))
    # Verweiskasten: Datumskopf, Überschrift, Anriss mit "mehr" am Ende
    ergebnis, i = [], 0
    while i < len(b):
        if i + 2 < len(b) and b[i][1] == _OWID_ABO and b[i + 2][1] == "Subscribe":
            i += 3
            continue
        if (i + 2 < len(b) and _KASTEN_DATUM.fullmatch(b[i][1]) and b[i + 1][0] == "h"
                and b[i + 2][1].endswith(" mehr")):
            i += 3
            continue
        # Datum direkt nach dem ersten Absatz (ORF)
        if 1 <= len(ergebnis) <= 2 and _DATUMSZEILE.fullmatch(b[i][1]):
            i += 1
            continue
        ergebnis.append(b[i])
        i += 1
    return ergebnis


def ist_apod(url) -> bool:
    """Bild des Tages der NASA: die Seite hat nur Navigationstext."""
    try:
        return "/image-article/apod" in urlsplit(url).path
    except (ValueError, TypeError, AttributeError):
        return False


def _dekodiere(daten: bytes) -> str:
    try:
        return daten.decode("utf-8")
    except UnicodeDecodeError:
        return daten.decode("latin-1")


def seite_erlaubt(url) -> bool:
    """https, kein PDF, kein Bild des Tages."""
    if not isinstance(url, str) or not url.lower().startswith("https://"):
        return False
    try:
        pfad = urlsplit(url).path
    except ValueError:
        return False
    return not pfad.lower().endswith(".pdf") and not ist_apod(url)


def _eu_api_url(url: str) -> str | None:
    m = _EU_DETAIL.match(url)
    if not m:
        return None
    lang = m.group(1).lower()
    ref = f"{m.group(2).upper()}/{m.group(3)}/{m.group(4)}"
    return f"https://ec.europa.eu/commission/presscorner/api/documents?reference={ref}&language={lang}"


def ergaenze(ausgabe: dict, quellen: list[dict], hole=None, uhr=None, schlafe=None) -> int:
    """Lädt für Meldungen aus Quellen mit volltext='seite' und leerem Volltext die Quellseite nach
    (parallel mit 4 Threads, höchstens 2 je Host und 130 Seiten; nach 5 Minuten wird keine neue Seite mehr begonnen).
    Quellen mit `pause` (Sekunden, Crawl-delay in robots.txt) laufen daneben, eine Seite nach der anderen.
    Gibt die Gesamtzahl der Meldungen mit Volltext zurück."""
    from fetcher import feeds

    hole_fn = feeds.hole if hole is None else hole
    uhr = uhr or time.monotonic
    schlafe = schlafe or time.sleep
    pausen = {q["name"]: q["pause"] for q in quellen if q.get("pause")}
    seiten_quellen = {q["name"] for q in quellen if q.get("volltext") == "seite"}
    meldungen = ausgabe.get("meldungen", {})
    aufgaben = [
        m for m in meldungen.values()
        if isinstance(m, dict)
        and m.get("quelle") in seiten_quellen
        and not m.get("volltext")
        and seite_erlaubt(m.get("url"))
    ][:MAX_SEITEN]

    start = uhr()
    je_host: dict[str, threading.Semaphore] = {}
    sperre = threading.Lock()

    def _lade_eine(m: dict):
        try:
            url = m["url"]
            api = _eu_api_url(url)
            with sperre:
                platz = je_host.setdefault(urlsplit(url).hostname or "", threading.Semaphore(JE_HOST))
            with platz:
                if uhr() - start >= MAX_SEKUNDEN:
                    return None, None
                roh = hole_fn(url if api is None else api)
            if api is not None:
                daten = json.loads(roh.decode("utf-8"))
                res = daten.get("docuLanguageResource") if isinstance(daten, dict) else None
                inhalt = res.get("htmlContent") if isinstance(res, dict) else None
                b = bloecke(inhalt) if isinstance(inhalt, str) else []
            else:
                b = _seite_bloecke(_dekodiere(roh), (urlsplit(url).hostname or "").endswith("esa.int"))
            return brauchbar(saeubere(b, m.get("titel", "")), m.get("text", "")), None
        except Exception as e:
            return None, e

    if aufgaben:
        def _mit_pause(name: str) -> list:
            paare = []
            for m in (m for m in aufgaben if m["quelle"] == name):
                if paare:
                    schlafe(pausen[name])
                paare.append((id(m), _lade_eine(m)))
            return paare

        langsame = sorted({m["quelle"] for m in aufgaben} & set(pausen))
        schnelle = [m for m in aufgaben if m["quelle"] not in pausen]
        with (ThreadPoolExecutor(max_workers=PARALLEL) as pool,
              ThreadPoolExecutor(max_workers=max(1, len(langsame))) as neben):
            spaeter = neben.map(_mit_pause, langsame)
            fertig = {id(m): e for m, e in zip(schnelle, pool.map(_lade_eine, schnelle))}
            for paare in spaeter:
                fertig.update(paare)
        ergebnisse = [fertig[id(m)] for m in aufgaben]
        for m, (vt, fehler) in zip(aufgaben, ergebnisse):
            if fehler is not None:
                print(f"{m['quelle']}: Volltext {feeds._fehlerart(fehler)}", file=sys.stderr)
            elif vt:
                m["volltext"] = vt

    return sum(1 for m in meldungen.values() if isinstance(m, dict) and m.get("volltext"))
