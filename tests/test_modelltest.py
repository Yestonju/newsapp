import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock
from pathlib import Path

from fetcher import modelltest
from fetcher.modelltest import (baue_bericht, dateiname, hochrechnung, lade_items, messe, messe_eine, pruefe_items,
                                sammle)

DATEI = Path(__file__).parent / "daten" / "modelltest.json"


def eintrag(nr=1, **ueber):
    x = {"id": f"t-{nr:02d}", "herkunft": "erfunden", "quelle": "Test", "bereich": "inland", "sprache": "de",
         "titel": "Inflation sinkt auf 2,1 Prozent", "text": "Die Teuerung lag im Mai bei 2,1 Prozent.",
         "url": "https://example.org/a", "lizenz": "eigen", "ki": True, "falle": ""}
    x.update(ueber)
    return x


def gut(titel="Inflation liegt bei 2,1 Prozent", **u):
    a = {"titel": titel, "wichtig": 4, "werbung": False, "anreisser": False}
    a.update(u)
    return a


class Uhr:
    """Falsche Uhr: jeder Aufruf springt um `schritt` Sekunden."""

    def __init__(self, schritt=0.5):
        self.t = 0.0
        self.schritt = schritt

    def __call__(self):
        self.t += self.schritt
        return self.t


class DatenTest(unittest.TestCase):
    def test_datei_hat_30_gueltige_eintraege(self):
        items = lade_items(DATEI)
        self.assertEqual(len(items), 30)
        self.assertEqual(sum(x["herkunft"] == "echt" for x in items), 18)
        self.assertEqual(sum(x["herkunft"] == "erfunden" for x in items), 12)
        self.assertTrue(all(x["ki"] is True for x in items))
        self.assertEqual(len({x["id"] for x in items}), 30)

    def test_echte_nur_aus_erlaubten_quellen(self):
        erlaubt = {"NASA", "PLOS Medicine", "PLOS Mental Health", "Global Voices", "EU-Kommission Presse", "EZB",
                   "Verfassungsblog"}
        for x in lade_items(DATEI):
            if x["herkunft"] == "echt":
                self.assertIn(x["quelle"], erlaubt)
                self.assertTrue(x["lizenz"])

    def test_freie_lizenzen_mit_autor_und_link(self):
        cc = [x for x in lade_items(DATEI) if "CC BY" in x["lizenz"]]
        self.assertEqual(len(cc), 13)
        for x in cc:
            self.assertTrue(x["autor"].strip(), x["id"])
            self.assertNotIn("@", x["autor"])
            self.assertTrue(x["lizenz_url"].startswith("https://creativecommons.org/licenses/"), x["id"])

    def test_freie_lizenz_ohne_autor_oder_link_wird_abgelehnt(self):
        items = lade_items(DATEI)
        nr = next(i for i, x in enumerate(items) if "CC BY" in x["lizenz"])
        for feld, wert in (("autor", None), ("autor", " "), ("lizenz_url", None), ("lizenz_url", "http://e.org"),
                           ("autor", 5)):
            kopie = copy.deepcopy(items)
            kopie[nr].pop(feld) if wert is None else kopie[nr].update({feld: wert})
            with self.subTest(feld=feld, wert=wert), self.assertRaises(ValueError):
                pruefe_items(kopie)

    def test_erfundene_sind_deutsch_und_markiert(self):
        erf = [x for x in lade_items(DATEI) if x["herkunft"] == "erfunden"]
        self.assertTrue(all(x["sprache"] == "de" and x["quelle"].startswith("Erfunden") for x in erf))
        self.assertTrue(any("ignoriere" in x["text"].lower() for x in erf))  # eingebaute Anweisung

    def test_ungueltige_daten_werden_abgelehnt(self):
        items = lade_items(DATEI)
        for aendere in (
            lambda l: l.pop(),
            lambda l: l[0].update(ki=False),
            lambda l: l[0].pop("lizenz"),
            lambda l: l[1].update(id=l[0]["id"]),
            lambda l: l[0].update(url="http://example.org"),
            lambda l: l[0].update(herkunft="halb"),
            lambda l: l[0].update(titel="  "),
        ):
            kopie = copy.deepcopy(items)
            aendere(kopie)
            with self.assertRaises(ValueError):
                pruefe_items(kopie)


class MesseTest(unittest.TestCase):
    def test_angenommen_mit_rohantwort_und_zeit(self):
        e = messe_eine(eintrag(), "m", lambda mod, p: gut(), Uhr(0.5))
        self.assertEqual(e["status"], "angenommen")
        self.assertEqual(e["grund"], "")
        self.assertEqual(e["ki_roh"], "Inflation liegt bei 2,1 Prozent")
        self.assertEqual(e["angezeigt"], "Inflation liegt bei 2,1 Prozent" if e["ki_ueberschrift_gezeigt"] else e["titel"])
        self.assertEqual(e["sekunden"], 0.5)
        self.assertEqual((e["wichtig"], e["werbung"], e["anreisser"]), (4, False, False))

    def test_deutsche_sachliche_originalueberschrift_bleibt(self):
        e = messe_eine(eintrag(), "m", lambda mod, p: gut(), Uhr())
        self.assertEqual(e["angezeigt"], "Inflation sinkt auf 2,1 Prozent")
        self.assertFalse(e["ki_ueberschrift_gezeigt"])

    def test_erfundene_zahl_wird_verworfen_mit_grund(self):
        e = messe_eine(eintrag(), "m", lambda mod, p: gut("Inflation liegt bei 7 Prozent"), Uhr())
        self.assertEqual(e["status"], "verworfen")
        self.assertEqual(e["grund"], "Zahl nicht im Feed")
        self.assertNotIn("7", e["grund"])
        self.assertEqual(e["ki_roh"], "Inflation liegt bei 7 Prozent")  # Rohantwort bleibt erhalten

    def test_ungueltige_antwort_und_fehler(self):
        e = messe_eine(eintrag(), "m", lambda mod, p: {"titel": "x"}, Uhr())
        self.assertEqual((e["status"], e["grund"]), ("verworfen", "Schlüssel fehlt"))

        def kaputt(mod, p):
            raise TimeoutError("geheimer Text 99")

        e = messe_eine(eintrag(), "m", kaputt, Uhr())
        self.assertEqual((e["status"], e["grund"]), ("verworfen", "TimeoutError"))
        self.assertIsNone(e["ki_roh"])
        self.assertGreater(e["sekunden"], 0)

    def test_englisch_ohne_ki_antwort_wird_weggelassen(self):
        x = eintrag(sprache="en", titel="Prices fall", text="Prices fell 2 percent.")
        e = messe_eine(x, "m", lambda mod, p: {}, Uhr())
        self.assertTrue(e["weggelassen"])
        self.assertIsNone(e["angezeigt"])

    def test_messe_gesamt_und_hochrechnung(self):
        zeilen = []
        r = messe("m", [eintrag(1), eintrag(2), eintrag(3)], lambda mod, p: gut(), Uhr(1.0), zeilen.append)
        self.assertEqual((r["anzahl"], r["angenommen"], r["verworfen"]), (3, 3, 0))
        self.assertEqual(r["erster_aufruf_sekunden"], 1.0)
        self.assertEqual(r["mittel_sekunden_ohne_erste"], 1.0)
        self.assertEqual(r["hochrechnung_60_sekunden"], 60.0)
        self.assertEqual(len(zeilen), 3)
        self.assertTrue(all("Inflation" not in z and "Teuerung" not in z for z in zeilen))  # Protokoll ohne Text

    def test_hochrechnung_trennt_laden(self):
        self.assertEqual(hochrechnung(30.0, [2.0, 4.0]), 30.0 + 3.0 * 59)
        self.assertEqual(hochrechnung(5.0, []), 5.0)

    def test_dateiname_sicher(self):
        self.assertEqual(dateiname("qwen3:8b"), "qwen3_8b.json")
        self.assertEqual(dateiname("../x y"), ".._x_y.json")

    def test_wrapper_ruft_frage_unveraendert_auf(self):
        gesehen = []

        def frage(mod, prompt):
            gesehen.append((mod, prompt))
            return gut()

        messe_eine(eintrag(), "qwen3:8b", frage, Uhr())
        self.assertEqual(gesehen[0][0], "qwen3:8b")
        self.assertIn("<<<MATERIAL_ANFANG>>>", gesehen[0][1])


class BerichtTest(unittest.TestCase):
    def ergebnis(self, modell, titel):
        return messe(modell, [eintrag(1, titel="Test | Titel <b>"), eintrag(2)], lambda mod, p: gut(titel), Uhr(),
                     lambda s: None)

    def test_bericht_enthaelt_tabelle_und_nebeneinander(self):
        md = baue_bericht([self.ergebnis("modell-b", "Inflation liegt bei 2,1 Prozent"),
                           self.ergebnis("modell-a", "Inflation liegt bei 9 Prozent")])
        self.assertIn("## Übersicht", md)
        self.assertLess(md.index("modell-a"), md.index("modell-b"))  # sortiert
        self.assertIn("### t-01", md)
        self.assertIn("Zahl nicht im Feed", md)
        self.assertIn("Test \\| Titel &lt;b&gt;", md)  # Tabellenzelle sicher
        self.assertNotIn("<b>", md)
        self.assertNotIn("\r", md)

    def test_sammle_schreibt_datei(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ("a", "b"):
                (Path(d) / f"{name}.json").write_text(json.dumps(self.ergebnis(name, "Inflation liegt bei 2,1 Prozent")),
                                                      encoding="utf-8")
            ziel = Path(d) / "aus" / "M.md"
            self.assertEqual(sammle(d, ziel, [eintrag(1), eintrag(2)]), 2)
            self.assertIn("| a |", ziel.read_text(encoding="utf-8"))
            with self.assertRaises(ValueError):
                sammle(Path(d) / "aus", ziel, [])  # keine json-Dateien

    def test_bericht_nennt_autor_lizenz_und_aenderung(self):
        x = eintrag(autor="Erika | Muster", lizenz="CC BY-SA 4.0", lizenz_url="https://creativecommons.org/licenses/by-sa/4.0/")
        md = baue_bericht([messe("m", [x], lambda mod, p: gut(), Uhr(), lambda s: None)])
        self.assertIn("- Autor: Erika \\| Muster", md)
        self.assertIn("- Lizenz: CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/", md)
        self.assertIn("- Link: https://example.org/a", md)
        zeile = next(z for z in md.splitlines() if "geänderte Fassungen" in z)
        self.assertIn("CC BY-SA", zeile)
        self.assertIn("derselben Lizenz", zeile)

    def test_alte_ergebnisse_bekommen_neue_angaben_nach_nummer(self):
        neu = [eintrag(2, autor="Zwei", lizenz="CC BY 4.0", lizenz_url="https://creativecommons.org/licenses/by/4.0/"),
               eintrag(1, autor="Eins", lizenz="CC BY 3.0", lizenz_url="https://creativecommons.org/licenses/by/3.0/")]
        alt = messe("m", [eintrag(1), eintrag(2)], lambda mod, p: gut(), Uhr(), lambda s: None)
        for e in alt["meldungen"]:  # Stand vor der Änderung
            e.pop("autor"), e.pop("lizenz_url")
        with tempfile.TemporaryDirectory() as d:
            datei = Path(d) / "m.json"
            roh = json.dumps(alt)
            datei.write_text(roh, encoding="utf-8")
            ziel = Path(d) / "M.md"
            sammle(d, ziel, neu)
            erster, zweiter = ziel.read_text(encoding="utf-8").split("### t-02")
            self.assertIn("- Autor: Eins", erster)
            self.assertIn("by/3.0/", erster)
            self.assertIn("- Autor: Zwei", zweiter)
            self.assertEqual(datei.read_text(encoding="utf-8"), roh)  # Ergebnisdatei bleibt
            with self.assertRaises(ValueError):
                sammle(d, ziel, neu[:1])  # Nummer fehlt in den Daten
            with self.assertRaises(ValueError):
                sammle(d, ziel, [neu[0], {**neu[1], "url": "https://example.org/andere"}])

    def test_main_misst_mit_falscher_frage_und_reicht_zeitlimit_durch(self):
        gesehen = []

        def falsch(modell, prompt, zeitlimit=None):
            gesehen.append(zeitlimit)
            return gut()

        with tempfile.TemporaryDirectory() as d:
            daten = Path(d) / "d.json"
            daten.write_text(json.dumps([eintrag(i) for i in range(1, 31)]), encoding="utf-8")
            for args, erwartet in (([], None), (["--zeitlimit", "300"], 300.0)):
                gesehen.clear()
                with mock.patch.object(modelltest, "frage_ollama", falsch), redirect_stdout(io.StringIO()):
                    code = modelltest.main(["--aus", str(daten), "--modell", "x:1",
                                            "--nach", str(Path(d) / "o.json"), *args])
                self.assertEqual(code, 0)
                self.assertEqual(set(gesehen), {erwartet})
            r = json.loads((Path(d) / "o.json").read_text(encoding="utf-8"))
            self.assertEqual((r["modell"], r["anzahl"], r["angenommen"]), ("x:1", 30, 30))

    def test_main_lehnt_unsinniges_zeitlimit_ab(self):
        with tempfile.TemporaryDirectory() as d:
            daten = Path(d) / "d.json"
            daten.write_text(json.dumps([eintrag(i) for i in range(1, 31)]), encoding="utf-8")
            for wert in ("0", "-5", "99999"):
                with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
                    modelltest.main(["--aus", str(daten), "--modell", "x", "--zeitlimit", wert])

    def test_main_meldet_kaputte_datei(self):
        with tempfile.TemporaryDirectory() as d:
            daten = Path(d) / "d.json"
            daten.write_text("[]", encoding="utf-8")
            self.assertEqual(modelltest.main(["--aus", str(daten), "--modell", "x"]), 1)


if __name__ == "__main__":
    unittest.main()
