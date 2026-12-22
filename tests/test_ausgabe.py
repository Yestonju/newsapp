import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from fetcher import ausgabe
from fetcher.auswahl import BEREICHE, HAUPTBEREICHE
from fetcher.ausgabe import baue, slot, speichere
from fetcher.feeds import Meldung, pruefsumme
from fetcher.texte import Text

JETZT = datetime(2026, 12, 16, 6, 58, tzinfo=timezone(timedelta(hours=1)))
_zaehler = [0]


def mel(bereich, wichtig=3, anzahl=1, minuten=0, ki=True, host="e.org", anteil=1.0):
    _zaehler[0] += 1
    n = f"{_zaehler[0]:012d}"
    zeit = datetime(2026, 12, 16, 5, 0, tzinfo=timezone.utc) - timedelta(minutes=minuten)
    m = Meldung(n, bereich, "Q", "de", "Titel " + n, "Text " + n, f"https://{host}/" + n, zeit, True, anteil)
    return (m, anzahl), Text(m.titel, m.text, wichtig, False, ki)


def bau(eintraege):
    """eintraege: Liste von (auswahl-Eintrag, Text). Gibt Ausgabe zurück."""
    auswahl = {b: [] for b in BEREICHE}
    texte = {}
    for (m, n), t in eintraege:
        auswahl[m.bereich].append((m, n))
        texte[m.id] = t
    return baue("2026-12-16-08", auswahl, texte, JETZT), eintraege


class OfflineVorrang(unittest.TestCase):
    def test_lesbar_vor_zeit_aber_nach_wichtig_und_quellenzahl(self):
        neu = mel(HAUPTBEREICHE[0], minuten=0)
        alt = mel(HAUPTBEREICHE[0], minuten=60)
        alt[0][0].offline = True
        a, _ = bau([neu, alt])
        self.assertEqual(a["themen"][HAUPTBEREICHE[0]], [alt[0][0].id, neu[0][0].id])
        for vor in (mel(HAUPTBEREICHE[0], wichtig=4), mel(HAUPTBEREICHE[0], anzahl=2)):
            a, _ = bau([alt, vor])
            self.assertEqual(a["themen"][HAUPTBEREICHE[0]][0], vor[0][0].id)


class SlotTest(unittest.TestCase):
    def test_slot(self):
        wien = timezone(timedelta(hours=1))
        for std, minu, erwartet in ((6, 43, "2026-12-16-08"), (12, 43, "2026-12-16-14"), (18, 43, "2026-12-16-20"),
                                    (0, 30, "2026-12-15-20"), (4, 59, "2026-12-15-20"), (5, 0, "2026-12-16-08"),
                                    (11, 59, "2026-12-16-08"), (12, 0, "2026-12-16-14"), (17, 59, "2026-12-16-14"),
                                    (18, 0, "2026-12-16-20"), (23, 59, "2026-12-16-20")):
            self.assertEqual(slot(datetime(2026, 12, 16, std, minu, tzinfo=wien)), erwartet, (std, minu))

    def test_utc_eingabe(self):
        self.assertEqual(slot(datetime(2026, 12, 16, 5, 43, tzinfo=timezone.utc)), "2026-12-16-08")
        self.assertEqual(slot(datetime(2026, 12, 15, 23, 30, tzinfo=timezone.utc)), "2026-12-15-20")

    def test_sommerzeit(self):
        self.assertEqual(slot(datetime(2026, 7, 1, 4, 43, tzinfo=timezone.utc)), "2026-07-01-08")  # 06:43 MESZ
        self.assertEqual(slot(datetime(2026, 6, 30, 22, 30, tzinfo=timezone.utc)), "2026-06-30-20")  # 00:30 MESZ

    def test_umstellung(self):
        # 2026-03-29: 02:00 -> 03:00 (UTC 01:00); 2026-10-25: 03:00 -> 02:00 (UTC 01:00)
        self.assertEqual(slot(datetime(2026, 3, 29, 2, 59, tzinfo=timezone.utc)), "2026-03-28-20")  # 04:59 MESZ
        self.assertEqual(slot(datetime(2026, 3, 29, 3, 0, tzinfo=timezone.utc)), "2026-03-29-08")  # 05:00 MESZ
        self.assertEqual(slot(datetime(2026, 10, 25, 3, 59, tzinfo=timezone.utc)), "2026-10-24-20")  # 04:59 MEZ
        self.assertEqual(slot(datetime(2026, 10, 25, 4, 0, tzinfo=timezone.utc)), "2026-10-25-08")  # 05:00 MEZ
        self.assertEqual(slot(datetime(2026, 10, 25, 0, 30, tzinfo=timezone.utc)), "2026-10-24-20")  # 02:30 MESZ

    def test_naiv_wird_abgelehnt(self):
        with self.assertRaises(ValueError):
            slot(datetime(2026, 12, 16, 6, 43))


class Baue(unittest.TestCase):
    def test_leer(self):
        a, _ = bau([])
        self.assertEqual(a["titelseite"], {"oben": [], "ausserdem": [], "spalten": {b: [] for b in HAUPTBEREICHE}})
        self.assertEqual(a["themen"], {b: [] for b in BEREICHE})
        self.assertEqual(a["meldungen"], {})
        self.assertEqual(a["id"], "2026-12-16-08")
        self.assertEqual(a["erstellt"], "2026-12-16T06:58:00+01:00")

    def test_autor_und_lizenz_immer_als_text(self):
        ohne, mit = mel("medizin"), mel("medizin")
        m = mit[0][0]
        m.autor, m.lizenz, m.lizenz_url = "Erika Muster", "CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"
        a, _ = bau([ohne, mit])
        felder = ("autor", "lizenz", "lizenz_url")
        self.assertEqual([a["meldungen"][ohne[0][0].id][k] for k in felder], ["", "", ""])
        self.assertEqual([a["meldungen"][m.id][k] for k in felder], [m.autor, m.lizenz, m.lizenz_url])

    def test_oben_je_hauptbereich_wichtigste_zuerst(self):
        e = [mel("medizin", 3), mel("medizin", 5), mel("psychologie", 4), mel("wissenschaft", 2),
             mel("weltpolitik", 5, anzahl=3)]
        a, e = bau(e)
        ids = [x[0][0].id for x in e]
        self.assertEqual(a["titelseite"]["oben"], [ids[4], ids[1], ids[2], ids[3]])
        self.assertEqual(len(a["titelseite"]["oben"]), 4)

    def test_reihung_wichtig_dann_quellen_dann_zeit(self):
        e = [mel("medizin", 4, 1, 10), mel("medizin", 4, 2, 50), mel("medizin", 4, 2, 5), mel("medizin", 5, 1, 90)]
        a, e = bau(e)
        i = [x[0][0].id for x in e]
        self.assertEqual(a["themen"]["medizin"], [i[3], i[2], i[1], i[0]])

    def test_spalten_je_drei_ohne_doppelte(self):
        e = [mel("medizin", 5 - min(k, 3)) for k in range(7)]
        a, e = bau(e)
        i = [x[0][0].id for x in e]
        self.assertEqual(a["titelseite"]["oben"], [i[0]])
        self.assertEqual(a["titelseite"]["spalten"]["medizin"], i[1:4])
        self.assertEqual(a["titelseite"]["spalten"]["psychologie"], [])
        vorn = a["titelseite"]["oben"] + a["titelseite"]["ausserdem"] + sum(a["titelseite"]["spalten"].values(), [])
        self.assertEqual(len(vorn), len(set(vorn)))

    def test_ausserdem_verschiedene_bereiche_nur_wichtig_3(self):
        e = [mel("inland", 5), mel("inland", 4), mel("europa", 3), mel("wirtschaft", 2), mel("technik", 4),
             mel("kultur", 3), mel("sport", 3)]
        a, e = bau(e)
        i = [x[0][0].id for x in e]
        aus = a["titelseite"]["ausserdem"]
        self.assertEqual(aus, [i[0], i[4], i[2]])
        self.assertEqual(len({a["meldungen"][x]["bereich"] for x in aus}), 3)
        self.assertNotIn(i[3], aus)

    def test_ausserdem_weniger_wenn_nicht_genug(self):
        a, e = bau([mel("inland", 2), mel("europa", 3)])
        self.assertEqual(len(a["titelseite"]["ausserdem"]), 1)

    def test_themen_hoechstens_8_und_darf_wiederholen(self):
        e = [mel("medizin", 3, minuten=k) for k in range(12)]
        a, e = bau(e)
        self.assertEqual(len(a["themen"]["medizin"]), 8)
        self.assertIn(a["titelseite"]["oben"][0], a["themen"]["medizin"])
        self.assertEqual(set(a["themen"]), set(BEREICHE))

    def test_meldungen_nur_referenzierte(self):
        e = [mel("medizin", 3, minuten=k) for k in range(12)]
        a, e = bau(e)
        refs = set(sum(a["themen"].values(), [])) | set(a["titelseite"]["oben"]) | set(a["titelseite"]["ausserdem"]) \
            | set(sum(a["titelseite"]["spalten"].values(), []))
        self.assertEqual(set(a["meldungen"]), refs)
        self.assertEqual(len(refs), 8)

    def test_meldung_felder(self):
        a, e = bau([mel("medizin", 4, ki=False)])
        m = e[0][0][0]
        self.assertEqual(a["meldungen"][m.id], {
            "bereich": "medizin", "titel": m.titel, "text": m.text, "quelle": "Q", "url": m.url,
            "zeit": "2026-12-16T05:00:00+00:00", "sprache": "de", "ki": False, "wichtig": 4,
            "bewertet": False, "autor": "", "lizenz": "", "lizenz_url": "", "volltext": [],
            "pruefsumme": pruefsumme(m),
        })

    def test_volltext_wird_uebernommen(self):
        e = mel("medizin")
        e[0][0].volltext = [["h", "Abschnitt"], ["p", "Langer Text"]]
        a, _ = bau([e])
        self.assertEqual(a["meldungen"][e[0][0].id]["volltext"], [["h", "Abschnitt"], ["p", "Langer Text"]])

    def test_pruefsumme_nur_bei_quellen_mit_ki(self):
        e = mel("medizin")
        e[0][0].ki = False
        a, _ = bau([e])
        self.assertEqual(a["meldungen"][e[0][0].id]["pruefsumme"], "")

    def test_meldung_ohne_text_entfaellt(self):
        (m, n), t = mel("medizin")
        auswahl = {b: [] for b in BEREICHE}
        auswahl["medizin"].append((m, n))
        a = baue("2026-12-16-08", auswahl, {}, JETZT)
        self.assertEqual(a["themen"]["medizin"], [])
        self.assertEqual(a["meldungen"], {})


def hosts_ok(test, a, grenze=0.33):
    """Prüft: je Host mit Grenze höchstens floor(grenze * n) auf der Titelseite und in der ganzen Ausgabe."""
    ts = a["titelseite"]
    vorn = ts["oben"] + ts["ausserdem"] + [i for l in ts["spalten"].values() for i in l]
    for name, ids in (("Titelseite", vorn), ("Ausgabe", list(a["meldungen"]))):
        je_host = {}
        for i in ids:
            h = a["meldungen"][i]["url"].split("/")[2]
            je_host[h] = je_host.get(h, 0) + 1
        for h in je_host:
            if h.startswith("begrenzt"):
                test.assertLessEqual(je_host[h], int(grenze * len(ids) + 1e-9), f"{name} {h}")


class Anteil(unittest.TestCase):
    def ids(self, a):
        return a["meldungen"]

    def test_begrenzte_in_grosser_menge(self):
        e = []
        for b in HAUPTBEREICHE:
            e += [mel(b, 5, minuten=k, host="begrenzt.at", anteil=0.33) for k in range(6)]
            e += [mel(b, 3, minuten=k) for k in range(6)]
        a, _ = bau(e)
        hosts_ok(self, a)
        ts = a["titelseite"]
        vorn = ts["oben"] + ts["ausserdem"] + [i for l in ts["spalten"].values() for i in l]
        self.assertEqual(len(vorn), 16)
        self.assertEqual(sum(1 for i in vorn if "begrenzt" in a["meldungen"][i]["url"]), 5)  # floor(.33 * 16)

    def test_hoechste_begrenzte_bleiben_niedrigste_fallen(self):
        e = [mel("medizin", w, host="begrenzt.at", anteil=0.33) for w in (5, 4, 3, 2)]
        e += [mel("medizin", 3, minuten=k) for k in range(1, 7)]
        a, e = bau(e)
        hosts_ok(self, a)
        behalten = [x for x in e[:4] if x[0][0].id in a["meldungen"]]
        self.assertEqual([x[1].wichtig for x in behalten], [5, 4][:len(behalten)])

    def test_nur_begrenzte_uebrig_nichts_wird_gezeigt(self):
        e = [mel(b, 4, host="begrenzt.at", anteil=0.33) for b in HAUPTBEREICHE for _ in range(3)]
        a, _ = bau(e)
        self.assertEqual(a["meldungen"], {})
        self.assertEqual(a["titelseite"]["oben"], [])
        self.assertEqual(set(a["themen"]), set(BEREICHE))

    def test_einzelne_unbegrenzte_reichen_nicht_fuer_begrenzte(self):
        e = [mel("medizin", 5, host="begrenzt.at", anteil=0.33), mel("medizin", 4, host="begrenzt.at", anteil=0.33),
             mel("medizin", 3), mel("medizin", 3)]
        a, _ = bau(e)
        self.assertEqual(len(a["meldungen"]), 2)  # floor(.33 * 3) = 0: erst ab 4 Meldungen insgesamt eine begrenzte
        self.assertTrue(all("begrenzt" not in x["url"] for x in a["meldungen"].values()))

    def test_hosts_werden_getrennt_gezaehlt(self):
        e = [mel("medizin", 5, host="www.begrenzt-a.at", anteil=0.5), mel("medizin", 5, host="begrenzt-a.at", anteil=0.5),
             mel("medizin", 4, host="begrenzt-b.at", anteil=0.5), mel("medizin", 3), mel("medizin", 3),
             mel("medizin", 3), mel("medizin", 3)]
        a, _ = bau(e)
        je = {}
        for x in a["meldungen"].values():
            h = x["url"].split("/")[2].removeprefix("www.")
            je[h] = je.get(h, 0) + 1
        gesamt = len(a["meldungen"])
        self.assertLessEqual(je.get("begrenzt-a.at", 0), gesamt // 2)
        self.assertLessEqual(je.get("begrenzt-b.at", 0), gesamt // 2)
        self.assertEqual(je.get("begrenzt-a.at"), 2)  # www. wird gleichgesetzt
        self.assertEqual(je.get("begrenzt-b.at"), 1)

    def test_wechselwirkung_mit_8_und_3(self):
        e = [mel("medizin", 5, minuten=k, host="begrenzt.at", anteil=0.33) for k in range(10)]
        e += [mel("medizin", 3, minuten=k) for k in range(8)]
        a, _ = bau(e)
        themen = a["themen"]["medizin"]
        self.assertEqual(len(themen), 8)
        self.assertEqual(sum(1 for i in themen if "begrenzt" in a["meldungen"][i]["url"]), 2)  # floor(.33 * 8)
        hosts_ok(self, a)
        self.assertEqual(len(a["titelseite"]["spalten"]["medizin"]), 3)
        self.assertEqual(len(a["titelseite"]["oben"]), 1)

    def test_ohne_begrenzung_unveraendert(self):
        e = [mel("medizin", 3, minuten=k) for k in range(12)]
        a, _ = bau(e)
        self.assertEqual(len(a["themen"]["medizin"]), 8)


class Speichere(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.ordner = Path(self._t.name) / "ausgabe"

    def ausg(self, id_):
        return {"id": id_, "meldungen": {}}

    def test_schreibt_und_index(self):
        speichere(self.ausg("2026-12-16-08"), self.ordner)
        speichere(self.ausg("2026-12-16-14"), self.ordner)
        self.assertEqual(json.loads((self.ordner / "2026-12-16-08.json").read_text(encoding="utf-8"))["id"],
                         "2026-12-16-08")
        self.assertEqual(json.loads((self.ordner / "index.json").read_text(encoding="utf-8")),
                         {"ausgaben": ["2026-12-16-14", "2026-12-16-08"]})
        self.assertEqual(sorted(p.name for p in self.ordner.iterdir()),
                         ["2026-12-16-08.json", "2026-12-16-14.json", "index.json"])

    def test_loescht_aelter_als_7_tage_nach_slotdatum(self):
        self.ordner.mkdir()
        for n in ("2026-12-08-20", "2026-12-09-08", "2026-12-09-20", "2026-12-15-14"):
            (self.ordner / f"{n}.json").write_text("{}", encoding="utf-8")
        speichere(self.ausg("2026-12-16-08"), self.ordner)
        self.assertEqual(json.loads((self.ordner / "index.json").read_text(encoding="utf-8"))["ausgaben"],
                         ["2026-12-16-08", "2026-12-15-14", "2026-12-09-20", "2026-12-09-08"])
        self.assertFalse((self.ordner / "2026-12-08-20.json").exists())

    def test_fremde_dateien_bleiben(self):
        self.ordner.mkdir()
        for n in ("notiz.txt", "2020-01-01-08.json.bak", "2020-01-01.json", "x.json"):
            (self.ordner / n).write_text("x", encoding="utf-8")
        speichere(self.ausg("2026-12-16-08"), self.ordner)
        for n in ("notiz.txt", "2020-01-01-08.json.bak", "2020-01-01.json", "x.json"):
            self.assertTrue((self.ordner / n).exists(), n)

    def test_erst_zwischendatei_dann_ersetzen(self):
        aufrufe = []
        echt = ausgabe.os.replace

        def spion(quelle, ziel):
            aufrufe.append((Path(quelle).parent, Path(ziel).name, Path(quelle).exists()))
            return echt(quelle, ziel)

        with mock.patch.object(ausgabe.os, "replace", spion):
            speichere(self.ausg("2026-12-16-08"), self.ordner)
        self.assertEqual(aufrufe[0], (self.ordner, "2026-12-16-08.json", True))

    def test_fehler_laesst_alte_datei_und_raeumt_auf(self):
        self.ordner.mkdir()
        alt = self.ordner / "2026-12-16-08.json"
        alt.write_text('{"alt": 1}', encoding="utf-8")
        with mock.patch.object(ausgabe.os, "replace", side_effect=OSError("kaputt")):
            with self.assertRaises(OSError):
                speichere(self.ausg("2026-12-16-08"), self.ordner)
        self.assertEqual(alt.read_text(encoding="utf-8"), '{"alt": 1}')
        self.assertEqual([p.name for p in self.ordner.iterdir()], ["2026-12-16-08.json"])

    def test_ungueltiger_dateiname_bricht_nicht_ab(self):
        self.ordner.mkdir()
        for n in ("2026-99-99-08.json", "2026-02-30-14.json"):
            (self.ordner / n).write_text("{}", encoding="utf-8")
        speichere(self.ausg("2026-12-16-08"), self.ordner)
        self.assertEqual(json.loads((self.ordner / "index.json").read_text(encoding="utf-8")),
                         {"ausgaben": ["2026-12-16-08"]})
        self.assertTrue((self.ordner / "2026-99-99-08.json").exists())

    def test_misslungenes_loeschen_stoppt_index_nicht(self):
        self.ordner.mkdir()
        alt = self.ordner / "2026-12-01-08.json"
        alt.write_text("{}", encoding="utf-8")
        echt = Path.unlink

        def kaputt(self_, *a, **k):
            if self_.name == "2026-12-01-08.json":
                raise PermissionError("gesperrt")
            return echt(self_, *a, **k)
        with mock.patch.object(Path, "unlink", kaputt):
            speichere(self.ausg("2026-12-16-08"), self.ordner)
        liste = json.loads((self.ordner / "index.json").read_text(encoding="utf-8"))["ausgaben"]
        self.assertEqual(liste, ["2026-12-16-08", "2026-12-01-08"])

    def test_index_auch_bei_unerwartetem_fehler_beim_aufraeumen(self):
        self.ordner.mkdir()
        (self.ordner / "2026-12-01-08.json").write_text("{}", encoding="utf-8")
        with mock.patch.object(ausgabe, "_aufraeumen", side_effect=RuntimeError("x")):
            with self.assertRaises(RuntimeError):
                speichere(self.ausg("2026-12-16-08"), self.ordner)
        self.assertEqual(json.loads((self.ordner / "index.json").read_text(encoding="utf-8"))["ausgaben"][0],
                         "2026-12-16-08")

    def test_alte_zwischendateien_werden_geloescht(self):
        self.ordner.mkdir()
        for n in (".tmp-abc123.json", ".tmp-zzz.json", ".tmp-keinjson.txt", "tmp-nicht.json"):
            (self.ordner / n).write_text("x", encoding="utf-8")
        speichere(self.ausg("2026-12-16-08"), self.ordner)
        namen = {p.name for p in self.ordner.iterdir()}
        self.assertNotIn(".tmp-abc123.json", namen)
        self.assertNotIn(".tmp-zzz.json", namen)
        self.assertIn(".tmp-keinjson.txt", namen)
        self.assertIn("tmp-nicht.json", namen)

    def test_lf_und_utf8(self):
        a = {"id": "2026-12-16-08", "meldungen": {"a": {"titel": "Über Größe"}}}
        speichere(a, self.ordner)
        roh = (self.ordner / "2026-12-16-08.json").read_bytes()
        self.assertNotIn(b"\r", roh)
        self.assertIn("Über Größe".encode("utf-8"), roh)


if __name__ == "__main__":
    unittest.main()
