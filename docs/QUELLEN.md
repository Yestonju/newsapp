# Nutzungsbedingungen der Quellen

Stand der Prüfung: 16.12.2026. Das ist das Datum, an dem die Seiten gelesen wurden. Einige Seiten tragen ein älteres Datum des Anbieters (zum Beispiel die tagesschau-RSS-Seite: 30.10.2023).

Das ist eine Recherche-Notiz. Es ist keine Rechtsberatung.

## Geprüfte Nutzung

- Private, nicht-kommerzielle Hobby-App ohne Werbung. Zwei Personen nutzen sie.
- Die Inhalte sind verschlüsselt. Nur mit Zugangswort lesbar. Nichts steht lesbar öffentlich.
- Dreimal täglich wird der RSS-Feed gelesen.
- Die App zeigt den Teaser-Text des Feeds unverändert, dazu Quellenname und Link zum Original.
- Ein lokales KI-Modell darf nur drei Dinge. Es ersetzt eine werbliche Überschrift durch eine sachliche. Es übersetzt englische Überschriften ins Deutsche. Es bewertet die Wichtigkeit und erkennt Werbung.
- Quellen mit `"ki": false` haben keine KI-Verarbeitung. Überschrift und Teaser stehen genau wie im Feed. Einfache Wortregeln dürfen ganze Meldungen überspringen.
- Keine Volltexte, keine Bilder, kein KI-Training. Daten bleiben 7 Tage.

## Bewertung

- (a) = Überschrift, Teaser und Link unverändert anzeigen.
- (b) = KI-Verarbeitung der Überschrift (ersetzen, übersetzen, bewerten).
- erlaubt = die Bedingungen erlauben das ausdrücklich, oder die Inhalte sind gesetzlich frei, oder eine offene Lizenz gilt. Eine Klausel "privat ja, Veröffentlichung nein" zählt für (a) als erlaubt, wenn sie gelesen wurde.
- verboten = die Bedingungen oder `robots.txt` verbieten das ausdrücklich.
- unklar = Schweigen, nur allgemeine Urheberrechtshinweise, oder Seite nicht lesbar.
- Schweigen zu KI ist immer "unklar".
- `"ki": true` braucht bei (b) "erlaubt" oder "unklar". Bei (b) "verboten" gilt `"ki": false`.
- Eine Quelle kommt nur in die App, wenn (a) nicht "verboten" ist und kein ausdrückliches Verbot die Nutzung trifft.
- Alle Zitate sind höchstens eine kurze Wendung je Anbieter. Sie stammen von den verlinkten Seiten.

## Zusammenfassung

- 32 Anbieter geprüft. 27 sind in der App (41 Feeds). 5 sind entfernt.
- Von den 27: (a) 19 erlaubt, 8 unklar, 0 verboten.
- Von den 27: (b) 8 erlaubt, 12 unklar, 7 verboten.
- 26 Feeds haben `"ki": true`. 15 Feeds haben `"ki": false`.
- Alle 18 Bereiche haben mindestens eine Quelle mit Meldungen aus den letzten 7 Tagen (Test am 16.12.2026 mit `lade_alle`).
- Meldungen der letzten 7 Tage je Bereich: bildung 17, ernaehrung 3, europa 31, geschichte 2, gesellschaft 62, inland 51, ki 57, kultur 42, medizin 17, psychologie 26, recht 61, sport 31, technik 196, umwelt 21, weltpolitik 86, weltraum 27, wirtschaft 55, wissenschaft 62.
- Dünn besetzt: geschichte (nur The Public Domain Review, 2 Meldungen), ernaehrung (nur EFSA, 3 Meldungen), bildung (nur Der Standard Karriere, das sind Berufsthemen), sport (nur Sportschau).
- Bereiche mit nur einer Quelle: ernaehrung, geschichte, bildung, sport.
- Angebot an den Auftraggeber: geschichte in wissenschaft einordnen, falls zwei Meldungen pro Woche zu wenig sind. bildung könnte in gesellschaft aufgehen. Beides ist nur eine Option. Die Bereiche bleiben, bis du entscheidest.
- Der frühere Hauptstreitpunkt (Veröffentlichung) entfällt. Die App ist privat und verschlüsselt.

## Tabelle 1: Anbieter, die bleiben (16, geprüft in Task 2 und neu bewertet)

Datum der Prüfung bei allen: 16.12.2026. Die Klauseln für ARD, LTO, MIT Technology Review, ESA, Raumfahrer.net, klimareporter, heise und Carbon Brief wurden am 16.12.2026 erneut gelesen.

| Anbieter (Feeds in der App) | Bedingungen gelesen | robots.txt | (a) | (b) | ki | Begründung |
|---|---|---|---|---|---|---|
| Deutsches Ärzteblatt (medizin) | [RSS-Seite](https://www.aerzteblatt.de/rss-feed), [Impressum](https://www.aerzteblatt.de/impressum), [AGB Verlag](https://www.aerzteverlag.de/agb) | [robots](https://www.aerzteblatt.de/robots.txt): Feed nicht gesperrt. Vorbehalt für kommerzielles Text- und Data-Mining (§ 44b UrhG). | unklar | unklar | true | RSS-Seite nennt keine Bedingungen. AGB gelten nur für Käufe. Kommentar in robots.txt: "without the express permission of aerzteblatt.de is strictly prohibited" (automatischer Zugriff). |
| BMJ (medizin) | Seite nicht abrufbar: `https://www.bmj.com/company/legal-and-terms/` (HTTP 403) | Seite nicht abrufbar: `https://www.bmj.com/robots.txt` (HTTP 403) | unklar | unklar | true | Bedingungen und robots.txt nicht lesbar. Der Feed lieferte 0 Meldungen. Keine Sperre umgangen. |
| PsyPost (psychologie) | [Terms](https://www.psypost.org/terms-and-conditions/) (Seite lädt, aber ohne Text), [Disclaimer](https://www.psypost.org/disclaimer/), [Datenschutz](https://www.psypost.org/privacy-policy/) | [robots](https://www.psypost.org/robots.txt): Feed nicht gesperrt. Kein KI-Vorbehalt. | unklar | unklar | true | Terms-Seite hat keinen Inhalt. Disclaimer und Datenschutz regeln keine Weiterverwendung. |
| ORF: science.ORF.at, ORF Österreich (wissenschaft, inland) | [Open News](https://rss.orf.at/), [Impressum](https://orf.at/stories/impressum/) | `rss.orf.at` hat keine robots.txt (404). [orf.at](https://www.orf.at/robots.txt) sperrt nur benannte KI-Crawler, nicht den Feed. | erlaubt | unklar | true | Feeds stehen "allen Internet-Nutzern für nicht-kommerzielle Zwecke kostenlos zur Verfügung". Zu KI steht nichts da. |
| Spektrum (wissenschaft) | Seite nicht abrufbar: `https://www.spektrum.de/impressum` (HTTP 403) | Seite nicht abrufbar: `https://www.spektrum.de/robots.txt` (HTTP 403) | unklar | unklar | true | Bedingungen und robots.txt gesperrt. Feed selbst lädt mit der App. Keine Sperre umgangen. |
| scinexx (wissenschaft) | [Impressum](https://www.scinexx.de/impressum/), [Datenschutz](https://www.scinexx.de/datenschutz/) | [robots](https://www.scinexx.de/robots.txt): Feed nicht gesperrt. | unklar | unklar | true | Keine Nutzungsbedingungen gefunden. |
| ARD: tagesschau Ausland, Europa, Wirtschaft, Klima, Kultur; Sportschau (weltpolitik, europa, wirtschaft, umwelt, kultur, sport) | [RSS-Feeds tagesschau](https://www.tagesschau.de/infoservices/rssfeeds), [Impressum Sportschau](https://www.sportschau.de/impressum) | [tagesschau](https://www.tagesschau.de/robots.txt), [sportschau](https://www.sportschau.de/robots.txt): Feeds nicht gesperrt. Vorbehalt § 44b UrhG gegen KI-Training. Ausnahme für Abruf zu RAG oder Grounding mit Quellenangabe. | erlaubt (tagesschau), unklar (Sportschau) | unklar | true | tagesschau-RSS-Seite: "nur für den privaten, nicht-kommerziellen Gebrauch gestattet". Die Sportschau-RSS-Seite enthält diesen Satz nicht. Zu Überschriften-Umformung steht nichts da. |
| heise (technik) | [Impressum](https://www.heise.de/impressum.html) | [robots](https://www.heise.de/robots.txt): Feed nicht gesperrt. Vorbehalt für Text- und Data-Mining. | unklar | unklar | true | "Jegliche Vervielfältigung oder Weiterverbreitung in jedem Medium" braucht Zustimmung. Der Text-Mining-Vorbehalt gilt nur für kommerzielles Mining. Keine RSS-Bedingungen gefunden. |
| Golem (technik) | [Impressum](https://www.golem.de/sonstiges/impressum.html), [AGB Konto](https://account.golem.de/agb) | [www](https://www.golem.de/robots.txt) mit Vorbehalt für kommerzielles Text- und Data-Mining und Verbot automatischer Zugriffe ohne Erlaubnis. `rss.golem.de` hat keine robots.txt (404). | erlaubt | unklar | false | "Die Verbreitung unserer Artikellinks über News-Aggregatoren und Soziale Netzwerke ist gestattet". Kein Teil darf ohne Genehmigung "verarbeitet" werden. Deshalb ohne KI. |
| MIT Technology Review (ki) | [Terms of Service](https://www.technologyreview.com/terms-of-service/) | [robots](https://www.technologyreview.com/robots.txt): Feed nicht gesperrt. KI-Trainings-Crawler gesperrt. | erlaubt | unklar | true | Gilt für registrierte Nutzer und RSS. Ausnahme vom Kopier- und Ableitungsverbot: "keep and share information for your own non-commercial purposes". KI-Klausel zielt auf Entwicklung und Training. |
| NASA (weltraum) | [Media Usage Guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/) | [robots](https://www.nasa.gov/robots.txt): alles erlaubt. | erlaubt | erlaubt | true | Inhalte "generally are not subject to copyright in the United States". Quelle nennen. Material Dritter ist gekennzeichnet und nicht frei. |
| Raumfahrer.net (weltraum) | [Nutzungsbestimmungen](https://www.raumfahrer.net/nutzungs-urheber-und-datenschutzbestimmungen/) | [robots](https://www.raumfahrer.net/robots.txt): Feed nicht gesperrt. | unklar | verboten | false | Zustimmung nötig für "Vervielfältigung, Bearbeitung, Übersetzung und Einspeicherung". Umformulieren oder Übersetzen einer Überschrift ist Bearbeitung. Deshalb ohne KI. |
| ESA (weltraum) | [Terms and conditions](https://www.esa.int/terms-and-conditions) | [robots](https://www.esa.int/robots.txt): alles erlaubt. | erlaubt | verboten | false | Copyright-Abschnitt: Kopieren "for users' personal non-commercial use". Ausgeschlossen: Weiterverbreiten und "compile or create derivative works". Das Wort "compile" ist ein Risiko, siehe Offene Punkte. Deshalb ohne KI. |
| klimareporter (umwelt) | [Impressum](https://www.klimareporter.de/impressum) | [robots](https://www.klimareporter.de/robots.txt): Feed nicht gesperrt. KI-Trainings-Crawler gesperrt. | unklar | unklar | true | Nutzung braucht vorherige schriftliche Zustimmung. "Eine Genehmigung wird nicht kommerziellen Projekten im Normalfall gegen Quellenangabe jedoch gern erteilt". |
| Carbon Brief (umwelt) | [About (Lizenzhinweis)](https://www.carbonbrief.org/about) | [robots](https://www.carbonbrief.org/robots.txt): Feed nicht gesperrt, Crawl-Delay 10. | erlaubt | verboten | false | Lizenz CC BY-NC-ND 4.0: "reproduce unadapted material in full for non-commercial use". Quelle und Link nennen. Jede Änderung der Überschrift wäre eine Bearbeitung. Deshalb ohne KI. |
| LTO (recht) | [Nutzungsbedingungen](https://www.lto.de/rechtliches/nutzungsbedingungen) | [robots](https://www.lto.de/robots.txt): `Content-Signal: search=yes, ai-input=yes, ai-train=no`. Feed nicht gesperrt. | erlaubt | verboten | false | Inhalte "für ausschließlich eigene, nicht kommerzielle Zwecke des Nutzers", nicht "bearbeitet oder verändert". Öffentlicher Gebrauch braucht Zustimmung. Die App ist privat. Deshalb ohne KI. |

## Tabelle 2: Neue Anbieter und zurückgeholte Anbieter (11)

Datum der Prüfung bei allen: 16.12.2026. Alle Feeds luden mit `lade_alle`. Zahlen: Meldungen der letzten 7 Tage.

| Anbieter (Feed, Bereich, Meldungen 7 Tage) | Bedingungen gelesen | robots.txt | (a) | (b) | ki | Begründung und Pflichten |
|---|---|---|---|---|---|---|
| PLOS (PLOS Medicine: medizin, 7; PLOS Mental Health: psychologie, 6) | [Licenses and Copyright](https://journals.plos.org/plosone/s/licenses-and-copyright) | [robots](https://journals.plos.org/robots.txt): nur `*/search`, Metriken und Nutzerseiten gesperrt. Crawl-Delay 30. | erlaubt | erlaubt | true | PLOS wendet CC BY 4.0 an, "free and unrestricted use". Quelle nennen, Änderungen angeben. Der Feed zeigt Studien-Titel, keine Nachrichten. |
| Global Voices (gesellschaft, 12) | [Republishing Guidelines](https://globalvoices.org/about/global-voices-attribution-policy/) | [robots](https://globalvoices.org/robots.txt): Feed nicht gesperrt. Crawl-Delay 10. | erlaubt | erlaubt | true | CC BY (Attribution-Only): "Adapt — remix, transform, and build upon the material for any purpose". Quelle nennen, Lizenz verlinken, Änderungen angeben (Übersetzung). |
| Our World in Data (gesellschaft, 1) | [Startseite mit Lizenzzeile](https://ourworldindata.org/), [FAQ](https://ourworldindata.org/faqs) | [robots](https://ourworldindata.org/robots.txt): nur Sitemap, nichts gesperrt. | erlaubt | erlaubt | true | Fußzeile: "Our charts, articles, and data are licensed under CC BY". Quelle nennen. Nur wenige Meldungen pro Woche. |
| EFSA (ernaehrung, 3) | [Legal notice](https://www.efsa.europa.eu/en/legal-notice) | [robots](https://www.efsa.europa.eu/robots.txt): `*` sperrt nur `/news?`-Suchseiten, nicht den Feed. | erlaubt | unklar | true | "Re-use is authorised, provided that EFSA is acknowledged as the source". Einzelne Dokumente können Sonderbedingungen haben. Der Feed enthält auch Podcast-Folgen. |
| The Public Domain Review (geschichte, 2) | [Reusing material](https://publicdomainreview.org/reusing-material/) | `publicdomainreview.org/robots.txt` gibt 404, also keine Sperre. | erlaubt | erlaubt | true | Texte meist CC BY-SA ("Creative Commons Attribution-ShareAlike"). Manche Essays haben strengere Bedingungen, am Ende des Essays. Autor und Quelle nennen. Share-Alike: eine Bearbeitung müsste unter gleicher Lizenz stehen. |
| EU-Kommission, Presseraum (europa, 10) | [Legal notice](https://commission.europa.eu/legal-notice_en) | [robots ec.europa.eu](https://ec.europa.eu/robots.txt): Feed-Pfad nicht gesperrt. | erlaubt | erlaubt | true | "reuse is allowed, provided appropriate credit is given and changes are indicated". CC BY 4.0. Die Seite gilt für commission.europa.eu. Der Presseraum läuft unter ec.europa.eu, siehe Offene Punkte. |
| EZB (wirtschaft, 4) | [Disclaimer & copyright](https://www.ecb.europa.eu/services/disclaimer/html/index.en.html) | [robots](https://www.ecb.europa.eu/robots.txt): Feed nicht gesperrt. | erlaubt | erlaubt | true | "users of this website may make free use of the information". EZB als Quelle nennen. Eine Änderung muss ausdrücklich genannt werden. Ausnahme: Arbeitspapiere mit Autorennamen. |
| Verfassungsblog (recht, 16) | Beitragsseite, zum Beispiel [dieser Beitrag](https://verfassungsblog.de/independence-is-not-apolitical/) | [robots](https://verfassungsblog.de/robots.txt): leere Datei, nichts gesperrt. | erlaubt | erlaubt | true | Jeder Beitrag trägt "LICENSED UNDER CC BY-SA 4.0". Autor nennen. Share-Alike bei Bearbeitung. Der Feed ist Englisch und Deutsch gemischt. In der Datei steht `en`. |
| Der Standard (inland, wirtschaft, gesellschaft, recht, bildung, kultur, weltpolitik, ki; Meldungen 7 Tage: 31, 32, 32, 15, 17, 35, 35, 51) | [AGB, Abschnitt I bis VI](https://about.derstandard.at/agb/) | [robots](https://www.derstandard.at/robots.txt): `*` sperrt nur `/profil/`. Benannte KI-Crawler gesperrt. | erlaubt | verboten | false | "Die weitere Verbreitung der Inhalte ist ausschließlich im Rahmen eines privaten Gebrauchs erlaubt". Abschnitt VI verbietet ohne Lizenz KI, Grounding und Zusammenfassungen. Automatische Zugriffe sind nach robots.txt zulässig, und die gestattet den Feed. Kein Verbot für Speichern oder Datenbanken gefunden. Der Vorbehalt zum Text-Mining gilt für kommerzielles Mining. Nur ohne KI. |
| The Conversation (wissenschaft, 15) | [Republishing guidelines](https://theconversation.com/republishing-guidelines) | [robots](https://theconversation.com/robots.txt): Feed-Pfad nicht gesperrt. | erlaubt | verboten | false | Lizenz Attribution/No derivatives: "You can't edit our material". Auszüge mit Link sind erlaubt. Autor und Quelle nennen. Überschrift und Teaser unverändert, keine Übersetzung. |
| ProPublica (gesellschaft, 17) | [Steal our stories](https://www.propublica.org/steal-our-stories/) | [robots](https://www.propublica.org/robots.txt): nichts gesperrt. | erlaubt | verboten | false | Artikel frei unter Creative-Commons-Lizenz, aber: "You can't edit our material". Der Name der Lizenz steht nicht auf der Seite und wurde nicht geprüft. Pflichten beim Nachdruck ganzer Artikel (Links, Zählpixel) gelten nicht für Überschrift und Link. Überschrift und Teaser unverändert. Der Teaser ist meist nur ein Standardsatz. |

## Tabelle 3: Anbieter, die nicht in der App sind (5)

| Anbieter | Bedingungen gelesen | robots.txt | (a) | (b) | Begründung |
|---|---|---|---|---|---|
| ScienceDaily (Health, Psychology, Nutrition, Archaeology) | [Terms](https://www.sciencedaily.com/terms.htm), [RSS-Seite](https://www.sciencedaily.com/newsfeeds.htm) | [robots](https://www.sciencedaily.com/robots.txt): nur `/test/` gesperrt. | verboten | verboten | "you may not edit or modify the text". Feed-Daten dürfen nicht kopiert, gespeichert oder in eine Datenbank übernommen werden. Die App speichert 7 Tage. |
| BBC (World) | [Can I use BBC content?](https://www.bbc.co.uk/usingthebbc/terms/can-i-use-bbc-content/), [Business-Seite](https://www.bbc.co.uk/usingthebbc/terms/can-i-use-bbc-content-for-my-business/) | [robots](https://feeds.bbci.co.uk/robots.txt): Feeds nicht gesperrt. | verboten | unklar | "You're not allowed to pluck metadata from our content or RSS feeds". Gilt auch für `"ki": false`. |
| The Decoder (ki) | [Impressum](https://the-decoder.de/impressum/) | [robots](https://the-decoder.de/robots.txt): `User-agent: *` mit `Disallow: */feed/`. | verboten | unklar | robots.txt sperrt den Feed-Pfad für alle Abrufer. |
| ZEIT (Gesellschaft, Campus) | Seite nicht abrufbar: `https://www.zeit.de/` (HTTP 403) | [robots newsfeed.zeit.de](https://newsfeed.zeit.de/robots.txt): `User-agent: *` mit `Disallow: /`. Zusätzlich Vorbehalt § 44b UrhG. | verboten | unklar | robots.txt sperrt den Feed-Host für unbenannte Abrufer. |
| Guardian (Education, Archaeology) | [Terms of service](https://www.theguardian.com/help/terms-of-service), [RSS-Hilfe](https://www.theguardian.com/help/feeds) | [robots](https://www.theguardian.com/robots.txt): `*` erlaubt, Hinweis: andere Nutzungen "are not permitted". | verboten | verboten | Neu gelesen für `"ki": false`. Die RSS-Hilfe erlaubt nur "personal, non-commercial purposes". Die Terms verbieten jeden "robot", "bot", "scraper" oder "crawler" und: "you are not allowed to create a database in electronic or paper form". Die App ist ein automatischer Abruf mit Speicherung. Das ist ausdrücklich verboten. Bleibt draußen. |

## Geprüfte Kandidaten, nicht übernommen

| Kandidat | Feed lädt | Ergebnis |
|---|---|---|
| netzpolitik.org | ja | [robots](https://netzpolitik.org/robots.txt): `Disallow: */feed/` für alle. (a) verboten. Lizenz nicht geprüft. |
| Europäisches Parlament, Presse | ja (20) | Rechtsseite gab zweimal HTTP 403 ([legal-notice](https://www.europarl.europa.eu/legal-notice/de)). Seite nicht abrufbar, also unklar. Nichts umgangen. |
| APA-OTS | ja | [APA Impressum/Copyright](https://apa.at/about/impressum/): nur "persönlichen Information und dem privaten Gebrauch", Aufnahme in Datenbanken und Text-Mining untersagt. Dazu Pressemitteilungen (PR). |
| AlgorithmWatch | ja | [robots](https://algorithmwatch.org/robots.txt): `Disallow: /de/feed/`. (a) verboten. |
| Correctiv | ja | Keine Lizenzangabe auf den gelesenen Seiten gefunden. Unklar. |
| PLOS Biology, PLOS One, eLife | ja | Lizenz CC BY gelesen ([eLife Terms](https://elifesciences.org/terms): "free to use, reproduce and distribute"). Feeds sind rohe Studien-Titel. wissenschaft hat schon 4 Quellen. Nicht übernommen. |
| Eurostat | ja | Der Feed listet Datensatz-Aktualisierungen ("Updated code list"), keine Nachrichten. Nicht übernommen. |
| Library of Congress Blog | ja | [Rechtsseite](https://www.loc.gov/legal/) regelt nur Sammlungen. Keine Aussage zum Blog-Text. Unklar. |
| Rathauskorrespondenz Wien | ja | `robots.txt` gab HTTP 403. Seite nicht abrufbar, also unklar. |
| Bundesregierung | ja | Impressum hat keine Nutzungsregel. Unklar. |
| CDC, NIH, NIMH | nein / Seiten 403 | CDC-Seiten und NIH-Feed gaben 403. Nichts umgangen. |
| UNESCO, OECD | nein | Feed gab 403. Nichts umgangen. |
| BfR, Bundesverfassungsgericht | nein | BfR gab 503, Gericht brach die Verbindung ab. Nicht geprüft. |
| Wikinews, CERN, FAO, Max Planck, TU Wien, SWP, openDemocracy, Statistik Austria, Parlamentskorrespondenz, NARA, NIDDK | nein | Geratene Feed-Adresse gab 404. Nicht geprüft. Ob andere Adressen existieren, ist offen. |
| ESO, Smithsonian Magazine | ja | Bedingungen nicht gelesen. Bereiche haben schon Quellen. |

## Offene Punkte für den Auftraggeber

1. BMJ und Spektrum: Bedingungen sind gesperrt (403). Im Browser lesen oder entfernen? BMJ-Feed lieferte 0 Meldungen.
2. ESA: Die Bedingungen schließen "compile" aus. Eine Zeile pro Meldung in einer Liste ist vielleicht ein "Zusammenstellen". Behalten oder entfernen?
3. EU-Kommission Presseraum: Die gelesene Rechtsseite gilt für commission.europa.eu. Der Presseraum ist eine andere Adresse. Der Beschluss der Kommission zur Weiterverwendung gilt für Dokumente der Kommission. Reicht das?
4. ProPublica: Der Name der Lizenz steht nicht auf der gelesenen Seite. Ist "ki": false mit Überschrift und Link genug?
5. Der Standard: Reicht die Klausel für private Nutzung zusammen mit robots.txt als Erlaubnis für den Feed?
6. Golem, klimareporter, Raumfahrer.net: Soll um Erlaubnis gebeten werden?
7. geschichte, ernaehrung, bildung: wenige Meldungen oder nur Randthemen. Siehe Zusammenfassung.
