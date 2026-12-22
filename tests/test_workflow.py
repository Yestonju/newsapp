"""Feste Regeln für .github/workflows/news.yml, als Text geprüft (kein YAML-Leser in der Standardbibliothek)."""
import re
import unittest
from pathlib import Path

DATEI = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "news.yml"


class NewsWorkflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        roh = DATEI.read_text(encoding="utf-8")
        # Reine Kommentarzeilen zählen nicht
        cls.text = "\n".join(z for z in roh.splitlines() if not z.lstrip().startswith("#"))
        cls.kopf, rest = cls.text.split("\njobs:\n")
        cls.bau, cls.seite = rest.split("\n  veroeffentlichen:\n")
        cls.schritte = re.split(r"\n      - name: ", cls.bau)[1:]

    def schritt(self, anfang):
        treffer = [s for s in self.schritte if s.startswith(anfang)]
        self.assertEqual(len(treffer), 1, anfang)
        return treffer[0]

    def test_zeitplan_wiener_zeit(self):
        plan = re.findall(r'- cron: "([^"]+)"\n +timezone: "Europe/Vienna"', self.kopf)
        self.assertEqual(plan, ["17 * * * *", "47 0-7 * * *"])  # stündlich, weil GitHub Starts stark verspätet
        self.assertEqual(self.kopf.count("cron:"), 2)

    def test_actions_nur_von_github_und_mit_sha(self):
        zeilen = re.findall(r"uses: (.+)", self.text)
        self.assertTrue(zeilen)
        for z in zeilen:
            self.assertRegex(z, r"^actions/[a-z-]+(/[a-z]+)?@[0-9a-f]{40} # v\d+\.\d+\.\d+$")

    def test_rechte_je_job(self):
        def rechte(job):
            return re.search(r"\n    permissions:\n((?:      .+\n)+)", job).group(1).split("\n")[:-1]
        self.assertIn("\npermissions: {}\n", self.kopf)
        self.assertEqual(rechte(self.bau), ["      contents: write"])
        self.assertEqual(rechte(self.seite), ["      pages: write", "      id-token: write"])

    def test_ein_lauf_ohne_abbruch(self):
        self.assertIn("cancel-in-progress: false", self.kopf)
        self.assertIn("timeout-minutes: 90", self.bau)
        self.assertIn('NEWS_MAX_MINUTEN: "50"', self.bau)  # 90 lässt Platz für Laden, letzten Aufruf und Commit

    def test_zugangswort_nur_in_den_krypto_schritten(self):
        mit = [s for s in self.schritte if "ZUGANGSWORT" in s]
        self.assertEqual(len(mit), 2)
        self.assertIn("krypto.mjs entschluesseln", mit[0])
        self.assertIn("krypto.mjs verschluesseln", mit[1])
        self.assertNotIn("ZUGANGSWORT", self.kopf + self.seite)
        self.assertNotRegex(self.text, r"set -[a-z]*x|(echo|printf)[^\n]*\$\{?ZUGANGSWORT")

    def test_reihenfolge(self):
        stellen = [self.bau.index(x) for x in (
            "unittest discover", "id: pruefen", "krypto.mjs entschluesseln", "id: ollama", "id: modell",
            "python -m fetcher.main", "krypto.mjs verschluesseln", "git commit",
            "push origin HEAD:refs/heads/main")]
        self.assertEqual(stellen, sorted(stellen))

    def test_nur_die_ki_darf_scheitern(self):
        erlaubt = ("Plattenplatz", "Ollama", "Modelldateien")  # alles nur für das Modell
        for s in self.schritte:
            self.assertEqual("continue-on-error: true" in s, s.startswith(erlaubt), s.split("\n")[0])

    def test_kein_erzwungener_push(self):
        self.assertNotRegex(self.text, r"--force|push[^\n]* -f\b|\+HEAD")

    def test_nichts_lesbares_nach_aussen(self):
        self.assertNotIn("ausgabe/", self.text.replace("fetcher.ausgabe", ""))
        self.assertNotIn("upload-artifact", self.text)
        self.assertNotIn("cat ", self.text)
        self.assertEqual(re.findall(r"\n +path: (.+)", self.bau), ["~/.ollama/models"] * 2)
        self.assertEqual(re.findall(r"\n +path: (.+)", self.seite), ["app"])
        self.assertIn("ausgabe/", (DATEI.parents[2] / ".gitignore").read_text(encoding="utf-8").split())

    def test_zweiter_versuch_beim_veroeffentlichen(self):
        self.assertEqual(self.seite.count("actions/deploy-pages@"), 2)
        self.assertEqual(self.seite.count("steps.pages.outcome == 'failure'"), 2)
        self.assertEqual(self.seite.count("continue-on-error: true"), 1)  # scheitert der zweite, ist der Lauf rot

    def test_veroeffentlicht_neuesten_stand_und_nicht_nach_fehler(self):
        self.assertIn("ref: main", self.seite)
        self.assertIn("needs.ausgabe.result == 'success'", self.seite)
        self.assertNotIn("always()", self.text)


class StartWorkflow(unittest.TestCase):
    def test_startet_nur_news_mit_wenig_rechten(self):
        text = DATEI.with_name("start.yml").read_text(encoding="utf-8")
        self.assertIn("branches: [start]", text)
        self.assertIn("\npermissions: {}\n", text)
        self.assertEqual(re.findall(r"^      (\w+: write)", text, re.M), ["actions: write"])
        self.assertIn("gh workflow run news.yml --ref main", text)
        self.assertNotIn("uses:", text)
        self.assertNotIn("secrets.", text)


if __name__ == "__main__":
    unittest.main()
