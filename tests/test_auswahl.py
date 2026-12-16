import json
import unittest
from datetime import datetime, timedelta, timezone

from fetcher import auswahl
from fetcher.auswahl import (BEREICHE, HAUPTBEREICHE, ist_werbung, normiere_url, vorauswahl)
from fetcher.feeds import Meldung, QUELLEN_DATEI

JETZT = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)


def m(titel="Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", bereich="medizin",
      quelle="Quelle A", alter=timedelta(hours=2), url=None, ki=True, id=None):
    url = url or "https://example.org/" + str(abs(hash((titel, quelle))))
    return Meldung(id=id or url[-12:], bereich=bereich, quelle=quelle, sprache="de", titel=titel, text="Text",
                   url=url, zeit=JETZT - alter, ki=ki)


def alle(erg):
    return [x for liste in erg.values() for x in liste]


class Alter(unittest.TestCase):
    def test_25_stunden_wirtschaft_weg_bildung_bleibt(self):
        a = m("Wirtschaft Meldung eins", "wirtschaft", alter=timedelta(hours=25), url="https://e.org/1")
        b = m("Bildung Meldung zwei", "bildung", alter=timedelta(hours=25), url="https://e.org/2")
        erg = vorauswahl([a, b], JETZT)
        self.assertEqual(erg["wirtschaft"], [])
        self.assertEqual([x.id for x, _ in erg["bildung"]], [b.id])

    def test_8_tage_ueberall_weg(self):
        liste = [m(f"Titel {b} etwas anderes", b, alter=timedelta(days=8), url=f"https://e.org/{b}") for b in BEREICHE]
        self.assertEqual(alle(vorauswahl(liste, JETZT)), [])

    def test_sieben_tage_bereiche(self):
        for b in ("ernaehrung", "bildung", "geschichte", "psychologie", "umwelt", "weltraum"):
            x = m("Etwas Langsames", b, alter=timedelta(days=6, hours=23), url="https://e.org/" + b)
            self.assertEqual(len(vorauswahl([x], JETZT)[b]), 1, b)

    def test_zukunft_mehr_als_eine_stunde_weg(self):
        zu = m("Zukunft eins", alter=-timedelta(hours=2), url="https://e.org/z1")
        ok = m("Zukunft zwei", alter=-timedelta(minutes=30), url="https://e.org/z2")
        self.assertEqual([x.id for x, _ in vorauswahl([zu, ok], JETZT)["medizin"]], [ok.id])

    def test_alle_18_schluessel(self):
        self.assertEqual(set(vorauswahl([], JETZT)), set(BEREICHE))
        quellen = json.loads(QUELLEN_DATEI.read_text(encoding="utf-8"))
        self.assertEqual({q["bereich"] for q in quellen}, set(BEREICHE))
        self.assertEqual(len(BEREICHE), 18)


class Doppelte(unittest.TestCase):
    def test_gleiche_url_mit_tracking(self):
        a = m("Erste Fassung der Meldung", quelle="A", url="https://www.example.org/a/?utm_source=x&id=5#top")
        b = m("Völlig anderer Wortlaut hier", quelle="B", url="https://example.org/a?id=5&fbclid=zz")
        erg = vorauswahl([a, b], JETZT)["medizin"]
        self.assertEqual(len(erg), 1)
        self.assertEqual(erg[0][1], 2)

    def test_titelaehnlichkeit(self):
        a = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="A", url="https://e.org/1")
        b = m("Studie: Wirkung des Medikaments bei Herzpatienten gezeigt", quelle="B", url="https://e.org/2")
        erg = vorauswahl([a, b], JETZT)["medizin"]
        self.assertEqual(len(erg), 1)
        self.assertEqual(erg[0][1], 2)

    def test_zwei_gemeinsame_woerter_reichen_nicht(self):
        a = m("Bundesregierung beschliesst Haushalt", quelle="A", url="https://e.org/1")
        b = m("Bundesregierung beschliesst Klimapaket mit vielen Details", quelle="B", url="https://e.org/2")
        self.assertEqual(len(vorauswahl([a, b], JETZT)["medizin"]), 2)

    def test_anzahl_ist_zahl_verschiedener_quellen(self):
        a = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="A", url="https://e.org/1")
        b = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="A", url="https://e.org/2")
        erg = vorauswahl([a, b], JETZT)["medizin"]
        self.assertEqual(len(erg), 1)
        self.assertEqual(erg[0][1], 1)

    def test_behalte_ki_vor_nicht_ki(self):
        a = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="A", url="https://e.org/1", ki=False)
        b = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="B", url="https://e.org/2", ki=True)
        self.assertEqual(vorauswahl([a, b], JETZT)["medizin"][0][0].id, b.id)

    def test_gleiche_ki_dann_reihenfolge(self):
        a = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="A", url="https://e.org/1")
        b = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="B", url="https://e.org/2")
        self.assertEqual(vorauswahl([b, a], JETZT)["medizin"][0][0].id, b.id)

    def test_ereignis_nur_einmal_ueber_bereiche(self):
        a = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", "psychologie", "A", url="https://e.org/1")
        b = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", "medizin", "B", url="https://e.org/2")
        erg = vorauswahl([a, b], JETZT)
        self.assertEqual(len(alle(erg)), 1)
        self.assertEqual(erg["psychologie"][0][1], 2)
        self.assertEqual(erg["medizin"], [])

    def test_normiere_url(self):
        self.assertEqual(normiere_url("HTTPS://www.Example.org/a/?b=1&utm_medium=x#f"),
                         normiere_url("https://example.org/a?b=1"))
        self.assertNotEqual(normiere_url("https://e.org/a?id=1"), normiere_url("https://e.org/a?id=2"))


class Werbung(unittest.TestCase):
    def test_werbewoerter(self):
        for t in ("Anzeige: Neues Sofa", "Gewinnspiel zum Start", "Das Handy im Test", "Kaufberatung Laptop",
                  "Rabatt auf alles", "Gutschein für Leser", "Sponsored Beitrag", "ADVERTORIAL Hautcreme",
                  "Neues Auto IM TEST"):
            self.assertTrue(ist_werbung(t), t)

    def test_ganze_woerter(self):
        for t in ("Anzeigen nehmen zu", "Strafanzeige gegen Firma", "Testverfahren im Testlabor", "Gutscheine"):
            self.assertFalse(ist_werbung(t), t)

    def test_anzeige_polizei(self):
        for t in ("Anzeige gegen Unbekannt", "Er hat Anzeige erstattet", "Polizei: Anzeige wegen Betrugs",
                  "Die Anzeige erstattet ein Zeuge"):
            self.assertFalse(ist_werbung(t), t)

    def test_vorauswahl_entfernt_werbung(self):
        liste = [m("Anzeige: Neues Mittel", url="https://e.org/1"), m("Gewinnspiel läuft", url="https://e.org/2"),
                 m("Kaufberatung Matratzen", url="https://e.org/3"), m("Mittel im Test", url="https://e.org/4"),
                 m("Ernsthafte Meldung zur Lage", url="https://e.org/5")]
        self.assertEqual([x.titel for x, _ in vorauswahl(liste, JETZT)["medizin"]], ["Ernsthafte Meldung zur Lage"])


if __name__ == "__main__":
    unittest.main()
