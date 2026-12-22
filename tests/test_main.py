import io
import json
import os
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fetcher import main as hauptprogramm
from fetcher.feeds import Meldung, lade_quellen, pruefsumme

JETZT = datetime(2026, 12, 16, 5, 43, tzinfo=timezone.utc)  # 06:43 Wien -> Slot 2026-12-16-08
SLOT = "2026-12-16-08"
GEHEIM = "Zuckerwatte"  # darf nie in der Protokollausgabe stehen


def mel(i, bereich="medizin", sprache="en", ki=True, quelle=None, titel=None):
    return Meldung(f"{i:012d}", bereich, quelle or f"Quelle{i % 7}", sprache,
                   titel or f"{GEHEIM}{i} Alpha{i} Beta{i} Gamma{i}", f"Text{i} {GEHEIM}", f"https://e.org/{i}",
                   JETZT - timedelta(hours=1, minutes=i % 50), ki)


def gute_antwort(modell, prompt):
    return {"titel": "Sachliche Meldung", "wichtig": 4, "werbung": False, "anreisser": False}


class Basis(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.ordner = Path(t.name) / "ausgabe"
        self.aufrufe = []
        self.ladeaufrufe = 0
        patcher = mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("NEWS_MODELL", None)
        os.environ.pop("NEWS_MAX_MINUTEN", None)

    def lade_mit(self, meldungen, ausgefallen=()):
        def lade(quellen):
            self.ladeaufrufe += 1
            return list(meldungen), list(ausgefallen)
        return lade

    def frage_mit(self, f=gute_antwort):
        def frage(modell, prompt):
            self.aufrufe.append(prompt)
            return f(modell, prompt)
        return frage

    def lauf(self, meldungen, frage=None, ausgefallen=(), uhr=None, argv=("--modell", "testmodell")):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = hauptprogramm.main(list(argv), jetzt=JETZT, lade=self.lade_mit(meldungen, ausgefallen),
                                      frage=frage or self.frage_mit(), ordner=self.ordner, uhr=uhr or (lambda: 0.0))
        self.out, self.err = out.getvalue(), err.getvalue()
        return code

    def ausgabe(self, slot=SLOT):
        return json.loads((self.ordner / f"{slot}.json").read_text(encoding="utf-8"))


class Fehlerfaelle(Basis):
    def test_ausgabe_existiert_exit_0_ohne_laden(self):
        self.ordner.mkdir()
        p = self.ordner / f"{SLOT}.json"
        p.write_text('{"id": "alt"}', encoding="utf-8")
        self.assertEqual(self.lauf([mel(1)]), 0)
        self.assertEqual(self.ladeaufrufe, 0)
        self.assertEqual(p.read_text(encoding="utf-8"), '{"id": "alt"}')
        self.assertEqual([x.name for x in self.ordner.iterdir()], [f"{SLOT}.json"])

    def test_mehr_als_haelfte_ausgefallen_exit_1_alt_unveraendert(self):
        self.ordner.mkdir()
        alt = self.ordner / "2026-12-15-20.json"
        alt.write_text('{"id": "2026-12-15-20", "meldungen": {}}', encoding="utf-8")
        n = len(lade_quellen())
        namen = [f"Q{i}" for i in range(n // 2 + 1)]
        self.assertEqual(self.lauf([mel(1)], ausgefallen=namen), 1)
        self.assertEqual(sorted(x.name for x in self.ordner.iterdir()), ["2026-12-15-20.json"])
        self.assertIn(str(len(namen)), self.err)

    def test_genau_die_haelfte_ist_ok(self):
        n = len(lade_quellen())
        namen = [f"Q{i}" for i in range(n // 2)]
        self.assertEqual(self.lauf([mel(1)], ausgefallen=namen), 0)

    def test_nichts_uebrig_exit_1(self):
        self.assertEqual(self.lauf([]), 1)
        self.assertFalse(self.ordner.exists() and any(self.ordner.iterdir()))


class KiAusfall(Basis):
    def test_ohne_ki_nur_deutsche_originale(self):
        def kaputt(modell, prompt):
            raise ConnectionRefusedError("weg")
        liste = [mel(1, sprache="de", titel="Sachliche Meldung eins zwei"), mel(2, sprache="en"),
                 mel(3, sprache="de", titel="Unglaubliche Tricks gegen Hitze"),
                 mel(4, sprache="de", ki=False, titel="Quelle ohne KI Titel hier")]
        self.assertEqual(self.lauf(liste, frage=kaputt), 0)
        a = self.ausgabe()
        titel = {x["titel"] for x in a["meldungen"].values()}
        self.assertEqual(titel, {"Sachliche Meldung eins zwei", "Quelle ohne KI Titel hier"})
        for x in a["meldungen"].values():
            self.assertFalse(x["ki"])
            self.assertEqual(x["wichtig"], 3)

    def test_nach_3_fehlern_in_folge_keine_aufrufe_mehr(self):
        n = [0]

        def kaputt(modell, prompt):
            n[0] += 1
            raise ConnectionRefusedError("weg")
        self.assertEqual(self.lauf([mel(i, sprache="de") for i in range(1, 15)], frage=kaputt), 0)
        self.assertEqual(n[0], 3)
        zeilen = [z for z in self.err.splitlines() if "Ollama" in z]
        self.assertEqual(len(zeilen), 1)
        self.assertIn("ConnectionRefusedError", zeilen[0])

    def test_erfolg_setzt_fehlerzaehler_zurueck(self):
        n = [0]

        def abwechselnd(modell, prompt):
            n[0] += 1
            if n[0] % 3:
                raise ConnectionRefusedError("weg")
            return gute_antwort(modell, prompt)
        self.assertEqual(self.lauf([mel(i) for i in range(1, 10)], frage=abwechselnd), 0)
        self.assertEqual(n[0], 9)
        self.assertNotIn("Ollama nicht erreichbar", self.err)

    def test_ohne_modell_keine_aufrufe(self):
        self.assertEqual(self.lauf([mel(1, sprache="de")], argv=()), 0)
        self.assertEqual(self.aufrufe, [])
        self.assertIn("Modell", self.err)

    def test_modell_aus_umgebung(self):
        with mock.patch.dict(os.environ, {"NEWS_MODELL": "umgebung"}):
            self.assertEqual(self.lauf([mel(1)], argv=()), 0)
        self.assertEqual(len(self.aufrufe), 1)


class Budget(Basis):
    def test_hoechstens_60_aufrufe(self):
        liste = [mel(i, bereich=b, quelle=f"Q{i}") for i, b in
                 enumerate(["medizin", "psychologie", "wissenschaft", "weltpolitik", "inland", "europa"] * 20, 1)]
        self.assertEqual(self.lauf(liste), 0)
        self.assertEqual(len(self.aufrufe), 60)
        # Rest (sprache en, ohne KI) entfällt, übrig sind nur Meldungen mit KI-Titel
        a = self.ausgabe()
        self.assertTrue(all(x["ki"] for x in a["meldungen"].values()))

    def test_hoechstens_12_je_bereich(self):
        liste = [mel(i, quelle=f"Q{i}") for i in range(1, 40)]
        self.lauf(liste)
        self.assertEqual(len(self.aufrufe), 12)

    def test_reihum_hauptbereiche_zuerst(self):
        liste = []
        k = 0
        for b in ("sport", "kultur", "weltpolitik", "medizin", "wissenschaft", "psychologie"):
            for _ in range(3):
                k += 1
                liste.append(mel(k, bereich=b, quelle=f"Q{k}"))
        self.lauf(liste)
        reihenfolge = []
        for p in self.aufrufe:
            nr = int(p.split(GEHEIM)[1].split()[0])
            reihenfolge.append(liste[nr - 1].bereich)
        haupt = ["medizin", "psychologie", "wissenschaft", "weltpolitik"]
        self.assertEqual(reihenfolge[:6], haupt + ["kultur", "sport"])
        self.assertEqual(reihenfolge[6:10], haupt)
        self.assertEqual(len(reihenfolge), 18)

    def test_40_minuten(self):
        uhr = {"t": 0.0}

        def frage(modell, prompt):
            self.aufrufe.append(prompt)
            uhr["t"] += 700  # nach 3 Aufrufen sind 300 s übrig, weniger als der langsamste Aufruf
            return gute_antwort(modell, prompt)
        liste = [mel(i, quelle=f"Q{i}") for i in range(1, 10)]
        self.lauf(liste, frage=frage, uhr=lambda: uhr["t"])
        self.assertEqual(len(self.aufrufe), 3)
        self.assertEqual(len(self.ausgabe()["meldungen"]), 3)  # Rest ist en und ohne KI -> entfällt

    def lauf_mit_dauern(self, dauern, minuten=None):
        """Jeder KI-Aufruf dauert so lange wie angegeben; None heißt Fehler nach 300 s."""
        uhr, rest = {"t": 0.0}, list(dauern)

        def frage(modell, prompt):
            self.aufrufe.append(prompt)
            d = rest.pop(0)
            uhr["t"] += 300 if d is None else d
            if d is None:
                raise TimeoutError()
            return gute_antwort(modell, prompt)
        self.aufrufe.clear()
        (self.ordner / f"{SLOT}.json").unlink(missing_ok=True)
        umgebung = {} if minuten is None else {"NEWS_MAX_MINUTEN": minuten}
        with mock.patch.dict(os.environ, umgebung):
            self.lauf([mel(i, quelle=f"Q{i}") for i in range(1, 12)], frage=frage, uhr=lambda: uhr["t"])
        return len(self.aufrufe)

    def test_langsamster_aufruf_zaehlt_nicht_der_letzte(self):
        self.assertEqual(self.lauf_mit_dauern([900, 10, 700, 10, 10, 10, 10, 10, 10, 10, 10]), 3)  # 790 übrig, unter 900

    def test_genau_genug_zeit_reicht(self):
        self.assertEqual(self.lauf_mit_dauern([600] * 11), 4)

    def test_fehlgeschlagener_aufruf_zaehlt_als_dauer(self):
        self.assertEqual(self.lauf_mit_dauern([None] + [50] * 10, minuten="10"), 2)  # nach 350 s sind 250 übrig, unter 300

    def test_minuten_aus_umgebung_mit_grenzen(self):
        for wert, erwartet in (("5", 5), ("60", 60), ("1", 5), ("500", 60), ("", 40), ("viel", 40), ("nan", 40)):
            with self.subTest(wert=wert), mock.patch.dict(os.environ, {"NEWS_MAX_MINUTEN": wert}), \
                    redirect_stderr(io.StringIO()):
                self.assertEqual(hauptprogramm.max_sekunden(), erwartet * 60)
        with mock.patch.dict(os.environ):
            os.environ.pop("NEWS_MAX_MINUTEN", None)
            self.assertEqual(hauptprogramm.max_sekunden(), 40 * 60)

    def test_umgebung_wirkt_im_lauf(self):
        self.assertEqual(self.lauf_mit_dauern([100] * 11, minuten="5"), 3)

    def test_nach_budget_deutsche_originale_mit_wichtig_3(self):
        liste = [mel(i, bereich="medizin", sprache="de", quelle=f"Q{i}") for i in range(1, 16)]
        self.lauf(liste, frage=self.frage_mit(lambda m, p: dict(gute_antwort(m, p), wichtig=1)))
        self.assertEqual(len(self.aufrufe), 12)
        a = self.ausgabe()
        self.assertEqual(len(a["meldungen"]), 8)  # höchstens 8 je Bereich; ohne KI (wichtig 3) steht vor wichtig 1
        ohne = [x for x in a["meldungen"].values() if x["wichtig"] == 3 and not x["ki"]]
        self.assertEqual(len(ohne), 3)


def alt_datei(ordner, slot_, meldungen):
    ordner.mkdir(exist_ok=True)
    (ordner / f"{slot_}.json").write_text(json.dumps({"id": slot_, "meldungen": meldungen}), encoding="utf-8")


def eintrag(titel="Alter KI Titel", wichtig=5, ki=True, bewertet=True, zu=None):
    """Meldung in einer früheren Ausgabe. `zu`: Feed-Meldung, deren Titel und Text damals gleich waren."""
    return {"bereich": "medizin", "titel": titel, "text": "x", "quelle": "Q", "url": "u", "zeit": "z",
            "sprache": "en", "ki": ki, "wichtig": wichtig, "bewertet": bewertet, "pruefsumme": pruefsumme(zu or mel(1))}


class Wiederverwendung(Basis):
    def test_titel_aus_frueherer_ausgabe(self):
        alt_datei(self.ordner, "2026-12-15-20", {f"{1:012d}": eintrag()})
        self.assertEqual(self.lauf([mel(1), mel(2, quelle="Andere")]), 0)
        self.assertEqual(len(self.aufrufe), 1)
        x = self.ausgabe()["meldungen"][f"{1:012d}"]
        self.assertEqual((x["titel"], x["wichtig"], x["ki"], x["bewertet"]), ("Alter KI Titel", 5, True, True))
        self.assertEqual(x["text"], f"Text1 {GEHEIM}")  # Text kommt aus dem Feed

    def test_neueste_ausgabe_gewinnt(self):
        alt_datei(self.ordner, "2026-12-15-14", {f"{1:012d}": eintrag("Aelter", 2)})
        alt_datei(self.ordner, "2026-12-15-20", {f"{1:012d}": eintrag("Neuer", 2)})
        self.lauf([mel(1)])
        self.assertEqual(self.ausgabe()["meldungen"][f"{1:012d}"]["titel"], "Neuer")

    def test_unbewertete_ki_meldung_wird_neu_gefragt(self):
        alt_datei(self.ordner, "2026-12-15-20", {f"{1:012d}": eintrag("Rueckfall", 3, ki=False, bewertet=False)})
        self.lauf([mel(1)])
        self.assertEqual(len(self.aufrufe), 1)
        x = self.ausgabe()["meldungen"][f"{1:012d}"]
        self.assertEqual((x["titel"], x["bewertet"]), ("Sachliche Meldung", True))

    def test_alte_ausgabe_ohne_bewertet_feld_zaehlt_als_unbewertet(self):
        e = eintrag()
        del e["bewertet"]
        alt_datei(self.ordner, "2026-12-15-20", {f"{1:012d}": e})
        self.lauf([mel(1)])
        self.assertEqual(len(self.aufrufe), 1)

    def test_quelle_ohne_ki_nimmt_immer_die_aktuelle_ueberschrift(self):
        for bewertet in (False, True):
            with self.subTest(bewertet=bewertet):
                neu = mel(1, sprache="de", ki=False, titel="Zwölf Tote bei Unglück")
                alt_datei(self.ordner, "2026-12-15-20",
                          {neu.id: eintrag("Drei Tote bei Unglück", 3, ki=False, bewertet=bewertet, zu=neu)})
                (self.ordner / f"{SLOT}.json").unlink(missing_ok=True)
                self.lauf([neu])
                self.assertEqual(self.aufrufe, [])
                self.assertEqual(self.ausgabe()["meldungen"][neu.id]["titel"], "Zwölf Tote bei Unglück")

    def test_geaenderter_titel_oder_text_wird_neu_gefragt(self):
        alt = mel(1, titel="Three dead in accident")
        anderer_text = mel(1, titel="Three dead in accident")
        anderer_text.text = "Twelve people died."
        for neu in (mel(1, titel="Twelve dead in accident"), anderer_text):
            with self.subTest(titel=neu.titel):
                self.aufrufe.clear()
                alt_datei(self.ordner, "2026-12-15-20", {neu.id: eintrag("Drei Tote", zu=alt)})
                (self.ordner / f"{SLOT}.json").unlink(missing_ok=True)
                self.lauf([neu])
                self.assertEqual(len(self.aufrufe), 1)
                self.assertEqual(self.ausgabe()["meldungen"][neu.id]["titel"], "Sachliche Meldung")

    def test_alte_ausgabe_ohne_gueltige_pruefsumme_wird_neu_gefragt(self):
        for wert in (None, "", 5):
            with self.subTest(wert=wert):
                self.aufrufe.clear()
                e = eintrag()
                if wert is None:
                    del e["pruefsumme"]
                else:
                    e["pruefsumme"] = wert
                alt_datei(self.ordner, "2026-12-15-20", {f"{1:012d}": e})
                (self.ordner / f"{SLOT}.json").unlink(missing_ok=True)
                self.assertEqual(self.lauf([mel(1)]), 0)
                self.assertEqual(len(self.aufrufe), 1)

    def test_zweiter_lauf_verwendet_eigene_ausgabe(self):
        self.lauf([mel(1)])
        (self.ordner / f"{SLOT}.json").rename(self.ordner / "2026-12-15-20.json")
        self.lauf([mel(1)])
        self.assertEqual(len(self.aufrufe), 1)
        self.assertEqual(self.ausgabe()["meldungen"][f"{1:012d}"]["titel"], "Sachliche Meldung")

    def test_leerer_titel_wird_nicht_uebernommen(self):
        for leer in ("", "   "):
            with self.subTest(titel=leer):
                self.aufrufe.clear()
                alt_datei(self.ordner, "2026-12-15-20", {f"{1:012d}": eintrag(leer)})
                (self.ordner / f"{SLOT}.json").unlink(missing_ok=True)
                self.lauf([mel(1)])
                self.assertEqual(len(self.aufrufe), 1)
                self.assertNotEqual(self.ausgabe()["meldungen"][f"{1:012d}"]["titel"].strip(), "")

    def test_kaputte_alte_dateien_werden_uebersprungen(self):
        self.ordner.mkdir()
        faelle = {
            "2026-12-15-08": "{kaputt",
            "2026-12-15-14": json.dumps([1, 2, 3]),
            "2026-12-14-08": json.dumps({"meldungen": [1, 2]}),
            "2026-12-14-14": json.dumps({"meldungen": {"a": "kein objekt"}}),
            "2026-12-14-20": json.dumps({"meldungen": {"a": {"titel": 5, "wichtig": "x", "ki": 1}}}),
            "2026-12-13-08": json.dumps({"meldungen": None}),
            "2026-12-13-14": json.dumps({"meldungen": {"a": {"titel": "T", "wichtig": 99, "ki": True}}}),
        }
        for k, v in faelle.items():
            (self.ordner / f"{k}.json").write_text(v, encoding="utf-8")
        alt_datei(self.ordner, "2026-12-15-20", {f"{1:012d}": eintrag("Gute Datei")})
        self.assertEqual(self.lauf([mel(1)]), 0)
        self.assertEqual(self.aufrufe, [])  # die gute Datei wurde trotz kaputter Nachbarn gelesen
        zeilen = [z for z in self.err.splitlines() if "übersprungen" in z]
        self.assertEqual(len(zeilen), len(faelle))
        for k in faelle:
            self.assertEqual(sum(k in z for z in zeilen), 1, k)
        self.assertNotIn("kein objekt", self.err)
        self.assertNotIn("Zuckerwatte", self.err)

    def test_kaputte_alte_datei_wird_ignoriert(self):
        self.ordner.mkdir()
        (self.ordner / "2026-12-15-20.json").write_text("{kaputt", encoding="utf-8")
        self.assertEqual(self.lauf([mel(1)]), 0)


class Protokoll(Basis):
    def test_keine_ueberschriften_im_protokoll(self):
        def kaputt(modell, prompt):
            raise ValueError("irgendwas")
        self.lauf([mel(i, sprache="de") for i in range(1, 6)], frage=kaputt, ausgefallen=["Quelle X"])
        self.assertNotIn(GEHEIM, self.out + self.err)
        self.assertIn("Quelle X", self.out + self.err)

    def test_erfolgslauf_ohne_texte(self):
        self.lauf([mel(i) for i in range(1, 6)])
        self.assertNotIn(GEHEIM, self.out + self.err)
        self.assertIn(SLOT, self.out)

    def test_kaputte_adresse_stoppt_den_lauf_nicht(self):
        schlecht = mel(1)
        schlecht.url = "https://[abc/x"
        self.assertEqual(self.lauf([schlecht, mel(2)]), 0)
        self.assertEqual(list(self.ausgabe()["meldungen"]), [f"{2:012d}"])

    def test_ausgabe_und_index_geschrieben(self):
        self.lauf([mel(1)])
        self.assertEqual(json.loads((self.ordner / "index.json").read_text(encoding="utf-8")), {"ausgaben": [SLOT]})

    def test_volltext_ergaenze_und_zaehlzeile(self):
        m1 = mel(1)
        m1.volltext = [["p", " ".join(f"w{i}" for i in range(130))]]
        m2 = mel(2, quelle="EZB")
        seite = f"<main><p>{' '.join(f's{i}' for i in range(130))}</p></main>".encode("utf-8")
        with mock.patch("fetcher.feeds.hole", return_value=seite):
            self.assertEqual(self.lauf([m1, m2]), 0)
        self.assertIn("Volltexte: 2 von 2", self.out)
        a = self.ausgabe()
        self.assertEqual(a["meldungen"][m1.id]["volltext"], m1.volltext)
        self.assertEqual(a["meldungen"][m2.id]["volltext"], [["p", " ".join(f"s{i}" for i in range(130))]])

    def test_volltext_fehler_stoppt_ausgabe_nicht(self):
        m1 = mel(1)
        m1.volltext = [["p", "Text"]]
        with mock.patch("fetcher.volltext.ergaenze", side_effect=RuntimeError("kaputt " + GEHEIM)):
            self.assertEqual(self.lauf([m1, mel(2)]), 0)
        self.assertIn("Volltexte: 1 von 2", self.out)
        self.assertNotIn(GEHEIM, self.out + self.err)
        self.assertTrue((self.ordner / f"{SLOT}.json").exists())


if __name__ == "__main__":
    unittest.main()
