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
    def test_medizin_gesellschaft_kultur_drei_tage(self):
        for bereich in ("medizin", "gesellschaft", "kultur"):
            jung = m("Junge Meldung eins", bereich, alter=timedelta(hours=71), url="https://e.org/1")
            alt = m("Alte Meldung zwei", bereich, alter=timedelta(hours=73), url="https://e.org/2")
            erg = vorauswahl([jung, alt], JETZT)
            self.assertEqual([x.titel for x, _ in erg[bereich]], ["Junge Meldung eins"])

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
        eigene = {q["bereich"] for q in quellen}
        self.assertNotIn("ki", eigene)  # ki entsteht nur aus technik
        self.assertEqual(eigene | {"ki"}, set(BEREICHE))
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
        b = m("Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="B", url="https://e.org/2")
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

    def test_kaputte_url_entfaellt_ohne_absturz(self):
        schlecht = m("Etwas mit kaputter Adresse hier", url="https://[abc/x")
        gut = m("Etwas anderes ganz Normales", url="https://e.org/gut")
        self.assertEqual([x.id for x, _ in vorauswahl([schlecht, gut], JETZT)["medizin"]], [gut.id])

    def test_neueste_bei_gleichem_rang(self):
        a = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="A", url="https://e.org/1",
              alter=timedelta(hours=5))
        b = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="B", url="https://e.org/2",
              alter=timedelta(hours=1))
        self.assertEqual(vorauswahl([a, b], JETZT)["medizin"][0][0].id, b.id)

    def test_unbegrenzte_quelle_hat_vorrang(self):
        a = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="A", url="https://e.org/1")
        b = m("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten", quelle="B", url="https://e.org/2")
        a.max_anteil = 0.33
        self.assertEqual(vorauswahl([a, b], JETZT)["medizin"][0][0].id, b.id)
        b.max_anteil = 0.33
        a.max_anteil = 1.0
        self.assertEqual(vorauswahl([b, a], JETZT)["medizin"][0][0].id, a.id)

    def test_normiere_url(self):
        self.assertEqual(normiere_url("HTTPS://www.Example.org/a/?b=1&utm_medium=x#f"),
                         normiere_url("https://example.org/a?b=1"))
        self.assertNotEqual(normiere_url("https://e.org/a?id=1"), normiere_url("https://e.org/a?id=2"))


TRENNEN = [
    ("Zahl der Toten nach Erdbeben in der Türkei steigt auf 500",
     "Zahl der Toten nach Überschwemmung in Spanien steigt auf 200"),
    ("Zahl der Toten nach Erdbeben in der Türkei steigt auf 500",
     "Zahl der Toten nach Busunglück in Indien steigt auf 40"),
    ("Zahl der Toten nach Überschwemmung in Spanien steigt auf 200",
     "Zahl der Toten nach Busunglück in Indien steigt auf 40"),
    ("Zahl der Toten nach Erdbeben in der Türkei steigt", "Zahl der Toten nach Busunglück in Indien steigt"),
    ("Inflation in Österreich sinkt im November auf 2,1 Prozent",
     "Inflation in der Eurozone sinkt im November auf 2,4 Prozent"),
    ("Inflation in Österreich sinkt im November deutlich", "Inflation in der Eurozone sinkt im November deutlich"),
    ("EU-Parlament stimmt für Verbot von Plastikverpackungen", "EU-Parlament stimmt für Verbot von Verbrenner-Motoren"),
    ("Nationalrat beschließt Budget für 2027", "Nationalrat beschließt Pensionserhöhung für 2027"),
    ("Bundesregierung einigt sich auf Reform der Pflege", "Bundesregierung einigt sich auf Reform der Schulen"),
    ("Leitzins der EZB bleibt im Dezember unverändert", "Leitzins der Fed bleibt im Dezember unverändert"),
    ("Austria Wien gewinnt Derby gegen Rapid Wien", "Sturm Graz gewinnt Derby gegen Rapid Wien"),
    ("Austria Wien gewinnt Derby gegen Rapid", "Sturm Graz gewinnt Derby gegen Rapid"),
    ("Apple stellt neues iPhone mit besserer Kamera vor", "Samsung stellt neues Smartphone mit besserer Kamera vor"),
    ("Wetterdienst warnt vor Sturm in Salzburg und Tirol", "Wetterdienst warnt vor Hochwasser in Kärnten und Steiermark"),
    ("Rapid Wien verpflichtet Stürmer aus Brasilien", "Austria Wien verpflichtet Torhüter aus Brasilien"),
    ("Studie: Rotes Fleisch erhöht Risiko für Darmkrebs", "Studie: Rotes Fleisch senkt Risiko für Herzinfarkt"),
    ("Bundeskanzler trifft Präsidenten von Frankreich in Paris", "Bundeskanzler trifft Präsidenten von Polen in Warschau"),
    ("NASA verschiebt Start der Mondrakete auf März", "ESA verschiebt Start der Marssonde auf Juni"),
    ("Streik bei der Bahn legt Zugverkehr in Österreich lahm", "Streik bei der Lufthansa legt Flugverkehr in Deutschland lahm"),
    ("Preise für Strom steigen im Jänner um 5 Prozent", "Preise für Gas steigen im Jänner um 8 Prozent"),
    ("Wirtschaft in Österreich wächst im dritten Quartal um 0,2 Prozent",
     "Wirtschaft in Deutschland wächst im dritten Quartal um 0,1 Prozent"),
    ("Österreichs Wirtschaft wächst im dritten Quartal", "Deutschlands Wirtschaft wächst im dritten Quartal"),
    ("Hund rettet Kind aus Fluss in Linz", "Katze rettet Kind aus Fluss in Graz"),
    ("Bundestag beschließt Rentenpaket mit großer Mehrheit", "Bundestag lehnt Rentenpaket mit großer Mehrheit ab"),
    ("Österreich gewinnt Länderspiel gegen Deutschland", "Deutschland gewinnt Länderspiel gegen Österreich"),
    ("Streik bei der Bahn legt Verkehr in Deutschland lahm", "Streik bei der Post legt Verkehr in Deutschland lahm"),
    ("Rapid Wien schlägt Sturm Graz 2:1", "Rapid Wien schlägt Austria Wien 2:1"),
    ("Gericht verurteilt Ex-Manager zu drei Jahren Haft", "Gericht verurteilt Ex-Manager zu fünf Jahren Haft"),
    ("Eurovision Song Contest 2026 findet in Wien statt", "Eurovision Song Contest 2026 findet in Basel statt"),
    # nur eine Seite fügt etwas hinzu (Teilmenge), aber mit Verneinung oder Gegenteil
    ("Regierung plant Steuererhöhung im Herbst", "Regierung plant keine Steuererhöhung im Herbst"),
    ("Regierung plant Steuererhöhung im Herbst", "Regierung plant nicht die Steuererhöhung im Herbst"),
    ("Einigung mit der Opposition im Parlament erzielt", "Einigung ohne die Opposition im Parlament erzielt"),
    ("Verhandlungen über das Budget in Wien", "Verhandlungen über das Budget in Wien gescheitert"),
    ("Antrag der Opposition im Nationalrat", "Antrag der Opposition im Nationalrat abgelehnt"),
    ("Minister bestätigt Rücktritt von Landeschef", "Minister dementiert Rücktritt von Landeschef"),
    ("Klage nach Unfall in Graz", "Klage gegen Lenker nach Unfall in Graz"),
    ("Opposition fordert Rücktritt der Ministerin nach Skandal", "Opposition fordert nie Rücktritt der Ministerin nach Skandal"),
    # nur eine Seite nennt eine Wiederholung oder ein früheres Amt
    ("Kanzler besucht Flutgebiet", "Kanzler besucht Flutgebiet erneut"),
    ("Kanzler besucht Schule in Linz", "Kanzler besucht wieder Schule in Linz"),
    ("Streik am Flughafen Wien", "Zweiter Streik am Flughafen Wien"),
    ("Untersuchung nach Brand in Villach", "Zweite Untersuchung nach Brand in Villach"),
    ("Todesopfer nach Lawine in Vorarlberg", "Zweites Todesopfer nach Lawine in Vorarlberg"),
    ("Gemeinde eröffnet Kindergarten in Wels", "Gemeinde eröffnet zweiten Kindergarten in Wels"),
    ("Anschlag auf Pipeline im Norden", "Dritter Anschlag auf Pipeline im Norden"),
    ("Impfung gegen Masern empfohlen", "Dritte Impfung gegen Masern empfohlen"),
    ("Gold für Kärntner Schwimmerin", "Drittes Gold für Kärntner Schwimmerin"),
    ("Forscher finden Mond bei Saturn", "Forscher finden dritten Mond bei Saturn"),
    ("Tote bei Unfall in Graz", "Tote bei zweitem Unfall in Graz"),
    ("Verletzte bei Brand in Linz", "Verletzte bei drittem Brand in Linz"),
    ("Tote bei zweitem Unfall in Wels", "Tote bei drittem Unfall in Wels"),
    ("Minister gesteht Steuerbetrug im Amt", "Ex-Minister gesteht Steuerbetrug im Amt"),
    # gleiche Wörter, andere Reihenfolge: vertauschte Akteure
    ("Hund beißt Briefträger vor Haus in Linz", "Briefträger beißt Hund vor Haus in Linz"),
    # zwei gemeinsame Wörter reichen nicht
    ("Nationalrat tagt", "Nationalrat tagt heute"),
]
ZUSAMMEN = [
    ("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten",
     "Studie zeigt Wirkung eines Medikaments bei Herzpatienten"),
    ("OMV meldet Gewinnrückgang im dritten Quartal", "OMV: Gewinnrückgang im dritten Quartal"),
    ("Tesla ruft 100.000 Fahrzeuge wegen Bremsproblemen zurück", "Tesla ruft 100.000 Fahrzeuge zurück"),
    ("Mehr als 500 Tote nach Erdbeben in der Türkei", "500 Tote nach Erdbeben in der Türkei"),
    ("WHO warnt vor Grippewelle in Europa", "WHO warnt vor starker Grippewelle in Europa"),
    ("Apple unveils new iPhone with improved camera", "Apple unveils iPhone with improved camera"),
    ("Stadt Wien plant Radwege in Floridsdorf", "Wien plant Radwege in Floridsdorf"),
    ("Experten warnen vor neuen Betrugsmaschen am Telefon", "Experten warnen vor neuen Betrugsmasche am Telefon"),
    ("Österreich gewinnt Länderspiel gegen Italien mit 2:1", "Österreich gewinnt Länderspiel gegen Italien mit 2:1"),
    ("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten",
     "Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten"),
    # Wiederholung auf beiden Seiten, auch in anderer Beugung
    ("Kanzler besucht erneut Flutgebiet in Kärnten", "Kanzler besucht erneut Flutgebiet"),
    ("Ex-Minister gesteht Steuerbetrug im Amt", "Ex-Minister gesteht Steuerbetrug"),
    ("Zweiter Streik am Flughafen Wien", "Zweiten Streik am Flughafen Wien angekündigt"),
    ("Zweiter Unfall in Graz", "Tote bei zweitem Unfall in Graz"),
    ("Dritter Brand in Villach", "Verletzte nach drittem Brand in Villach"),
]
# Umschreibungen, die bewusst nicht zusammengelegt werden (beide Seiten haben eigene Wörter oder andere Reihenfolge)
VERPASST = [
    ("Zahl der Toten nach Erdbeben in der Türkei steigt auf 500", "Erdbeben in der Türkei: Zahl der Toten steigt auf 500"),
    ("Nationalrat beschließt Budget für 2027", "Budget für 2027 vom Nationalrat beschlossen"),
    ("Neue Studie zeigt Wirkung eines Medikaments bei Herzpatienten",
     "Studie: Wirkung des Medikaments bei Herzpatienten gezeigt"),
]


class Aehnlichkeit(unittest.TestCase):
    def paar(self, a, b):
        x = m(a, quelle="A", url="https://e.org/x1")
        y = m(b, quelle="B", url="https://e.org/x2")
        return vorauswahl([x, y], JETZT)["medizin"]

    def test_verschiedene_bleiben_getrennt(self):
        self.assertGreaterEqual(len(TRENNEN), 20)
        for a, b in TRENNEN:
            with self.subTest(a=a, b=b):
                erg = self.paar(a, b)
                self.assertEqual(len(erg), 2)
                self.assertEqual([n for _, n in erg], [1, 1])

    def test_gleiche_ereignisse_werden_zusammengelegt(self):
        self.assertGreaterEqual(len(ZUSAMMEN), 10)
        for a, b in ZUSAMMEN:
            with self.subTest(a=a, b=b):
                erg = self.paar(a, b)
                self.assertEqual(len(erg), 1)
                self.assertEqual(erg[0][1], 2)

    def test_verpasste_umschreibungen_bleiben_getrennt(self):
        for a, b in VERPASST:
            with self.subTest(a=a):
                self.assertEqual(len(self.paar(a, b)), 2)

    def test_kette_umgeht_die_regel_nicht(self):
        x = m("Wien plant Radwege in Floridsdorf und Donaustadt", quelle="A", url="https://e.org/x", alter=timedelta(hours=1))
        y = m("Wien plant Radwege in Floridsdorf", quelle="B", url="https://e.org/y", alter=timedelta(hours=2))
        z = m("Wien plant Radwege in Floridsdorf mit Sonderförderung", quelle="C", url="https://e.org/z",
              alter=timedelta(hours=3))
        for reihenfolge in ([x, y, z], [z, y, x], [y, z, x]):
            erg = vorauswahl(reihenfolge, JETZT)["medizin"]
            self.assertEqual(sorted(n for _, n in erg), [1, 2], reihenfolge)
            self.assertEqual({e.id for e, n in erg if n == 2}, {x.id})

    def test_in_grosser_menge_bleiben_getrennte_getrennt(self):
        # ohne die Paare, die mit anderen Paaren dasselbe Ereignis in kürzerer Form zeigen
        eindeutig = sorted({x for i, p in enumerate(TRENNEN) if i != 11 for x in p})
        liste = [m(x, quelle=f"Q{i}", url=f"https://e.org/a{i}") for i, x in enumerate(eindeutig)]
        erg = vorauswahl(liste, JETZT)["medizin"]
        self.assertEqual(len(erg), len(eindeutig))
        self.assertEqual({n for _, n in erg}, {1})


class KiBereich(unittest.TestCase):
    def tech(self, titel, text="Text", bereich="technik"):
        x = m(titel, bereich, url="https://e.org/" + str(abs(hash(titel))))
        x.text = text
        return x

    def wohin(self, x):
        erg = vorauswahl([x], JETZT)
        orte = [b for b, liste in erg.items() if liste]
        self.assertEqual(len(orte), 1)
        return orte[0]

    def test_verschoben(self):
        for titel in ("KI-Modell schlägt Ärzte bei der Diagnose", "Neue AI-Chips von Nvidia", "Wie KI die Arbeit verändert",
                      "Künstliche Intelligenz im Büro", "Mit Künstlicher Intelligenz gegen Betrug",
                      "Chatbot verwirrt Kunden", "Neue Sprachmodelle erkennen Betrug", "OpenAI stellt Neuheit vor",
                      "ChatGPT bekommt eine neue Funktion", "Anthropic sammelt Geld ein", "DeepMind löst altes Rätsel",
                      "Machine Learning in der Praxis", "Maschinelles Lernen erkennt Krebs früh",
                      "Mit maschinellem Lernen gegen Betrug", "Claude von Anthropic schreibt Code",
                      "Gemini: Google bringt Update", "Mistral stellt neues Modell vor", "Copilot: Microsoft ändert Preise",
                      "Claude und Gemini im Vergleich"):
            with self.subTest(titel=titel):
                self.assertEqual(self.wohin(self.tech(titel)), "ki")

    def test_nicht_verschoben(self):
        for titel in ("Kia ruft Autos zurück", "Kino-Start im Dezember", "Mai bringt Sonne", "Claudia testet Smartphone",
                      "Ai Weiwei zeigt Werke", "Neue ki-lose Geräte", "AIDS-Hilfe bekommt Geld", "KIA Werk wird erweitert",
                      "Claude Monet Ausstellung in Wien", "Gemini Sternbild am Himmel", "Mistral weht in Südfrankreich",
                      "Copilot im Cockpit gestorben"):
            with self.subTest(titel=titel):
                self.assertEqual(self.wohin(self.tech(titel)), "technik")

    def test_schwache_namen_mit_zweitem_hinweis_im_text(self):
        self.assertEqual(self.wohin(self.tech("Gemini im Alltag", text="Das neue Modell von Gemini ist schnell")), "ki")
        self.assertEqual(self.wohin(self.tech("Claude im Alltag", text="Ein Assistent hilft beim Schreiben")), "ki")
        self.assertEqual(self.wohin(self.tech("Claude im Alltag", text="Der Maler Claude lebte in Frankreich")), "technik")

    def test_starker_hinweis_nur_im_text_reicht_nicht(self):
        self.assertEqual(self.wohin(self.tech("Neue Geräte im Handel", text="Mit KI und Chatbot")), "technik")

    def test_andere_bereiche_bleiben(self):
        self.assertEqual(self.wohin(self.tech("KI-Chips treiben die Börse", bereich="wirtschaft")), "wirtschaft")
        self.assertEqual(self.wohin(self.tech("KI erkennt Krebs früher", bereich="medizin")), "medizin")

    def test_nur_in_ki_nicht_auch_in_technik(self):
        erg = vorauswahl([self.tech("KI-Modell schlägt Ärzte")], JETZT)
        self.assertEqual(len(erg["ki"]), 1)
        self.assertEqual(erg["technik"], [])
        self.assertEqual(erg["ki"][0][0].bereich, "ki")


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
