import hashlib
import io
import socket
import unittest
import urllib.error
from contextlib import redirect_stderr
from datetime import datetime, timezone
from unittest import mock

from fetcher import feeds
from fetcher.feeds import Meldung, lade_alle, lies_feed

QUELLE = {"name": "Testquelle", "bereich": "technik", "sprache": "de", "url": "https://example.org/feed"}

RSS = """<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0"><channel><title>K</title>
<item><title>Rss-Titel</title><link>https://example.org/a</link>
<description>Text A</description><pubDate>Tue, 15 Dec 2026 10:30:00 +0100</pubDate></item>
</channel></rss>""".encode()

RDF = """<?xml version="1.0"?>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
 xmlns="http://purl.org/rss/1.0/" xmlns:dc="http://purl.org/dc/elements/1.1/">
<item rdf:about="https://example.org/b"><title>Rdf-Titel</title><link>https://example.org/b</link>
<description>Text B</description><dc:date>2026-12-15T09:30:00Z</dc:date></item>
</rdf:RDF>""".encode()

ATOM = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>K</title>
<entry><title>Atom-Titel</title><link rel="alternate" href="https://example.org/c"/>
<summary>Text C</summary><updated>2026-12-15T11:30:00+02:00</updated></entry>
</feed>""".encode()


def rss(*items):
    return ('<rss version="2.0"><channel>' + "".join(items) + "</channel></rss>").encode()


class FormateTest(unittest.TestCase):
    def test_rss(self):
        (m,) = lies_feed(RSS, QUELLE)
        self.assertIsInstance(m, Meldung)
        self.assertEqual(m.titel, "Rss-Titel")
        self.assertEqual(m.url, "https://example.org/a")
        self.assertEqual(m.zeit, datetime(2026, 12, 15, 9, 30, tzinfo=timezone.utc))
        self.assertEqual(m.text, "Text A")
        self.assertEqual(m.quelle, "Testquelle")
        self.assertEqual(m.bereich, "technik")
        self.assertEqual(m.sprache, "de")
        self.assertEqual(m.id, hashlib.sha256(m.url.encode()).hexdigest()[:12])

    def test_rdf(self):
        (m,) = lies_feed(RDF, QUELLE)
        self.assertEqual(m.titel, "Rdf-Titel")
        self.assertEqual(m.url, "https://example.org/b")
        self.assertEqual(m.zeit, datetime(2026, 12, 15, 9, 30, tzinfo=timezone.utc))

    def test_atom(self):
        (m,) = lies_feed(ATOM, QUELLE)
        self.assertEqual(m.titel, "Atom-Titel")
        self.assertEqual(m.url, "https://example.org/c")
        self.assertEqual(m.zeit, datetime(2026, 12, 15, 9, 30, tzinfo=timezone.utc))
        self.assertEqual(m.zeit.utcoffset().total_seconds(), 0)


class MaxAnteilTest(unittest.TestCase):
    def anteil(self, **zusatz):
        (m,) = lies_feed(RSS, {**QUELLE, **zusatz})
        return m.max_anteil

    def test_standard_ist_1(self):
        self.assertEqual(self.anteil(), 1.0)

    def test_wert_aus_quelle(self):
        self.assertEqual(self.anteil(max_anteil=0.33), 0.33)

    def test_ungueltige_werte_ergeben_1(self):
        for w in ("viel", None, 0, -1, 1.5, True, float("nan")):
            self.assertEqual(self.anteil(max_anteil=w), 1.0, w)


class KiFeldTest(unittest.TestCase):
    def ki(self, **zusatz):
        (m,) = lies_feed(RSS, {**QUELLE, **zusatz})
        return m.ki

    def test_ki_true(self):
        self.assertIs(self.ki(ki=True), True)

    def test_ki_false(self):
        self.assertIs(self.ki(ki=False), False)

    def test_fehlendes_feld_heisst_keine_ki(self):
        self.assertIs(self.ki(), False)

    def test_nur_echtes_true_zaehlt(self):
        for wert in ("true", 1, None, "ja"):
            with self.subTest(wert=wert):
                self.assertIs(self.ki(ki=wert), False)

    def test_neue_felder_stehen_am_ende(self):
        self.assertEqual(
            list(Meldung.__dataclass_fields__)[-7:],
            ["ki", "max_anteil", "autor", "lizenz", "lizenz_url", "volltext", "offline"],
        )


def rss_autor(*tags):
    return ('<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/"><channel><item><title>T</title>'
            '<link>https://e.org/1</link><pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate>'
            + "".join(tags) + "</item></channel></rss>").encode()


def atom_autor(*namen):
    return ('<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>T</title><link href="https://e.org/1"/>'
            "<updated>2026-12-15T09:30:00Z</updated>"
            + "".join(f"<author><name>{n}</name><email>x@e.org</email><uri>https://e.org/x</uri></author>" for n in namen)
            + "</entry></feed>").encode()


class AutorTest(unittest.TestCase):
    def autor(self, xml):
        (m,) = lies_feed(xml, QUELLE)
        return m.autor

    def test_unbekannt_ist_leer(self):
        self.assertEqual(self.autor(rss_autor()), "")
        self.assertEqual(self.autor(rss_autor("<dc:creator/>")), "")

    def test_creator_und_mehrere(self):
        self.assertEqual(self.autor(rss_autor("<dc:creator>Erika Muster</dc:creator>")), "Erika Muster")
        self.assertEqual(self.autor(rss_autor("<dc:creator>Erika Muster</dc:creator>", "<dc:creator>Max Probe</dc:creator>",
                                              "<dc:creator>Erika Muster</dc:creator>")), "Erika Muster, Max Probe")

    def test_atom_nur_name_ohne_email_und_adresse(self):
        self.assertEqual(self.autor(atom_autor("Erika Muster", "Max Probe")), "Erika Muster, Max Probe")

    def test_atom_name_ohne_berufsangabe(self):
        self.assertEqual(self.autor(atom_autor("Erika Muster, Lecturer in Law, University of X")), "Erika Muster")
        self.assertEqual(self.autor(atom_autor("Muster, Erika")), "Muster, Erika")

    def test_rss_author_nur_wenn_name(self):
        for roh, erwartet in (("Erika Muster", "Erika Muster"), ("erika@e.org (Erika Muster)", "Erika Muster"),
                              ("Erika Muster &lt;erika@e.org&gt;", "Erika Muster"), ("erika@e.org", ""),
                              ("https://e.org/erika", ""), ("admin", ""), ("12345", "")):
            with self.subTest(roh=roh):
                self.assertEqual(self.autor(rss_autor(f"<author>{roh}</author>")), erwartet)

    def test_html_wird_entfernt(self):
        self.assertEqual(self.autor(rss_autor("<dc:creator>&lt;b&gt;Erika&lt;/b&gt; Muster</dc:creator>")), "Erika Muster")

    def test_hoechstens_120_zeichen_mit_u_a(self):
        a = self.autor(atom_autor(*[f"Person Nummer{i:02d}" for i in range(20)]))
        self.assertLessEqual(len(a), 120)
        self.assertTrue(a.startswith("Person Nummer00, Person Nummer01"))
        self.assertRegex(a, r"Nummer[0-9]{2} u\. a\.$")  # nur ganze Namen
        a = self.autor(rss_autor(f"<dc:creator>{'Lang ' * 50}</dc:creator>"))
        self.assertLessEqual(len(a), 120)
        self.assertTrue(a.endswith(" u. a."))


def rss_text(titel, text="", url="https://e.org/1"):
    return rss(f"<item><title>{titel}</title><link>{url}</link><description>{text}</description>"
               "<pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate></item>")


class SpracheJeMeldungTest(unittest.TestCase):
    DE = ("Befreiung", "An dem Tag, als die Regierung zurücktrat, war nicht klar, wie es mit dem Gesetz weitergeht.")
    EN = ("Liberation", "On the day the government resigned, it was not clear what would happen to the law.")

    def sprache(self, xml, **zusatz):
        (m,) = lies_feed(xml, {**QUELLE, **zusatz})
        return m.sprache

    def test_eu_nach_adresse(self):
        basis = "https://ec.europa.eu/commission/presscorner/detail/"
        self.assertEqual(self.sprache(rss_text("T", url=basis + "en/ip_26_1")), "en")
        self.assertEqual(self.sprache(rss_text("T", url=basis + "de/ip_26_1")), "de")
        self.assertEqual(self.sprache(rss_text("T", url="https://ec.europa.eu/commission/presscorner/x")), "de")

    def test_adresse_zaehlt_nur_beim_eu_presseraum(self):
        self.assertEqual(self.sprache(rss_text("T", url="https://e.org/detail/en/1")), "de")

    def test_funktionswoerter(self):
        for grund in ("de", "en"):
            self.assertEqual(self.sprache(rss_text(*self.DE), sprache=grund, sprache_pruefen=True), "de")
            self.assertEqual(self.sprache(rss_text(*self.EN), sprache=grund, sprache_pruefen=True), "en")

    def test_gemischte_texte_nach_mehrheit(self):
        de = ("Die Grenzen des Rule of Law", "Der Gerichtshof hat mit dem Urteil zum Rule of Law die Praxis für "
              "die Mitgliedstaaten geändert und das Verfahren neu geordnet.")
        en = ("The Bundesverfassungsgericht and the Grundgesetz", "The court of Karlsruhe ruled that the Gesetz über die "
              "Wahl is not compatible with the constitution.")
        self.assertEqual(self.sprache(rss_text(*de), sprache="en", sprache_pruefen=True), "de")
        self.assertEqual(self.sprache(rss_text(*en), sprache="de", sprache_pruefen=True), "en")

    def test_unentschieden_oder_ohne_feld_gilt_die_quelle(self):
        self.assertEqual(self.sprache(rss_text("Karlsruhe 2026"), sprache="en", sprache_pruefen=True), "en")
        self.assertEqual(self.sprache(rss_text(*self.DE), sprache="en"), "en")
        self.assertEqual(self.sprache(rss_text(*self.DE), sprache="en", sprache_pruefen="ja"), "en")

    def test_nur_verfassungsblog_wird_geprueft(self):
        self.assertEqual([q["name"] for q in feeds.lade_quellen() if q.get("sprache_pruefen")], ["Verfassungsblog"])


class PruefsummeTest(unittest.TestCase):
    def test_haengt_von_titel_und_text_ab(self):
        def p(titel, text):
            return feeds.pruefsumme(lies_feed(rss_text(titel, text), QUELLE)[0])
        self.assertEqual(p("Drei Tote", "Text"), p("Drei Tote", "Text"))
        self.assertRegex(p("Drei Tote", "Text"), r"^[0-9a-f]{16}$")
        self.assertEqual(len({p("Drei Tote", "Text"), p("Zwölf Tote", "Text"), p("Drei Tote", "Text neu"),
                              p("Drei", "Tote Text")}), 4)

    def test_volltext_aendert_pruefsumme_nicht(self):
        m = lies_feed(rss_text("Titel", "Kurzer Text"), QUELLE)[0]
        ohne = feeds.pruefsumme(m)
        m.volltext = [["p", "Langer Artikeltext mit vielen Wörtern"]]
        self.assertEqual(feeds.pruefsumme(m), ohne)


class VolltextFeedTest(unittest.TestCase):
    def _lang(self, n=140):
        return " ".join(f"begriff{i}" for i in range(1, n + 1))

    def test_rss_content_encoded_nur_bei_volltext_feed(self):
        absatz = self._lang(140)
        xml = (
            '<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><item>'
            "<title>T</title><link>https://e.org/1</link>"
            "<description>Kurzer Anreisser</description>"
            f"<content:encoded><![CDATA[<h2>Kopf</h2><p>{absatz}</p><aside><p>Werbung</p></aside>]]></content:encoded>"
            "<pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>"
        ).encode("utf-8")
        (mit,) = lies_feed(xml, {**QUELLE, "volltext": "feed"})
        (ohne,) = lies_feed(xml, QUELLE)
        (seite,) = lies_feed(xml, {**QUELLE, "volltext": "seite"})
        self.assertEqual(mit.volltext, [["h", "Kopf"], ["p", absatz]])
        self.assertEqual(ohne.volltext, [])
        self.assertEqual(seite.volltext, [])

    def test_atom_content_html_und_xhtml(self):
        absatz = self._lang(140)
        html_atom = (
            '<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>T</title><link href="https://e.org/1"/>'
            "<summary>Kurze Zusammenfassung</summary>"
            f'<content type="html">&lt;p&gt;{absatz}&lt;/p&gt;</content>'
            "<updated>2026-12-15T09:30:00Z</updated></entry></feed>"
        ).encode("utf-8")
        xhtml_atom = (
            '<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>T</title><link href="https://e.org/2"/>'
            "<summary>Kurze Zusammenfassung</summary>"
            '<content type="xhtml"><div xmlns="http://www.w3.org/1999/xhtml">'
            f"<h3>Abschnitt</h3><p><b>Start</b><br/>{absatz} &amp; Ende</p><nav><p>Menü</p></nav>"
            "</div></content>"
            "<updated>2026-12-15T09:30:00Z</updated></entry></feed>"
        ).encode("utf-8")
        (m1,) = lies_feed(html_atom, {**QUELLE, "volltext": "feed"})
        (m2,) = lies_feed(xhtml_atom, {**QUELLE, "volltext": "feed"})
        self.assertEqual(m1.volltext, [["p", absatz]])
        self.assertEqual(m2.volltext, [["h", "Abschnitt"], ["p", f"Start {absatz} & Ende"]])

    def test_zu_kurzer_feed_volltext_bleibt_leer(self):
        xml = (
            '<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><item>'
            "<title>T</title><link>https://e.org/1</link><description>Kurz</description>"
            "<content:encoded><![CDATA[<p>Auch zu kurz</p>]]></content:encoded>"
            "<pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>"
        ).encode("utf-8")
        (m,) = lies_feed(xml, {**QUELLE, "volltext": "feed"})
        self.assertEqual(m.volltext, [])


class LizenzTest(unittest.TestCase):
    def test_aus_quelle(self):
        (m,) = lies_feed(RSS, {**QUELLE, "lizenz": "CC BY 4.0", "lizenz_url": "https://creativecommons.org/licenses/by/4.0/"})
        self.assertEqual((m.lizenz, m.lizenz_url), ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"))

    def test_fehlt_oder_ungueltig_ist_leer(self):
        for zusatz in ({}, {"lizenz": 5, "lizenz_url": None}, {"lizenz_url": "javascript:alert(1)"}):
            (m,) = lies_feed(RSS, {**QUELLE, **zusatz})
            self.assertEqual((m.lizenz, m.lizenz_url), ("", ""))

    def test_quellen_mit_pflicht_zur_nennung(self):
        cc = "https://creativecommons.org/licenses/"
        erwartet = {"PLOS Medicine": ("CC BY 4.0", cc + "by/4.0/"), "PLOS Mental Health": ("CC BY 4.0", cc + "by/4.0/"),
                    "Global Voices": ("CC BY 3.0", cc + "by/3.0/"), "Verfassungsblog": ("CC BY-SA 4.0", cc + "by-sa/4.0/"),
                    "The Conversation": ("CC BY-ND 4.0", cc + "by-nd/4.0/"),
                    "Carbon Brief": ("CC BY-NC-ND 4.0", cc + "by-nc-nd/4.0/"),
                    "Our World in Data": ("CC BY 4.0", cc + "by/4.0/"),
                    "The Public Domain Review": ("meist CC BY-SA 4.0", cc + "by-sa/4.0/"),
                    "EU-Kommission Presse": ("CC BY 4.0", cc + "by/4.0/")}
        quellen = {q["name"]: q for q in feeds.lade_quellen()}
        for name, paar in erwartet.items():
            self.assertEqual((quellen[name].get("lizenz"), quellen[name].get("lizenz_url")), paar, name)
        for name in ("NASA", "EZB", "EFSA", "Deutscher Bildungsserver Neuigkeiten", "Deutscher Bildungsserver Ressourcen"):
            self.assertTrue(quellen[name].get("lizenz"), name)
        for q in quellen.values():  # immer beide oder keines, nur https
            self.assertEqual("lizenz" in q, "lizenz_url" in q, q["name"])
            self.assertTrue(q.get("lizenz_url", "https://").startswith("https://"), q["name"])


class BereinigenTest(unittest.TestCase):
    def test_html_im_titel(self):
        xml = rss("<item><title>&lt;b&gt;Titel&lt;/b&gt; &amp;amp; mehr</title>"
                  "<link>https://e.org/1</link><pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate></item>")
        self.assertEqual(lies_feed(xml, QUELLE)[0].titel, "Titel & mehr")

    def test_script_samt_inhalt_entfernt(self):
        xml = rss("<item><title>T</title><link>https://e.org/1</link>"
                  "<description>&lt;p&gt;Vorher&lt;/p&gt;&lt;script&gt;alert(1)&lt;/script&gt;Nachher</description>"
                  "<pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate></item>")
        text = lies_feed(xml, QUELLE)[0].text
        self.assertNotIn("alert", text)
        self.assertNotIn("<", text)
        self.assertIn("Vorher", text)
        self.assertIn("Nachher", text)

    def test_doppelt_maskiertes_script(self):
        t = feeds._bereinige("&lt;script&gt;alert(1)&lt;/script&gt; a")
        self.assertNotIn("script", t.lower())
        self.assertNotIn("alert", t)
        self.assertIn("a", t.split())

    def test_unterbrochenes_script(self):
        t = feeds._bereinige("<script>alert(1) Rest")
        self.assertNotIn("script", t.lower())
        self.assertNotIn("alert", t)

    def test_vergleichszeichen_bleiben(self):
        self.assertEqual(feeds._bereinige("p < 0,05 und n > 100"), "p < 0,05 und n > 100")

    def test_fehlende_felder_entfallen(self):
        gut = ("<item><title>Gut</title><link>https://e.org/ok</link>"
               "<pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate></item>")
        ohne_datum = "<item><title>X</title><link>https://e.org/2</link></item>"
        ohne_titel = ("<item><title>  </title><link>https://e.org/3</link>"
                      "<pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate></item>")
        http_link = ("<item><title>X</title><link>http://e.org/4</link>"
                     "<pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate></item>")
        js_link = ("<item><title>X</title><link>javascript:alert(1)</link>"
                   "<pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate></item>")
        kaputtes_datum = ("<item><title>X</title><link>https://e.org/5</link>"
                          "<pubDate>gestern</pubDate></item>")
        erg = lies_feed(rss(gut, ohne_datum, ohne_titel, http_link, js_link, kaputtes_datum), QUELLE)
        self.assertEqual([m.titel for m in erg], ["Gut"])

    def test_dtd_mit_entities_abgelehnt(self):
        xml = b'<?xml version="1.0"?><!DOCTYPE r [<!ENTITY a "x">]><rss><channel/></rss>'
        with self.assertRaises(ValueError):
            lies_feed(xml, QUELLE)


class LadeAlleTest(unittest.TestCase):
    def test_ausfall_einer_quelle(self):
        q1 = dict(QUELLE, name="Gut", url="https://e.org/gut")
        q2 = dict(QUELLE, name="Kaputt", url="https://e.org/kaputt")
        q3 = dict(QUELLE, name="Offline", url="https://e.org/offline")
        daten = {q1["url"]: RSS, q2["url"]: b"<rss><channel><item>", }

        def hole(url):
            if url not in daten:
                raise OSError("offline")
            return daten[url]

        with mock.patch.object(feeds, "hole", hole), redirect_stderr(io.StringIO()):
            meldungen, ausgefallen = lade_alle([q1, q2, q3])
        self.assertEqual([m.quelle for m in meldungen], ["Gut"])
        self.assertEqual(sorted(ausgefallen), ["Kaputt", "Offline"])

    def test_fehlerursache_auf_stderr(self):
        fehler = {
            "https://e.org/403": urllib.error.HTTPError("https://e.org/403", 403, "Forbidden", {}, None),
            "https://e.org/zeit": socket.timeout("timed out"),
            "https://e.org/xml": None,
        }
        qs = [dict(QUELLE, name=n, url=u) for n, u in
              (("Gesperrt", "https://e.org/403"), ("Langsam", "https://e.org/zeit"), ("Defekt", "https://e.org/xml"))]

        def hole(url):
            if fehler[url] is None:
                return b"<rss><channel><item>"
            raise fehler[url]

        puffer = io.StringIO()
        with mock.patch.object(feeds, "hole", hole), redirect_stderr(puffer):
            meldungen, ausgefallen = lade_alle(qs)
        self.assertEqual(meldungen, [])
        self.assertEqual(ausgefallen, ["Gesperrt", "Langsam", "Defekt"])
        zeilen = {z.split(":", 1)[0]: z for z in puffer.getvalue().splitlines()}
        self.assertEqual(len(zeilen), 3)
        self.assertIn("403", zeilen["Gesperrt"])
        self.assertIn("Zeit", zeilen["Langsam"])
        self.assertIn("XML", zeilen["Defekt"])


class FehlerartTest(unittest.TestCase):
    """Das Protokoll ist öffentlich: nur feste Fehlerarten, nie Text aus der Serverantwort oder der Adresse."""

    def test_feste_arten_ohne_rohtext(self):
        geheim = "https://geheim.example/pfad?token=ABC123"
        faelle = [
            (urllib.error.HTTPError(geheim, 403, "Zugriff für Max verboten", {}, None), "HTTP 403"),
            (socket.timeout("timed out " + geheim), "Zeitüberschreitung"),
            (TimeoutError(geheim), "Zeitüberschreitung"),
            (urllib.error.URLError(socket.timeout(geheim)), "Zeitüberschreitung"),
            (urllib.error.URLError("Name or service not known " + geheim), "Netzwerkfehler"),
            (feeds.ET.ParseError("not well-formed " + geheim), "Ungültiges XML"),
            (ValueError("Feed größer als 3 MB"), "Feed zu groß"),
            (KeyError(geheim), "KeyError"),
            (ValueError(geheim), "ValueError"),
            (OSError(geheim), "OSError"),
        ]
        for e, erwartet in faelle:
            with self.subTest(e=type(e).__name__):
                self.assertEqual(feeds._fehlerart(e), erwartet)

    def test_eine_zeile_je_quelle_ohne_rohtext(self):
        def hole(url):
            raise urllib.error.URLError("Verbindung zu geheim.example abgelehnt")

        puffer = io.StringIO()
        with mock.patch.object(feeds, "hole", hole), redirect_stderr(puffer):
            lade_alle([dict(QUELLE, name="Eins", url="https://e.org/1")])
        self.assertEqual(puffer.getvalue().splitlines(), ["Eins: Netzwerkfehler"])


class HoleTest(unittest.TestCase):
    def test_nur_https_erlaubt(self):
        with self.assertRaises(ValueError):
            feeds.hole("http://example.org/feed")

    def test_umleitung_auf_http_abgelehnt(self):
        handler = feeds._NurHttpsUmleitung()
        req = mock.Mock()
        with self.assertRaises(ValueError):
            handler.redirect_request(req, None, 302, "Found", {}, "http://evil.example/x")

    def test_lesegrenze(self):
        antwort = mock.MagicMock()
        antwort.read.return_value = b"x" * (feeds.MAX_BYTES + 1)
        opener = mock.MagicMock()
        opener.open.return_value.__enter__.return_value = antwort
        with mock.patch.object(feeds.urllib.request, "build_opener", return_value=opener):
            with self.assertRaises(ValueError):
                feeds.hole("https://example.org/feed")
        antwort.read.assert_called_once_with(feeds.MAX_BYTES + 1)


class KopfzeileTest(unittest.TestCase):
    def test_nur_titel_autor_und_datum_ist_kein_text(self):
        from fetcher.feeds import _ohne_kopfzeile
        self.assertEqual(_ohne_kopfzeile("Neue Schau Erika Muster Tue, 12/22/2026 - 12:34", "Neue Schau"), "")
        for text in ("Neue Schau zeigt Bilder aus Wien.", "Am Tue, 12/22/2026 - 12:34 beginnt sie", ""):
            self.assertEqual(_ohne_kopfzeile(text, "Neue Schau"), text)


class NeueQuellenTest(unittest.TestCase):
    """Felder nur_von und hoechstens, Anreißer aus Feeds mit ganzem Text in description (Wiarda)."""

    def _lies(self, eintraege, **felder):
        from fetcher.feeds import lies_feed
        items = "".join(
            f"<item><title>{t}</title><link>{u}</link><pubDate>{z}</pubDate>"
            f"<creator>uclarus</creator><description><![CDATA[{d}]]></description></item>" for t, u, z, d in eintraege)
        q = {"name": "Q", "bereich": "bildung", "sprache": "de", "url": "https://example.org/f", **felder}
        return lies_feed(f"<rss><channel>{items}</channel></rss>".encode(), q)

    def _drei(self):
        return [(f"T{i}", f"https://{h}/{i}", f"Tue, {i + 10} Dec 2026 10:00:00 +0000", "kurz")
                for i, h in ((1, "a.example/x"), (3, "b.example/x"), (2, "a.example/x"))]

    def test_nur_von(self):
        self.assertEqual([m.titel for m in self._lies(self._drei(), nur_von="https://a.example/")], ["T1", "T2"])

    def test_hoechstens_behaelt_die_neuesten(self):
        self.assertEqual([m.titel for m in self._lies(self._drei(), hoechstens=2)], ["T3", "T2"])
        self.assertEqual(len(self._lies(self._drei())), 3)

    def test_anreisser_statt_ganzem_text(self):
        kopf = "<span>Titel</span>\n<span>uclarus</span>\n<span>Mi., 30.12.2026 - 08:00\n</span><h2>Titel</h2>"
        zeit = "Wed, 30 Dec 2026 08:00:00 +0100"
        m = self._lies([("Titel", "https://a.example/1", zeit, kopf + "<h5>Der Anreißer.</h5><p>Ganzer Text.</p>")])[0]
        self.assertEqual((m.text, m.autor), ("Der Anreißer.", ""))
        m = self._lies([("Titel", "https://a.example/1", zeit, kopf + "<p>Ganzer Text.</p>")])[0]
        self.assertEqual(m.text, "")
        m = self._lies([("Titel", "https://a.example/1", zeit, "<h5>Kasten</h5><p>Normaler Anreißer.</p>")])[0]
        self.assertEqual(m.text, "Kasten Normaler Anreißer.")


if __name__ == "__main__":
    unittest.main()
