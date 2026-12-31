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
- Volltexte nur, wenn die Quelle sie im Feed mitliefert oder frei lizenziert (Feld `volltext`, siehe unten). Keine Bilder, kein KI-Training. Die App zeigt Ausgaben der letzten 7 Tage. Ältere Ausgaben werden aus der App gelöscht.
- Die 7 Tage gelten nur für die App. Die Ausgaben werden verschlüsselt in das öffentliche Git-Repository geschrieben. Alte Ausgaben bleiben dort im Git-Verlauf, weiterhin verschlüsselt. Wer das Zugangswort kennt, kann sie auch später noch lesen.

## Bewertung

- (a) = Überschrift, Teaser und Link unverändert anzeigen.
- (b) = KI-Verarbeitung der Überschrift (ersetzen, übersetzen, bewerten).
- erlaubt = die Bedingungen erlauben das ausdrücklich, oder die Inhalte sind gesetzlich frei, oder eine offene Lizenz gilt. Eine Klausel "privat ja, Veröffentlichung nein" zählt für (a) als erlaubt, wenn sie gelesen wurde.
- verboten = die Bedingungen oder `robots.txt` verbieten das ausdrücklich.
- unklar = Schweigen, nur allgemeine Urheberrechtshinweise, oder Seite nicht lesbar.
- Schweigen zu KI ist immer "unklar".
- `"ki": true` braucht bei (b) "erlaubt" oder "unklar". Bei (b) "verboten" gilt `"ki": false`. Das "unklar" gilt nur für Quellen aus Tabelle 1. Neue Quellen bekommen `"ki": true` nur, wenn (b) "erlaubt" ist.
- Eine Quelle kommt nur in die App, wenn (a) nicht "verboten" ist und kein ausdrückliches Verbot die Nutzung trifft.
- Alle Zitate sind höchstens eine kurze Wendung je Anbieter. Sie stammen von den verlinkten Seiten.

## Zusammenfassung

- 34 Anbieter geprüft. 26 sind in der App (41 Feeds). 8 sind entfernt.
- Von den 26: (a) 17 erlaubt, 9 unklar, 0 verboten.
- Von den 26: (b) 6 erlaubt, 14 unklar, 6 verboten.
- 22 Feeds haben `"ki": true`. 19 Feeds haben `"ki": false`. Neue Quellen bekommen nur dann `true`, wenn (b) "erlaubt" ist.
- 8 Feeds (alle von Der Standard) haben zusätzlich `"max_anteil": 0.33`.
- Die Datei hat 17 Bereiche mit eigenem Feed. Der Bereich **ki hat absichtlich keinen eigenen Feed**. Das Programm sortiert Meldungen aus den technik-Quellen (heise, Golem, Der Standard Web) in ki ein, wenn der Titel von KI handelt. ki ist also nicht leer, sondern abgeleitet. Er darf nicht als leerer Bereich gezählt werden.
- Alle anderen 17 Bereiche haben mindestens eine Quelle mit Meldungen aus den letzten 7 Tagen (Test am 16.12.2026 mit `lade_alle`).
- Meldungen der letzten 7 Tage je Bereich: bildung 67, ernaehrung 3, europa 31, geschichte 2, gesellschaft 45, inland 50, kultur 42, medizin 17, psychologie 26, recht 60, sport 32, technik 247, umwelt 21, weltpolitik 86, weltraum 27, wirtschaft 55, wissenschaft 62. ki: aus technik abgeleitet.
- Dünn besetzt: geschichte (nur The Public Domain Review, 2 Meldungen), ernaehrung (nur EFSA, 3 Meldungen), sport (nur Sportschau).
- Bereiche mit nur einer Quelle: ernaehrung, geschichte, sport.
- heise hat keinen eigenen KI-Feed (geprüft: nur der Gesamtfeed und Rubrik-Feeds wie IT und Netzpolitik).
- Angebot an den Auftraggeber: geschichte in wissenschaft einordnen, falls zwei Meldungen pro Woche zu wenig sind. ernaehrung in medizin. Beides ist nur eine Option. Die Bereiche bleiben, bis du entscheidest.
- Ob die Liste stimmt, prüft ein Skript gegen `fetcher/sources.json` (Anzahl Feeds, Bereiche, ki-Werte, max_anteil).

## Felder in `fetcher/sources.json`

- `ki`: true oder false. Siehe Abschnitt "Geprüfte Nutzung".
- `lizenz` und `lizenz_url`: Name und Adresse der Lizenz oder der Regel, nach der die Quelle genannt werden muss. Beide Felder stehen immer zusammen. Die App zeigt sie bei der Meldung. Der Autor kommt aus dem Feed. Nennt der Feed keinen Autor, bleibt das Feld leer. Am 16.12.2026 auf den Seiten der Anbieter geprüft: PLOS CC BY 4.0, Global Voices CC BY 3.0, Verfassungsblog CC BY-SA 4.0, The Conversation CC BY-ND 4.0, Carbon Brief CC BY-NC-ND 4.0, Our World in Data CC BY 4.0, The Public Domain Review meist CC BY-SA 4.0, EU-Kommission CC BY 4.0. NASA, EZB, EFSA und Deutscher Bildungsserver haben keine CC-Lizenz. Dort steht die Regel der verlinkten Rechtsseite.
- `sprache_pruefen`: nur bei Verfassungsblog, Wert true. Das Programm erkennt dann die Sprache jeder Meldung an häufigen Wörtern in Titel und Text. Bei der EU-Kommission steht die Sprache jeder Meldung in der Adresse.
- `nur_von`: Anfang der Adresse. Meldungen mit anderer Adresse entfallen (MDR-Feeds enthalten Newsletter und fremde Themen).
- `hoechstens`: nur so viele der neuesten Meldungen des Feeds.
- `pause`: Sekunden zwischen zwei Artikelseiten, wenn `robots.txt` das verlangt.
- `max_anteil`: nur bei Der Standard, Wert 0.33. Der Verlag erlaubt höchstens ein Drittel des Gesamtinhalts einer Seite. Das Programm muss das für die Startseite und für die ganze Ausgabe einhalten (eigene Aufgabe). Bei Der Standard müssen Links direkt auf den Artikel führen, ohne Umleitung. Der Quellenname "derStandard.at" muss sichtbar sein.

## Tabelle 1: Anbieter, die bleiben (15, geprüft in Task 2 und neu bewertet)

Datum der Prüfung bei allen: 16.12.2026. Die Klauseln für ARD, LTO, ESA, Raumfahrer.net, klimareporter, heise und Carbon Brief wurden am 16.12.2026 erneut gelesen.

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
| NASA (weltraum) | [Media Usage Guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/) | [robots](https://www.nasa.gov/robots.txt): alles erlaubt. | erlaubt | erlaubt | true | Inhalte "generally are not subject to copyright in the United States". Quelle nennen. Material Dritter ist gekennzeichnet und nicht frei. |
| Raumfahrer.net (weltraum) | [Nutzungsbestimmungen](https://www.raumfahrer.net/nutzungs-urheber-und-datenschutzbestimmungen/) | [robots](https://www.raumfahrer.net/robots.txt): Feed nicht gesperrt. | unklar | verboten | false | Zustimmung nötig für "Vervielfältigung, Bearbeitung, Übersetzung und Einspeicherung". Umformulieren oder Übersetzen einer Überschrift ist Bearbeitung. Deshalb ohne KI. |
| ESA (weltraum) | [Terms and conditions](https://www.esa.int/terms-and-conditions) | [robots](https://www.esa.int/robots.txt): alles erlaubt. | unklar | verboten | false | Copyright-Abschnitt erlaubt Kopieren "for users' personal non-commercial use". Er schließt aber das Weiterverbreiten und "compile or create derivative works" aus. Eine Liste aus Titeln ist vielleicht ein Zusammenstellen. Deshalb (a) unklar und ohne KI. |
| klimareporter (umwelt) | [Impressum](https://www.klimareporter.de/impressum) | [robots](https://www.klimareporter.de/robots.txt): Feed nicht gesperrt. KI-Trainings-Crawler gesperrt. | unklar | unklar | true | Nutzung braucht vorherige schriftliche Zustimmung. "Eine Genehmigung wird nicht kommerziellen Projekten im Normalfall gegen Quellenangabe jedoch gern erteilt". |
| Carbon Brief (umwelt) | [About (Lizenzhinweis)](https://www.carbonbrief.org/about) | [robots](https://www.carbonbrief.org/robots.txt): Feed nicht gesperrt, Crawl-Delay 10. | erlaubt | verboten | false | Lizenz CC BY-NC-ND 4.0: "reproduce unadapted material in full for non-commercial use". Quelle und Link nennen. Jede Änderung der Überschrift wäre eine Bearbeitung. Deshalb ohne KI. |
| LTO (recht) | [Nutzungsbedingungen](https://www.lto.de/rechtliches/nutzungsbedingungen) | [robots](https://www.lto.de/robots.txt): `Content-Signal: search=yes, ai-input=yes, ai-train=no`. Feed nicht gesperrt. | erlaubt | verboten | false | Inhalte "für ausschließlich eigene, nicht kommerzielle Zwecke des Nutzers", nicht "bearbeitet oder verändert". Öffentlicher Gebrauch braucht Zustimmung. Die App ist privat. Deshalb ohne KI. |

## Tabelle 2: Neue Anbieter und zurückgeholte Anbieter (11)

Datum der Prüfung bei allen: 16.12.2026. Alle Feeds luden mit `lade_alle`. Zahlen: Meldungen der letzten 7 Tage.

| Anbieter (Feed, Bereich, Meldungen 7 Tage) | Bedingungen gelesen | robots.txt | (a) | (b) | ki | Begründung und Pflichten |
|---|---|---|---|---|---|---|
| PLOS (PLOS Medicine: medizin, 7; PLOS Mental Health: psychologie, 6) | [Licenses and Copyright](https://journals.plos.org/plosone/s/licenses-and-copyright) | [robots](https://journals.plos.org/robots.txt): nur `*/search`, Metriken und Nutzerseiten gesperrt. Crawl-Delay 30. | erlaubt | erlaubt | true | PLOS wendet CC BY 4.0 an, "free and unrestricted use". Quelle nennen, Änderungen angeben. Der Feed zeigt Studien-Titel, keine Nachrichten. |
| Global Voices (gesellschaft, 12) | [Republishing Guidelines](https://globalvoices.org/about/global-voices-attribution-policy/) | [robots](https://globalvoices.org/robots.txt): Feed nicht gesperrt. Crawl-Delay 10. | erlaubt | erlaubt | true | CC BY 3.0 (Attribution-Only): "Adapt — remix, transform, and build upon the material for any purpose". Quelle nennen, Lizenz verlinken, Änderungen angeben (Übersetzung). |
| Our World in Data (gesellschaft, 1) | [Startseite mit Lizenzzeile](https://ourworldindata.org/), [FAQ](https://ourworldindata.org/faqs) | [robots](https://ourworldindata.org/robots.txt): nur Sitemap, nichts gesperrt. | erlaubt | unklar | false | Fußzeile: "Our charts, articles, and data are licensed under CC BY". FAQ zum Nachdruck von Texten: "You must not edit the material, except to reflect relative changes in time". Änderungen brauchen Zustimmung. Deshalb ohne KI. Quelle nennen. Nur wenige Meldungen pro Woche. |
| EFSA (ernaehrung, 3) | [Legal notice](https://www.efsa.europa.eu/en/legal-notice) | [robots](https://www.efsa.europa.eu/robots.txt): `*` sperrt nur `/news?`-Suchseiten, nicht den Feed (`/en/press/rss`). | erlaubt | unklar | false | "Re-use is authorised, provided that EFSA is acknowledged as the source". Zu Änderungen steht nichts da, deshalb (b) unklar und ohne KI. Einzelne Dokumente können Sonderbedingungen haben. Der Feed enthält auch Podcast-Folgen. |
| The Public Domain Review (geschichte, 2) | [Reusing material](https://publicdomainreview.org/reusing-material/) | `publicdomainreview.org/robots.txt` gibt 404, also keine Sperre. | erlaubt | unklar | false | Collections, Curator's Choice und Conjectures stehen unter "Creative Commons Attribution-ShareAlike 4.0". Die meisten Essays auch, "some" haben strengere Bedingungen, die am Ende des Essays stehen. Der vorgeschlagene Quellenhinweis nennt dagegen Version 3.0. Weil der Feed die Ausnahmen nicht zeigt, ist (b) unklar und es gibt keine KI. Share-Alike gilt nur für Bearbeitungen. |
| EU-Kommission, Presseraum (europa, 10) | [Legal notice](https://commission.europa.eu/legal-notice_en), [Europa-Web-Leitfaden zu Copyright](https://commission.europa.eu/resources/europa-web-guide/design-content-and-development/privacy-security-and-legal-notices/legal-notice-and-copyright_en) | [robots ec.europa.eu](https://ec.europa.eu/robots.txt): Feed-Pfad nicht gesperrt. Der Feed trägt nur "Copyright European Commission DG COMM". | erlaubt | erlaubt | true | Der Beschluss der Kommission über die Weiterverwendung gilt laut Leitfaden für "public documents produced by the Commission". Als offene Lizenz gilt CC BY 4.0: "reuse is allowed, provided appropriate credit is given and changes are indicated". Eine eigene Rechtsseite des Presseraums wurde nicht gefunden (die Seite ist ein Skript). Pressemitteilungen sind Dokumente der Kommission, die Einordnung ist aber eine Schlussfolgerung. Siehe Offene Punkte. |
| EZB (wirtschaft, 4) | [Disclaimer & copyright](https://www.ecb.europa.eu/services/disclaimer/html/index.en.html) | [robots](https://www.ecb.europa.eu/robots.txt): Feed nicht gesperrt. | erlaubt | erlaubt | true | "users of this website may make free use of the information". EZB als Quelle nennen. Eine Änderung muss ausdrücklich genannt werden. Ausnahme: Arbeitspapiere mit Autorennamen. |
| Verfassungsblog (recht, 16) | Beitragsseite, zum Beispiel [dieser Beitrag](https://verfassungsblog.de/independence-is-not-apolitical/) | [robots](https://verfassungsblog.de/robots.txt): leere Datei, nichts gesperrt. | erlaubt | erlaubt | true | Jeder Beitrag trägt "LICENSED UNDER CC BY-SA 4.0". Autor nennen. Share-Alike bei Bearbeitung. Der Feed ist Englisch und Deutsch gemischt. In der Datei steht `en` und `sprache_pruefen`. |
| Der Standard (inland, wirtschaft, gesellschaft, recht, bildung, kultur, weltpolitik, technik; Meldungen 7 Tage: 31, 32, 32, 15, 17, 35, 35, 51) | [AGB, Abschnitt I bis VI](https://about.derstandard.at/agb/), [Nutzung von Inhalten](https://about.derstandard.at/nutzungsbedingungen/) | [robots](https://www.derstandard.at/robots.txt): `*` sperrt nur `/profil/`. Das gestattet nichts ausdrücklich. Benannte KI-Crawler gesperrt. | erlaubt | verboten | false | AGB VI: Crawler und Bots sind "nur zulässig, soweit der Verlag sie in der robots.txt ausdrücklich gestattet oder schriftlich bewilligt hat". Die robots.txt gestattet nichts ausdrücklich. Es gibt aber eine Verlagsseite, die die Feeds anbietet: "Alle Elemente, die in unseren RSS-Feeds verwendet werden, dürfen Sie auch in Ihren Verweisen" (Überschrift, Untertitel, Datum). Bedingungen dort: Link direkt auf den Artikel (keine Umleitung), Quelle nennen ("Artikel von derStandard.at"), Texte unverändert, Inhalte des Standard höchstens ein Drittel einer Seite (Feld `max_anteil` = 0.33), keine Seite, die vor allem Werbung verkauft. AGB VI verbietet ohne Lizenz KI, Grounding und Zusammenfassungen. Nur ohne KI. Die Seite spricht von Verweisen auf Websites. Der automatische Abruf durch eine App wird nicht genannt. Siehe Offene Punkte. |
| The Conversation (wissenschaft, 15) | [Republishing guidelines](https://theconversation.com/republishing-guidelines) | [robots](https://theconversation.com/robots.txt): Feed-Pfad nicht gesperrt. | erlaubt | verboten | false | Lizenz Attribution/No derivatives: "You can't edit our material" (Ausnahme: Zeit, Ort, Stil). Auszüge mit Link sind erlaubt. Dazu: "You can't systematically republish all of our articles". Die App zeigt nur Überschrift, Teaser und Link von höchstens 15 Meldungen pro Woche und keine Artikel. Das ist ein Restrisiko. Übersetzung braucht Zustimmung des Autors, also keine KI. Autor und Quelle nennen. |
| Deutscher Bildungsserver (bildung: Neuigkeiten 9, Ressourcen 41) | [Copyright](https://www.bildungsserver.de/copyright/copyright-485-de.html), [RSS-Newsfeeds](https://www.bildungsserver.de/ueber-uns/rss-newsfeeds-3648-de.html) | [robots](https://www.bildungsserver.de/robots.txt): `*` sperrt viele Pfade, aber nicht `/rss.xml` und `/rss_neuigkeiten.xml`. | erlaubt | unklar | false | Verbreitung "in Teilen" ist "erwünscht", wenn Quelle und URL genannt werden. Kommerzielle Verbreitung und kommerzielle Nutzung der Datenbanken sind ohne Genehmigung untersagt. Die RSS-Seite bietet die Feeds an. Zu Änderungen steht nichts da. Der Feed Ressourcen listet neue Online-Angebote, die Meldungen sind Kurzberichte und Hinweise. |

## Tabelle 3: Anbieter, die nicht in der App sind (8)

| Anbieter | Bedingungen gelesen | robots.txt | (a) | (b) | Begründung |
|---|---|---|---|---|---|
| ScienceDaily (Health, Psychology, Nutrition, Archaeology) | [Terms](https://www.sciencedaily.com/terms.htm), [RSS-Seite](https://www.sciencedaily.com/newsfeeds.htm) | [robots](https://www.sciencedaily.com/robots.txt): nur `/test/` gesperrt. | verboten | verboten | "you may not edit or modify the text". Feed-Daten dürfen nicht kopiert, gespeichert oder in eine Datenbank übernommen werden. Die App speichert 7 Tage. |
| BBC (World) | [Can I use BBC content?](https://www.bbc.co.uk/usingthebbc/terms/can-i-use-bbc-content/), [Business-Seite](https://www.bbc.co.uk/usingthebbc/terms/can-i-use-bbc-content-for-my-business/) | [robots](https://feeds.bbci.co.uk/robots.txt): Feeds nicht gesperrt. | verboten | unklar | "You're not allowed to pluck metadata from our content or RSS feeds". Gilt auch für `"ki": false`. |
| The Decoder (ki) | [Impressum](https://the-decoder.de/impressum/) | [robots](https://the-decoder.de/robots.txt): `User-agent: *` mit `Disallow: */feed/`. | verboten | unklar | robots.txt sperrt den Feed-Pfad für alle Abrufer. |
| ZEIT (Gesellschaft, Campus) | Seite nicht abrufbar: `https://www.zeit.de/` (HTTP 403) | [robots newsfeed.zeit.de](https://newsfeed.zeit.de/robots.txt): `User-agent: *` mit `Disallow: /`. Zusätzlich Vorbehalt § 44b UrhG. | verboten | unklar | robots.txt sperrt den Feed-Host für unbenannte Abrufer. |
| Guardian (Education, Archaeology) | [Terms of service](https://www.theguardian.com/help/terms-of-service), [RSS-Hilfe](https://www.theguardian.com/help/feeds) | [robots](https://www.theguardian.com/robots.txt): `*` erlaubt, Hinweis: andere Nutzungen "are not permitted". | verboten | verboten | Neu gelesen für `"ki": false`. Die RSS-Hilfe erlaubt nur "personal, non-commercial purposes". Die Terms verbieten jeden "robot", "bot", "scraper" oder "crawler" und: "you are not allowed to create a database in electronic or paper form". Die App ist ein automatischer Abruf mit Speicherung. Das ist ausdrücklich verboten. Bleibt draußen. |
| ProPublica (Hauptfeed) | [Steal our stories](https://www.propublica.org/steal-our-stories/) | [robots](https://www.propublica.org/robots.txt): nichts gesperrt. | verboten | verboten | Lizenz CC BY-NC-ND 3.0 US. Die Seite sagt: "You can't republish our material wholesale, or automatically". Jede Meldung muss einzeln ausgewählt werden. Ein automatischer Feed-Abruf ist das Gegenteil davon. Entfernt. |
| MIT Technology Review (ki) | [Terms of Service](https://www.technologyreview.com/terms-of-service/) | [robots](https://www.technologyreview.com/robots.txt): Feed nicht gesperrt. KI-Trainings-Crawler gesperrt. | verboten | verboten | Gilt für RSS-Feeds. Nutzerregel (g) verbietet jeden "robot", "scraper" oder "automatic process" zum Zwischenspeichern, Auslesen oder Kopieren von Daten. Das trifft einen automatischen Feed-Abruf mit Speicherung. Wie beim Guardian. Entfernt. |
| bpb, Online-Angebote (gesellschaft) | [Nutzungsrechte](https://www.bpb.de/die-bpb/faq/184955/nutzungsrechte/), [RSS-Feeds der bpb](https://www.bpb.de/die-bpb/ueber-uns/service/rss/) | [robots](https://www.bpb.de/robots.txt): Feed-Pfad nicht gesperrt. | unklar | verboten | Beiträge stehen "in der Regel" unter CC, meist CC BY-NC-ND. Im Feed hatten 7 von 30 Beiträgen keinen Lizenzhinweis. Für solche Beiträge gilt laut FAQ, es "gelten andere Nutzungsbestimmungen". Diese stehen nirgends. Die allgemeinen Bedingungen decken Überschrift, Teaser und Link dieser Beiträge also nicht. Die App kann die Lizenz je Beitrag nicht prüfen. Entfernt. |

## Geprüfte Kandidaten, nicht übernommen

| Kandidat | Feed lädt | Ergebnis |
|---|---|---|
| netzpolitik.org | ja | [robots](https://netzpolitik.org/robots.txt): `Disallow: */feed/` für alle. (a) verboten. Lizenz nicht geprüft. |
| Europäisches Parlament, Presse | ja (20) | Rechtsseite gab zweimal HTTP 403 ([legal-notice](https://www.europarl.europa.eu/legal-notice/de)). Seite nicht abrufbar, also unklar. Nichts umgangen. |
| APA-OTS | ja | [APA Impressum/Copyright](https://apa.at/about/impressum/): nur "persönlichen Information und dem privaten Gebrauch", Aufnahme in Datenbanken und Text-Mining untersagt. Dazu Pressemitteilungen (PR). |
| AlgorithmWatch | ja | [robots](https://algorithmwatch.org/robots.txt): `Disallow: /de/feed/`. (a) verboten. |
| Correctiv | ja | Keine Lizenzangabe auf den gelesenen Seiten gefunden. Unklar. |
| PLOS Biology, PLOS One, eLife | ja | Lizenz CC BY gelesen ([eLife Terms](https://elifesciences.org/terms): "free to use, reproduce and distribute"). Feeds sind rohe Studien-Titel. wissenschaft hat schon 4 Quellen. Nicht übernommen. |
| wb-web | ja | [Nutzungsbedingungen](https://wb-web.de/metanavigation/nutzungsbedingungen.html): Lizenz steht je Inhalt, Weiterverbreitung nur nach der jeweiligen Lizenz. Dazu das Verbot, ohne Zustimmung "mittels automatisierter Methoden" auf Daten zuzugreifen. Nur 2 Meldungen in 7 Tagen. Unklar. |
| L.I.S.A. (Gerda Henkel Stiftung) | ja (14) | [Impressum](https://lisa.gerda-henkel-stiftung.de/impressum) und eine Beitragsseite enthalten keine Lizenz oder Nutzungsregel. Unklar. [robots](https://lisa.gerda-henkel-stiftung.de/robots.txt) sperrt `/blog_feed*`. |
| idw-online | nein | [robots](https://idw-online.de/robots.txt): `Disallow: /*pressreleasesrss` für alle. (a) verboten. |
| Hochschulforum Digitalisierung | nein | Kein Feed gefunden. robots.txt leer. Nicht geprüft. |
| Parlament Österreich (RSS) | nein | Die RSS-Seite nennt Feeds zu parlamentarischen Vorgängen, keinen für die Parlamentskorrespondenz. Nicht geprüft. |
| heise, eigener KI-Feed | nein | Kein Feed für das Thema KI gefunden. Es gibt den [Gesamtfeed](https://www.heise.de/rss/heise-atom.xml) und Rubrik-Feeds (IT, Netzpolitik). robots.txt sperrt diese Pfade nicht. Der Gesamtfeed ist schon in der App als technik. |
| arXiv cs.AI | ja (453) | [Terms of Use for arXiv APIs](https://info.arxiv.org/help/api/tou.html): Titel und Abstract stehen unter CC0, Speichern erlaubt, robots.txt des RSS-Hosts gibt 404. Rechtlich möglich, aber der Feed liefert rohe Studien-Titel, keine lesbaren Nachrichten. Aus demselben Grund wie PLOS Biology und eLife nicht übernommen. |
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

1. Der Standard: Die Seite "Nutzung von Inhalten" bietet die RSS-Elemente an. Sie spricht aber von Verweisen auf Websites, nicht vom automatischen Abruf durch eine App. AGB VI verlangt für Bots eine ausdrückliche Erlaubnis. Eine schriftliche Erlaubnis des Verlags wäre die sichere Lösung. Das Programm muss das Drittel-Limit (`max_anteil`) einhalten. Bei 8 Feeds und 248 Meldungen pro Woche ist das eine echte Grenze.
2. ESA: "compile" und "derivative works" sind ausgeschlossen. Behalten oder entfernen?
3. BMJ und Spektrum: Bedingungen sind gesperrt (403). Im Browser lesen oder entfernen? BMJ-Feed lieferte 0 Meldungen.
4. The Conversation: "You can't systematically republish all of our articles". Reicht eine Liste aus Überschriften und Links?
5. Golem, klimareporter, Raumfahrer.net: Soll um Erlaubnis gebeten werden?
6. geschichte, ernaehrung: wenige Meldungen. Siehe Zusammenfassung.

Entschieden und kein offener Punkt mehr: EU-Kommission Presseraum. Der Beschluss der Kommission über die Weiterverwendung gilt laut Leitfaden für Dokumente, die die Kommission erstellt hat. Dazu zählen Pressemitteilungen. Das ist eine Schlussfolgerung, keine eigene Rechtsseite des Presseraums. Der Auftraggeber hat sie akzeptiert.

## Neue Quellen vom 22.12.2026

16 Feeds kamen dazu, damit jeder Bereich ganze Artikel hat (jetzt 57 Feeds). Sie stehen nur in der folgenden Tabelle.
Die Zählungen weiter oben gelten für den Stand vom 16.12.2026.

## Neue Quellen vom 31.12.2026

4 Feeds kamen dazu (jetzt 61), weil Umwelt und Bildung kaum ganze Artikel hatten. Bedingungen am 31.12.2026 gelesen.

| Quelle (Bereich) | Bedingungen | robots.txt | ki | Begründung |
|---|---|---|---|---|
| Mongabay (umwelt) | [Creative Commons](https://news.mongabay.com/copyright/creative-commons/), [Terms](https://news.mongabay.com/terms/) | [robots](https://news.mongabay.com/robots.txt): nichts gesperrt, Crawl-delay 10 | false | CC BY-ND 4.0: Autor, Quelle und Link nennen, nichts ändern oder übersetzen. Höchstens 3 Meldungen, 10 Sekunden Pause zwischen den Seiten. |
| MDR Wissen Klima (umwelt), MDR Wissen Bildung (bildung) | wie die anderen MDR-Feeds | [robots](https://www.mdr.de/robots.txt): nur KI-Training verboten | true | Gleicher Anbieter und gleiche Bewertung wie MDR Wissen Medizin. |
| Wiarda-Blog (bildung) | [Impressum](https://www.jmwiarda.de/Impressum) | [robots](https://www.jmwiarda.de/robots.txt): Feed und Artikel nicht gesperrt, Crawl-delay 10 | false | 10 Sekunden Pause zwischen den Seiten. Kopien sind "nur für den privaten, nicht kommerziellen Gebrauch gestattet". Leserkommentare werden abgeschnitten. |

Geprüft und nicht übernommen:
- **Inside Climate News, Undark:** Übernahme nur einzeln ausgewählt, nicht automatisch oder vollständig.
- **The Conversation, Bildungsteil:** Der Anbieter will nicht, dass seine Artikel systematisch komplett übernommen werden. Der Hauptfeed bleibt.
- **The 74:** Die Bedingungen verbieten Zugriff durch nicht erlaubte automatische Mittel.
- **News4teachers:** Weiterverwendung nur mit Genehmigung, die Seiten lehnen Programme ab (HTTP 401). Eine Anfrage wäre möglich.
- **EdSource, Deutsches Schulportal:** `robots.txt` nicht abrufbar (HTTP 403).
- **Yale Climate Connections:** Nur "die meisten" Inhalte sind frei lizenziert, einzelne Meldungen sind spanisch.
- **Grist, Dialogue Earth, Clean Energy Wire, MindShift:** am 31.12. keine Meldung aus den letzten 7 Tagen, Bedingungen nicht geprüft.

## Ganze Artikel (Feld `volltext`)

Stand 22.12.2026. Der Text wird unverändert und verschlüsselt gespeichert und nur in der App gezeigt.

| Quelle | Woher | Warum |
|---|---|---|
| Global Voices, Verfassungsblog | Feed | CC BY und CC BY-SA |
| The Conversation, Carbon Brief | Feed | CC BY-ND und CC BY-NC-ND: vollständig und unverändert |
| NASA | Feed | meist gemeinfrei |
| PsyPost, scinexx | Feed | Der Anbieter liefert den ganzen Text im Feed. Bedingungen "unklar", gleiche Bewertung wie beim Anreißer |
| Our World in Data | Seite | CC BY |
| EZB, EU-Kommission | Seite | Weiterverwendung mit Quellenangabe |
| tagesschau (5 Feeds), Sportschau | Seite | "nur für den privaten, nicht-kommerziellen Gebrauch gestattet". Das Verbot automatischer Kopien in robots.txt gilt nur für KI-Training. Die KI bekommt den Artikeltext nie |
| ORF Österreich, science.ORF.at | Seite | Feeds frei für nicht-kommerzielle Zwecke, robots.txt sperrt die Seiten nicht. Die Erlaubnis nennt ausdrücklich nur die Feeds, daher Restrisiko |
| NDR (Gesundheit, Ernährung, Kultur), MDR (Medizin, Psychologie, Geschichte), SWR Kultur, hessenschau, tagesschau Gesellschaft | Seite | Gleicher ARD-Rechtshinweis in robots.txt wie bei der tagesschau: verboten ist nur KI-Training |
| ORF Religion, ORF help | Seite | wie ORF Österreich |
| Monopol | Seite | Das Impressum gestattet die Übernahme in Datenbestände "ausschließlich für den privaten Gebrauch" |
| DAMALS | Seite | Verwertung "außerhalb der Grenzen des Urheberrechtes" braucht Zustimmung, die private Kopie liegt innerhalb |
| KFF Health News | Feed | Eigene Beiträge sind frei zur Weitergabe, hier unverändert |
| The Hechinger Report, Food Safety News | Feed | Der Anbieter liefert den ganzen Text im Feed, robots.txt sperrt ihn nicht. Bedingungen nicht gefunden, daher ohne KI |
| heise, ESA | Seite | Kein Verbot automatischer Programme in den Bedingungen oder in robots.txt. Beide behalten sich Vervielfältigung vor, genutzt wird die private Kopie. Restrisiko |
| Raumfahrer.net | Feed | wie heise, der ganze Text steht im Feed |
| Legal Tribune Online | Seite | "ausschließlich eigene, nicht kommerzielle Zwecke des Nutzers", unverändert |

Der Auftraggeber hat am 22.12.2026 entschieden, dass die App als private Kopie auch diese Seiten einliest. Von den
Seiten wird nur Beiwerk entfernt (Schlagwörter, Verweise, "Anzeige"), nie Artikeltext. Höchstens 2 Abrufe zugleich je Anbieter.

Nicht dabei:
- EFSA lehnt automatische Abrufe der Seiten ab (HTTP 429).
- Public Domain Review: Die Lizenz wechselt je Beitrag.
- Der Standard, Golem und Ärzteblatt verbieten automatische Programme ohne Erlaubnis.
- klimareporter verlangt vorher eine Zustimmung, erteilt sie nicht-kommerziellen Projekten aber "gern". Eine Anfrage lohnt sich.
- Alle übrigen Quellen liefern nur Anreißer. Für sie gibt es in der App "Teilen und in Leseliste sichern" (nur iPhone).
