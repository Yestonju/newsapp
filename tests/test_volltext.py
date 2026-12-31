import io
import json
import socket
import threading
import time
import unittest
import urllib.error
from contextlib import redirect_stderr
from unittest import mock

from fetcher import feeds, volltext
from fetcher.volltext import bloecke, brauchbar, ergaenze, saeubere


def woerter(n: int, prefix: str = "wort") -> str:
    return " ".join(f"{prefix}{i}" for i in range(1, n + 1))


class BloeckeTest(unittest.TestCase):
    def test_arten_und_reihenfolge(self):
        html = (
            "<h1>Titel eins</h1>"
            "<p>Erster Absatz mit <b>fett</b> und <a href='https://example.org'>Link</a>.</p>"
            "<h2>Untertitel</h2>"
            "<div>Direkter Text im Container</div>"
            "<ul><li>Punkt eins</li><li>Punkt zwei</li></ul>"
            "<blockquote><p>Ein Zitat im Absatz.</p></blockquote>"
            "<h6>Kleiner Titel</h6>"
        )
        self.assertEqual(bloecke(html), [
            ["h", "Titel eins"],
            ["p", "Erster Absatz mit fett und Link."],
            ["h", "Untertitel"],
            ["p", "Direkter Text im Container"],
            ["l", "Punkt eins"],
            ["l", "Punkt zwei"],
            ["z", "Ein Zitat im Absatz."],
            ["h", "Kleiner Titel"],
        ])

    def test_alle_ueberschriften_h1_bis_h6(self):
        html = "".join(f"<h{i}>Kopf {i}</h{i}>" for i in range(1, 7))
        self.assertEqual(bloecke(html), [["h", f"Kopf {i}"] for i in range(1, 7)])

    def test_zitat_und_liste_direkt_und_mit_absatz(self):
        html = (
            "<blockquote>Direktes Zitat</blockquote>"
            "<blockquote><p>Zitat eins</p><p>Zitat zwei</p></blockquote>"
            "<ol><li><p>Listenabsatz</p></li><li>Ohne p</li></ol>"
        )
        self.assertEqual(bloecke(html), [
            ["z", "Direktes Zitat"],
            ["z", "Zitat eins"],
            ["z", "Zitat zwei"],
            ["l", "Listenabsatz"],
            ["l", "Ohne p"],
        ])

    def test_div_gemischt_mit_absatz(self):
        html = "<div>Anfang <p>Mitte</p> Ende</div>"
        self.assertEqual(bloecke(html), [["p", "Anfang"], ["p", "Mitte"], ["p", "Ende"]])

    def test_entities_leerzeichen_und_br(self):
        html = "<p>  Eins &amp; Zwei<br>Drei<br/>Vier &nbsp;&nbsp; &#8211; &quot;Fünf&quot;\n\tSechs  </p>"
        self.assertEqual(bloecke(html), [["p", 'Eins & Zwei Drei Vier – "Fünf" Sechs']])

    def test_keine_leeren_bloecke(self):
        html = "<p>   </p><div>&nbsp;<br></div><h2></h2><li>\n\t</li><p>Inhalt</p>"
        self.assertEqual(bloecke(html), [["p", "Inhalt"]])

    def test_ignorierte_elemente_mit_inhalt(self):
        ignoriert = (
            "script", "style", "noscript", "figure", "figcaption", "picture", "svg",
            "iframe", "video", "audio", "form", "button", "nav", "aside", "header",
            "footer", "table",
        )
        teile = ["<p>Davor</p>"]
        for tag in ignoriert:
            teile.append(f"<{tag}><p>Versteckt {tag}</p><div>Mehr {tag}</div></{tag}>")
        teile.append("<p>Danach</p>")
        self.assertEqual(bloecke("".join(teile)), [["p", "Davor"], ["p", "Danach"]])

    def test_inline_ignoriertes_element_trennt_absatz_nicht(self):
        html = "<p>Hallo <svg><title>Symbol</title></svg> Welt <button>Kopieren</button> heute.</p>"
        self.assertEqual(bloecke(html), [["p", "Hallo Welt heute."]])

    def test_selbstschliessendes_ignoriertes_element(self):
        html = "<svg/><iframe src='https://example.org'/><p>Sichtbar</p>"
        self.assertEqual(bloecke(html), [["p", "Sichtbar"]])

    def test_kaputtes_html_offene_tags(self):
        html = "<p>Erster Absatz<p>Zweiter Absatz<h2>Titel<p>Dritter<ul><li>Eins<li>Zwei</ul><p>Ende"
        self.assertEqual(bloecke(html), [
            ["p", "Erster Absatz"],
            ["p", "Zweiter Absatz"],
            ["h", "Titel"],
            ["p", "Dritter"],
            ["l", "Eins"],
            ["l", "Zwei"],
            ["p", "Ende"],
        ])

    def test_offenes_aside_schluckt_nicht_nach_elternende(self):
        html = "<div><aside><p>Hinweis im Kasten</p></div><p>Echter Absatz danach</p>"
        self.assertEqual(bloecke(html), [["p", "Echter Absatz danach"]])

    def test_offenes_aside_mit_innerem_div_und_elternende(self):
        html = "<div><aside><div>Innen</div>Noch im Kasten</div><p>Danach sichtbar</p>"
        self.assertEqual(bloecke(html), [["p", "Danach sichtbar"]])

    def test_offener_button_im_absatz_verliert_vortext_nicht(self):
        html = "<p>Wichtiger Text <button>Aktion</p><p>Folgetext</p>"
        self.assertEqual(bloecke(html), [["p", "Wichtiger Text"], ["p", "Folgetext"]])

    def test_wirft_niemals(self):
        for kaputt in ("", None, 123, "<<<<<>>>>>", "</p></div></aside>", "<div>" * 2000 + "<p>Tief</p>"):
            with self.subTest(kaputt=str(kaputt)[:20]):
                erg = bloecke(kaputt)
                self.assertIsInstance(erg, list)


class BrauchbarTest(unittest.TestCase):
    def test_zu_kurz_unter_120_woertern(self):
        b = [["p", woerter(119)]]
        self.assertEqual(brauchbar(b, "kurz"), [])

    def test_genau_120_woerter_reicht(self):
        b = [["h", woerter(10)], ["p", woerter(110)]]
        self.assertEqual(brauchbar(b, woerter(80)), b)

    def test_faktor_gegenueber_teaser(self):
        b150 = [["p", woerter(150)]]
        self.assertEqual(brauchbar(b150, woerter(100)), b150)
        self.assertEqual(brauchbar([["p", woerter(149)]], woerter(100)), [])
        self.assertEqual(brauchbar([["p", woerter(151)]], woerter(101)), [])
        self.assertEqual(brauchbar([["p", woerter(152)]], woerter(101)), [["p", woerter(152)]])

    def test_leerer_teaser(self):
        b = [["p", woerter(120)]]
        self.assertEqual(brauchbar(b, ""), b)

    def test_hoechstens_80000_zeichen_und_nie_kuerzen(self):
        # 120 Wörter + Fülltext bis exakt 80000 bzw. 80001 Zeichen
        basis = woerter(120) + " "
        genau = [["p", basis + "a" * (80_000 - len(basis))]]
        zu_lang = [["p", basis + "a" * (80_001 - len(basis))]]
        self.assertEqual(brauchbar(genau, "kurz"), genau)
        self.assertEqual(brauchbar(zu_lang, "kurz"), [])


class ErgaenzeTest(unittest.TestCase):
    def _ausgabe(self, meldungen):
        return {"id": "2026-12-16-08", "meldungen": meldungen}

    def _meldung(self, quelle, url, text="Kurzer Anreisser", volltext=None):
        return {
            "bereich": "wissenschaft",
            "titel": "Geheimer Titel ABC",
            "text": text,
            "quelle": quelle,
            "url": url,
            "volltext": [] if volltext is None else volltext,
        }

    def test_article_hat_vorrang_vor_main(self):
        quellen = [{"name": "SeiteQ", "volltext": "seite"}]
        ausg = self._ausgabe({
            "a": self._meldung("SeiteQ", "https://example.org/artikel"),
            "b": self._meldung("SeiteQ", "https://example.org/nur-main"),
            "c": self._meldung("SeiteQ", "https://example.org/nichts"),
        })
        seiten = {
            "https://example.org/artikel": (
                f"<html><body><main><p>{woerter(200, 'main')}</p>"
                f"<article><h1>Kopf</h1><p>{woerter(130, 'art')}</p><aside><p>Werbung</p></aside></article>"
                "</main></body></html>"
            ).encode(),
            "https://example.org/nur-main": (
                f"<html><body><header><p>Kopf</p></header>"
                f"<main><p>{woerter(130, 'haupt')}</p></main>"
                "<footer><p>Fuss</p></footer></body></html>"
            ).encode(),
            "https://example.org/nichts": f"<html><body><div><p>{woerter(150, 'los')}</p></div></body></html>".encode(),
        }
        anzahl = ergaenze(ausg, quellen, hole=lambda u: seiten[u])
        self.assertEqual(anzahl, 2)
        self.assertEqual(ausg["meldungen"]["a"]["volltext"], [["p", woerter(130, "art")]])
        self.assertEqual(ausg["meldungen"]["b"]["volltext"], [["p", woerter(130, "haupt")]])
        self.assertEqual(ausg["meldungen"]["c"]["volltext"], [])

    def test_kurzes_article_faellt_nicht_auf_main_zurueck(self):
        quellen = [{"name": "SeiteQ", "volltext": "seite"}]
        ausg = self._ausgabe({"a": self._meldung("SeiteQ", "https://example.org/kurz")})
        html = f"<main><p>{woerter(200, 'main')}</p><article><p>Zu kurz</p></article></main>".encode()
        self.assertEqual(ergaenze(ausg, quellen, hole=lambda u: html), 0)
        self.assertEqual(ausg["meldungen"]["a"]["volltext"], [])

    def test_article_in_aside_zaehlt_nicht(self):
        quellen = [{"name": "SeiteQ", "volltext": "seite"}]
        ausg = self._ausgabe({"a": self._meldung("SeiteQ", "https://example.org/aside")})
        html = (f"<aside><article><p>Hinweis</p></article></aside>"
                f"<main><p>{woerter(130, 'haupt')}</p></main>").encode()
        self.assertEqual(ergaenze(ausg, quellen, hole=lambda u: html), 1)
        self.assertEqual(ausg["meldungen"]["a"]["volltext"], [["p", woerter(130, "haupt")]])

    def test_eu_presseraum_api_json(self):
        quellen = [{"name": "EU-Kommission Presse", "volltext": "seite"}]
        detail = "https://ec.europa.eu/commission/presscorner/detail/de/ip_26_1234"
        erwartet_api = "https://ec.europa.eu/commission/presscorner/api/documents?reference=IP/26/1234&language=de"
        ausg = self._ausgabe({"eu": self._meldung("EU-Kommission Presse", detail)})
        aufrufe = []

        def hole(url):
            aufrufe.append(url)
            return json.dumps({
                "docuLanguageResource": {"htmlContent": f"<h3>Mitteilung</h3><p>{woerter(140, 'eu')}</p>"}
            }).encode("utf-8")

        anzahl = ergaenze(ausg, quellen, hole=hole)
        self.assertEqual(anzahl, 1)
        self.assertEqual(aufrufe, [erwartet_api])
        self.assertEqual(ausg["meldungen"]["eu"]["volltext"], [["p", woerter(140, "eu")]])

    def test_pdf_und_nicht_https_und_andere_quellen_uebersprungen(self):
        quellen = [
            {"name": "SeiteQ", "volltext": "seite"},
            {"name": "FeedQ", "volltext": "feed"},
            {"name": "OhneQ"},
        ]
        ausg = self._ausgabe({
            "pdf": self._meldung("SeiteQ", "https://example.org/bericht.pdf"),
            "pdf_q": self._meldung("SeiteQ", "https://example.org/bericht.PDF?v=1"),
            "http": self._meldung("SeiteQ", "http://example.org/unsicher"),
            "schon": self._meldung("SeiteQ", "https://example.org/da", volltext=[["p", woerter(130)]]),
            "feed_leer": self._meldung("FeedQ", "https://example.org/f1"),
            "feed_da": self._meldung("FeedQ", "https://example.org/f2", volltext=[["p", woerter(130)]]),
            "ohne": self._meldung("OhneQ", "https://example.org/o1"),
        })
        aufrufe = []

        def hole(url):
            aufrufe.append(url)
            return b""

        anzahl = ergaenze(ausg, quellen, hole=hole)
        self.assertEqual(aufrufe, [])
        self.assertEqual(anzahl, 2)  # schon + feed_da

    def test_hoechstens_130_seiten(self):
        quellen = [{"name": "SeiteQ", "volltext": "seite"}]
        meldungen = {f"m{i:02d}": self._meldung("SeiteQ", f"https://example.org/a/{i}") for i in range(140)}
        ausg = self._ausgabe(meldungen)
        aufrufe = []
        html = f"<article><p>{woerter(130)}</p></article>".encode()

        def hole(url):
            aufrufe.append(url)
            return html

        anzahl = ergaenze(ausg, quellen, hole=hole)
        self.assertEqual(len(aufrufe), 130)
        self.assertEqual(anzahl, 130)

    def test_parallel_mit_4_threads(self):
        quellen = [{"name": "SeiteQ", "volltext": "seite"}]
        ausg = self._ausgabe({f"m{i}": self._meldung("SeiteQ", f"https://example.org/{i}") for i in range(8)})
        aktiv = 0
        spitze = 0
        sperre = threading.Lock()
        html = f"<article><p>{woerter(130)}</p></article>".encode()

        def hole(url):
            nonlocal aktiv, spitze
            with sperre:
                aktiv += 1
                spitze = max(spitze, aktiv)
            time.sleep(0.03)
            with sperre:
                aktiv -= 1
            return html

        self.assertEqual(ergaenze(ausg, quellen, hole=hole), 8)
        self.assertGreaterEqual(spitze, 2)
        self.assertLessEqual(spitze, 4)

    def test_fehler_protokoll_ohne_titel_url_text(self):
        quellen = [{"name": "EZB", "volltext": "seite"}]
        geheim_url = "https://example.org/geheim-pfad?token=XYZ"
        ausg = self._ausgabe({
            "f1": self._meldung("EZB", geheim_url, text="Geheimer Teasertext"),
            "f2": self._meldung("EZB", "https://example.org/zeit"),
            "ok": self._meldung("EZB", "https://example.org/ok"),
        })

        def hole(url):
            if url == geheim_url:
                raise urllib.error.HTTPError(url, 404, "Not Found Secret", {}, None)
            if url.endswith("/zeit"):
                raise socket.timeout("timed out secret")
            return f"<main><p>{woerter(130)}</p></main>".encode()

        err = io.StringIO()
        with redirect_stderr(err):
            anzahl = ergaenze(ausg, quellen, hole=hole)
        self.assertEqual(anzahl, 1)
        zeilen = err.getvalue().splitlines()
        self.assertEqual(zeilen, ["EZB: Volltext HTTP 404", "EZB: Volltext Zeitüberschreitung"])
        self.assertNotIn("Geheim", err.getvalue())
        self.assertNotIn("example.org", err.getvalue())
        self.assertNotIn("Secret", err.getvalue())

    def test_pause_zwischen_seiten_derselben_quelle(self):
        quellen = [{"name": "Langsam", "volltext": "seite", "pause": 10}, {"name": "S", "volltext": "seite"}]
        ausg = self._ausgabe({
            "a": self._meldung("Langsam", "https://l.example/a"), "b": self._meldung("Langsam", "https://l.example/b"),
            "c": self._meldung("Langsam", "https://l.example/c"), "d": self._meldung("S", "https://s.example/d")})
        folge = []

        def hole(url):
            folge.append(url)
            return f"<article><p>{url} {woerter(130)}</p></article>".encode()

        self.assertEqual(ergaenze(ausg, quellen, hole=hole, schlafe=folge.append), 4)
        self.assertEqual([x for x in folge if x != "https://s.example/d"],
                         ["https://l.example/a", 10, "https://l.example/b", 10, "https://l.example/c"])
        for m in ausg["meldungen"].values():
            self.assertIn(m["url"], m["volltext"][0][1])

    def test_standard_hole_ist_feeds_hole(self):
        quellen = [{"name": "SeiteQ", "volltext": "seite"}]
        ausg = self._ausgabe({"a": self._meldung("SeiteQ", "https://example.org/a")})
        html = f"<article><p>{woerter(130)}</p></article>".encode()
        with mock.patch.object(feeds, "hole", return_value=html) as spion:
            self.assertEqual(ergaenze(ausg, quellen), 1)
        spion.assert_called_once_with("https://example.org/a")


def p(text):
    return ["p", text]


def h(text):
    return ["h", text]


def li(text):
    return ["l", text]


LANG = "Die erfundene Gemeinde Beispielhausen baut im kommenden Jahr eine neue Holzbrücke über den Bach."
WEITER = "Danach folgt ein zweiter erfundener Absatz."


class SaeubereTest(unittest.TestCase):
    def test_vorspann_faellt_weg(self):
        b = [p("Chronik"), h("Neue Brücke"), p("Stand: 22.12.2026 • 10:05 Uhr"), p("61692"),
             p("22.12.2026 11.29"), p(LANG), p(WEITER)]
        self.assertEqual(saeubere(b, "Neue Brücke"), [p(LANG), p(WEITER)])

    def test_lange_ueberschrift_und_titel_fallen_weg(self):
        titel = "eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf"
        self.assertEqual(saeubere([h("Dach " + titel), p(titel), p(LANG)], titel), [p(LANG)])

    def test_autorzeile_kurzer_satz_und_listenpunkte_bleiben(self):
        kurz = "Die Brücke ist offen."
        punkt = li("Der Gemeinderat hat die Brücke beschlossen")
        self.assertEqual(saeubere([p("Von Erika Muster, Studio Nirgendwo"), p(LANG)], "T"),
                         [p("Von Erika Muster, Studio Nirgendwo"), p(LANG)])
        self.assertEqual(saeubere([li("PRESS RELEASE"), punkt, p(LANG)], "T"), [punkt, p(LANG)])
        self.assertEqual(saeubere([p("HomeBeispiele"), p(kurz), p(LANG)], "T"), [p(kurz), p(LANG)])

    def test_zwischenueberschrift_nach_datum_bleibt(self):
        b = [h("Titel"), p("18 December 2026"), h("Erster Teil"), p("Kurz und knapp"), p(LANG)]
        self.assertEqual(saeubere(b, "Titel"), b[2:])

    def test_nur_kurze_bloecke_bleiben(self):
        b = [p("Eins zwei"), p("Drei vier")]
        self.assertEqual(saeubere(b, "T"), b)

    def test_datum_nach_erstem_absatz_und_anzeige(self):
        b = [p(LANG), p("22.12.2026 10.17"), p("Online seit heute, 10.17 Uhr"), p(WEITER), p("Anzeige"), p(WEITER)]
        self.assertEqual(saeubere(b, "T"), [p(LANG), p(WEITER), p(WEITER)])

    def test_verweiskaesten_mit_datum_und_mehr(self):
        b = [p(LANG), p("Hintergrund 11.11.2026"), h("Anderes Thema"), p("Ein Anriss. mehr"), p(WEITER)]
        self.assertEqual(saeubere(b, "T"), [p(LANG), p(WEITER)])

    def test_tagesschau_ende(self):
        kopf = [p(LANG), p("Erika Muster, Studio, tagesschau, 21.12.2026 • 20:41 Uhr")]
        ende = [li("USA"), li("Krieg"), p("Dieses Thema im Programm:"), li("Radio | Nachrichten | 21.12.2026")]
        self.assertEqual(saeubere(kopf + ende, "T"), kopf)
        self.assertEqual(saeubere(kopf + [li("Wintersport")], "T"), kopf)
        quelle = [p(LANG), p("Quelle: hessenschau")]
        self.assertEqual(saeubere(quelle + [li("Ski Alpin")], "T"), quelle)

    def test_orf_ende(self):
        kopf = [p(LANG), p("red; steiermark.ORF.at")]
        for ueberschrift in ("Mehr zum Thema", "Mehr zu dem Thema:", "Links:", "Link:"):
            self.assertEqual(saeubere(kopf + [h(ueberschrift), li("Ein Verweis")], "T"), kopf)

    def test_lto_ende(self):
        ende = [li("Drucken"), li("Senden"), li("Zitieren"), p("Zitiervorschlag"), p("Titel: . In: Zeitung"),
                p("Infos zum Zitiervorschlag")]
        self.assertEqual(saeubere([p(LANG)] + ende, "T"), [p(LANG)])

    def test_ezb_ende(self):
        ende = [h("Related topics"), li("Banking"), p("Disclaimer Please note that tags are selected."),
                p("CONTACT"), h("Invented Bank"), li("Example Street 1"), p("Media contacts")]
        self.assertEqual(saeubere([p(LANG)] + ende, "T"), [p(LANG)])

    def test_owid_ende(self):
        for marke in (p("Continue reading on Our World in Data"), h("Cite this work")):
            self.assertEqual(saeubere([p(LANG), marke, h("Anderer Text"), li("Anriss.")], "T"), [p(LANG)])

    def test_owid_fussnoten_bleiben_und_abokasten_faellt_weg(self):
        fuss = [h("Endnotes"), li("Eine erfundene Fu\u00dfnote.")]
        b = ([p(LANG), h("Get our latest work by email"), p("Follow topics."), p("Subscribe"), p(WEITER),
              p("Continue reading on Our World in Data"), h("Anderer Text"), li("Anriss.")]
             + fuss + [h("Cite this work"), p("Zitat.")])
        self.assertEqual(saeubere(b, "T"), [p(LANG), p(WEITER)] + fuss)

    def test_mongabay_ende(self):
        ende = [p("FEEDBACK: Use this form to send a message to the author."), h("Cite this article"), p("A (2026)."),
                h("Credits"), p("Erika Muster Editor"), h("Topics"), p("ForestsWater")]
        self.assertEqual(volltext.saeubere([p(LANG), p(WEITER)] + ende, "T"), [p(LANG), p(WEITER)])
        self.assertEqual(volltext.saeubere([p(LANG), p(WEITER)] + ende[3:], "T"), [p(LANG), p(WEITER)])
        self.assertEqual(volltext.saeubere([p(LANG), h("Credits"), p(WEITER)], "T"), [p(LANG), h("Credits"), p(WEITER)])

    def test_leserkommentare_fallen_weg(self):
        ende = [h("Kommentare"), h("#1 - Betreff"), p("Erika Muster | Di., 22.12.2026 - 19:52"), p(LANG),
                h("Neuen Kommentar hinzufügen"), p("Kommentar schreiben")]
        self.assertEqual(volltext.saeubere([p(LANG), p(WEITER)] + ende, "T"), [p(LANG), p(WEITER)])
        self.assertEqual(volltext.saeubere([p(LANG), p(WEITER)] + ende[4:], "T"), [p(LANG), p(WEITER)])
        self.assertEqual(volltext.saeubere([p(LANG), h("Kommentare"), p(WEITER)], "T"),
                         [p(LANG), h("Kommentare"), p(WEITER)])

    def test_echte_listen_und_ueberschriften_bleiben(self):
        b = [p(LANG), h("Mehr zum Thema"), p(WEITER), li("Holz"), li("Stein")]
        self.assertEqual(saeubere(b, "T"), b)

    def test_eingabe_bleibt_unveraendert(self):
        b = [p("Chronik"), p(LANG), p("Anzeige")]
        kopie = [list(x) for x in b]
        saeubere(b, "T")
        self.assertEqual(b, kopie)


class SeitenTextTest(unittest.TestCase):
    def _ausgabe(self, urls, quelle="S"):
        return {"meldungen": {f"m{i}": {"quelle": quelle, "url": u, "text": "", "titel": "T", "volltext": []}
                              for i, u in enumerate(urls)}}

    HTML = f"<article><p>Chronik</p><p>{woerter(130)}</p><p>Anzeige</p></article>".encode()

    def test_seitentext_wird_gesaeubert(self):
        a = self._ausgabe(["https://example.org/a"])
        ergaenze(a, [{"name": "S", "volltext": "seite"}], hole=lambda u: self.HTML)
        self.assertEqual(a["meldungen"]["m0"]["volltext"], [["p", woerter(130)]])

    def test_apod_wird_nicht_geladen(self):
        a = self._ausgabe(["https://example.org/image-article/apod-2026-12-22/"])
        aufrufe = []
        self.assertEqual(ergaenze(a, [{"name": "S", "volltext": "seite"}], hole=aufrufe.append), 0)
        self.assertEqual(aufrufe, [])

    def test_hoechstens_2_je_host(self):
        a = self._ausgabe([f"https://h{i % 2}.example/{i}" for i in range(16)])
        aktiv, spitze, sperre = {}, {}, threading.Lock()

        def hole(url):
            host = url.split("/")[2]
            with sperre:
                aktiv[host] = aktiv.get(host, 0) + 1
                spitze[host] = max(spitze.get(host, 0), aktiv[host])
            time.sleep(0.02)
            with sperre:
                aktiv[host] -= 1
            return self.HTML

        self.assertEqual(ergaenze(a, [{"name": "S", "volltext": "seite"}], hole=hole), 16)
        self.assertLessEqual(max(spitze.values()), 2)

    def test_nach_5_minuten_keine_neuen_seiten(self):
        a = self._ausgabe([f"https://example.org/{i}" for i in range(20)])
        jetzt = [1000.0]
        aufrufe = []

        def hole(url):
            aufrufe.append(url)
            jetzt[0] += 301
            return self.HTML

        anzahl = ergaenze(a, [{"name": "S", "volltext": "seite"}], hole=hole, uhr=lambda: jetzt[0])
        self.assertIn(len(aufrufe), (1, 2))
        self.assertEqual(anzahl, len(aufrufe))


class OfflineMarkeTest(unittest.TestCase):
    def _feed(self, url, inhalt=""):
        return (f'<rss xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><item><title>T</title>'
                f'<link>{url}</link><pubDate>Tue, 22 Dec 2026 10:00:00 +0000</pubDate><description>kurz</description>'
                f'<content:encoded><![CDATA[{inhalt}]]></content:encoded></item></channel></rss>').encode()

    def _lies(self, art, url, inhalt=""):
        q = {"name": "Q", "bereich": "Welt", "sprache": "de", "url": "https://example.org/f", "volltext": art}
        return feeds.lies_feed(self._feed(url, inhalt), q)[0]

    def test_seite(self):
        self.assertTrue(self._lies("seite", "https://example.org/a").offline)
        self.assertFalse(self._lies("seite", "https://example.org/a.pdf").offline)

    def test_feed(self):
        lang = f"<p>{woerter(130)}</p>"
        self.assertTrue(self._lies("feed", "https://example.org/a", lang).offline)
        self.assertFalse(self._lies("feed", "https://example.org/a", "<p>kurz</p>").offline)

    def test_apod_auch_aus_dem_feed_ohne_volltext(self):
        m = self._lies("feed", "https://example.org/image-article/apod-x/", f"<p>{woerter(130)}</p>")
        self.assertEqual((m.volltext, m.offline), ([], False))

    def test_ohne_volltext_einstellung(self):
        self.assertFalse(self._lies(None, "https://example.org/a").offline)


class QuellenKonfigurationTest(unittest.TestCase):
    def test_volltext_werte_in_sources_json(self):
        quellen = feeds.lade_quellen()
        nach_wert = {"feed": set(), "seite": set()}
        for q in quellen:
            if "volltext" in q:
                self.assertIn(q["volltext"], ("feed", "seite"), q["name"])
                nach_wert[q["volltext"]].add(q["name"])
        self.assertEqual(nach_wert["feed"], {
            "PsyPost", "scinexx", "NASA", "Carbon Brief",
            "Global Voices", "Verfassungsblog", "The Conversation", "Raumfahrer.net",
            "KFF Health News", "The Hechinger Report", "Food Safety News",
        })
        self.assertEqual(nach_wert["seite"], {
            "Our World in Data", "EZB", "EU-Kommission Presse",
            "science.ORF.at", "ORF Österreich", "Legal Tribune Online", "Sportschau",
            "tagesschau Ausland", "tagesschau Europa", "tagesschau Wirtschaft", "tagesschau Klima",
            "tagesschau Kultur", "heise", "ESA", "tagesschau Gesellschaft",
            "NDR Gesundheit", "NDR Kultur", "NDR Ernährung", "MDR Wissen Medizin", "MDR Wissen Psychologie", "MDR Geschichte",
            "SWR Kultur", "Monopol", "ORF Religion", "ORF help", "hessenschau Gesellschaft", "DAMALS",
            "Mongabay", "MDR Wissen Klima", "MDR Wissen Bildung", "Wiarda-Blog",
        })


class HeiseUndEsaTest(unittest.TestCase):
    LANG = "Dieser erfundene Satz hat genug Wörter, damit er als Anfang des Artikels erkannt wird."

    def test_heise_beiwerk(self):
        b = [["p", self.LANG], ["p", "Weiterlesen nach der Anzeige"], ["p", "Videos by heise"],
             ["l", "heise online Mediathek"], ["l", "Peertube"], ["h", "Empfohlener redaktioneller Inhalt"],
             ["p", "Mit Ihrer Zustimmung wird hier ein externer Podcast geladen."],
             ["p", "Ich bin damit einverstanden, dass mir externe Inhalte angezeigt werden."], ["p", "(abc)"]]
        self.assertEqual(volltext.saeubere(b, "Titel"), [["p", self.LANG], ["p", "(abc)"]])

    def test_esa_vorspann_und_teilen(self):
        b = [["p", "[ Science ]"], ["h", "Titel"], ["p", "14 DEC. 2026 publication date"], ["p", self.LANG],
             ["p", "Share this page"], ["p", "Social platforms"]]
        self.assertEqual(volltext.saeubere(b, "Titel"), [["p", self.LANG]])

    def test_ard_sender(self):
        b = [["p", "AUDIO: Titel des Beitrags (1 Min)"], ["p", "von Erika Muster, MDR WISSEN"], ["p", self.LANG],
             ["l", "Link kopiert!"], ["p", "19. Dezember 2026, 8.05 Uhr"], ["p", "Noch ein Satz im Artikel."],
             ["p", "Dieses Thema im Programm:"], ["h", "Radio | Kultur | 22.12.2026 | 05:55 Uhr"],
             ["h", "Schlagwörter zu diesem Artikel"], ["h", "Weihnachten"], ["p", "Fehler beim API Call Zum Kommentieren"]]
        self.assertEqual(volltext.saeubere(b, "Titel"), [["p", "von Erika Muster, MDR WISSEN"], ["p", self.LANG],
                                                         ["p", "Noch ein Satz im Artikel."]])

    def test_main_wenn_article_nur_ein_kasten_ist(self):
        lang = "wort " * 150
        seite = f"<main><p>{lang}</p><article><p>Kasten</p></article></main>"
        self.assertGreater(sum(len(t.split()) for _, t in volltext._seite_bloecke(seite, True)), 120)
        self.assertEqual(volltext._seite_bloecke(seite), [["p", "Kasten"]])


if __name__ == "__main__":
    unittest.main()
