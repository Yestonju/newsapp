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

- 34 Anbieter geprüft. 28 sind in der App (43 Feeds). 6 sind entfernt.
- Von den 28: (a) 18 erlaubt, 10 unklar, 0 verboten.
- Von den 28: (b) 6 erlaubt, 15 unklar, 7 verboten.
- 22 Feeds haben `"ki": true`. 21 Feeds haben `"ki": false`. Neue Quellen bekommen nur dann `true`, wenn (b) "erlaubt" ist.
- Alle 18 Bereiche haben mindestens eine Quelle mit Meldungen aus den letzten 7 Tagen (Test am 16.12.2026 mit `lade_alle`).
- Meldungen der letzten 7 Tage je Bereich: bildung 67, ernaehrung 3, europa 31, geschichte 2, gesellschaft 48, inland 50, ki 57, kultur 42, medizin 17, psychologie 26, recht 60, sport 32, technik 196, umwelt 21, weltpolitik 86, weltraum 27, wirtschaft 55, wissenschaft 62.
- Dünn besetzt: geschichte (nur The Public Domain Review, 2 Meldungen), ernaehrung (nur EFSA, 3 Meldungen), sport (nur Sportschau).
- Bereiche mit nur einer Quelle: ernaehrung, geschichte, sport.
- Angebot an den Auftraggeber: geschichte in wissenschaft einordnen, falls zwei Meldungen pro Woche zu wenig sind. ernaehrung in medizin. Beides ist nur eine Option. Die Bereiche bleiben, bis du entscheidest.
- Ob die Liste stimmt, prüft ein Skript gegen `fetcher/sources.json` (Anzahl Feeds, Bereiche, ki-Werte).

## Tabelle 1: Anbieter, die bleiben (16, geprüft in Task 2 und neu bewertet)

Datum der Prüfung bei allen: 16.12.2026. Die Klauseln für ARD, LTO, MIT Technology Review (auch Abschnitt zu automatischen Zugriffen), ESA, Raumfahrer.net, klimareporter, heise und Carbon Brief wurden am 16.12.2026 erneut gelesen.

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
| MIT Technology Review (ki) | [Terms of Service](https://www.technologyreview.com/terms-of-service/) | [robots](https://www.technologyreview.com/robots.txt): Feed nicht gesperrt. KI-Trainings-Crawler gesperrt. | unklar | unklar | false | Gilt für registrierte Nutzer und RSS. Abschnitt zu Nutzerverhalten, Punkt (g): verboten ist jeder "robot", "scraper" oder "automatic process" zum Zwischenspeichern, Auslesen oder Kopieren von Daten. Das trifft einen automatischen Feed-Abruf mit Speicherung. Der Auftraggeber hat die Quelle trotzdem behalten, weil sie schon vorher in der App war. Dazu kommt das Verbot von Ableitungen. Deshalb unklar und ohne KI. |
| NASA (weltraum) | [Media Usage Guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/) | [robots](https://www.nasa.gov/robots.txt): alles erlaubt. | erlaubt | erlaubt | true | Inhalte "generally are not subject to copyright in the United States". Quelle nennen. Material Dritter ist gekennzeichnet und nicht frei. |
| Raumfahrer.net (weltraum) | [Nutzungsbestimmungen](https://www.raumfahrer.net/nutzungs-urheber-und-datenschutzbestimmungen/) | [robots](https://www.raumfahrer.net/robots.txt): Feed nicht gesperrt. | unklar | verboten | false | Zustimmung nötig für "Vervielfältigung, Bearbeitung, Übersetzung und Einspeicherung". Umformulieren oder Übersetzen einer Überschrift ist Bearbeitung. Deshalb ohne KI. |
| ESA (weltraum) | [Terms and conditions](https://www.esa.int/terms-and-conditions) | [robots](https://www.esa.int/robots.txt): alles erlaubt. | unklar | verboten | false | Copyright-Abschnitt erlaubt Kopieren "for users' personal non-commercial use". Er schließt aber das Weiterverbreiten und "compile or create derivative works" aus. Eine Liste aus Titeln ist vielleicht ein Zusammenstellen. Deshalb (a) unklar und ohne KI. |
| klimareporter (umwelt) | [Impressum](https://www.klimareporter.de/impressum) | [robots](https://www.klimareporter.de/robots.txt): Feed nicht gesperrt. KI-Trainings-Crawler gesperrt. | unklar | unklar | true | Nutzung braucht vorherige schriftliche Zustimmung. "Eine Genehmigung wird nicht kommerziellen Projekten im Normalfall gegen Quellenangabe jedoch gern erteilt". |
| Carbon Brief (umwelt) | [About (Lizenzhinweis)](https://www.carbonbrief.org/about) | [robots](https://www.carbonbrief.org/robots.txt): Feed nicht gesperrt, Crawl-Delay 10. | erlaubt | verboten | false | Lizenz CC BY-NC-ND 4.0: "reproduce unadapted material in full for non-commercial use". Quelle und Link nennen. Jede Änderung der Überschrift wäre eine Bearbeitung. Deshalb ohne KI. |
| LTO (recht) | [Nutzungsbedingungen](https://www.lto.de/rechtliches/nutzungsbedingungen) | [robots](https://www.lto.de/robots.txt): `Content-Signal: search=yes, ai-input=yes, ai-train=no`. Feed nicht gesperrt. | erlaubt | verboten | false | Inhalte "für ausschließlich eigene, nicht kommerzielle Zwecke des Nutzers", nicht "bearbeitet oder verändert". Öffentlicher Gebrauch braucht Zustimmung. Die App ist privat. Deshalb ohne KI. |

## Tabelle 2: Neue Anbieter und zurückgeholte Anbieter (12)

Datum der Prüfung bei allen: 16.12.2026. Alle Feeds luden mit `lade_alle`. Zahlen: Meldungen der letzten 7 Tage.

| Anbieter (Feed, Bereich, Meldungen 7 Tage) | Bedingungen gelesen | robots.txt | (a) | (b) | ki | Begründung und Pflichten |
|---|---|---|---|---|---|---|
| PLOS (PLOS Medicine: medizin, 7; PLOS Mental Health: psychologie, 6) | [Licenses and Copyright](https://journals.plos.org/plosone/s/licenses-and-copyright) | [robots](https://journals.plos.org/robots.txt): nur `*/search`, Metriken und Nutzerseiten gesperrt. Crawl-Delay 30. | erlaubt | erlaubt | true | PLOS wendet CC BY 4.0 an, "free and unrestricted use". Quelle nennen, Änderungen angeben. Der Feed zeigt Studien-Titel, keine Nachrichten. |
| Global Voices (gesellschaft, 12) | [Republishing Guidelines](https://globalvoices.org/about/global-voices-attribution-policy/) | [robots](https://globalvoices.org/robots.txt): Feed nicht gesperrt. Crawl-Delay 10. | erlaubt | erlaubt | true | CC BY (Attribution-Only): "Adapt — remix, transform, and build upon the material for any purpose". Quelle nennen, Lizenz verlinken, Änderungen angeben (Übersetzung). |
| Our World in Data (gesellschaft, 1) | [Startseite mit Lizenzzeile](https://ourworldindata.org/), [FAQ](https://ourworldindata.org/faqs) | [robots](https://ourworldindata.org/robots.txt): nur Sitemap, nichts gesperrt. | erlaubt | unklar | false | Fußzeile: "Our charts, articles, and data are licensed under CC BY". FAQ zum Nachdruck von Texten: "You must not edit the material, except to reflect relative changes in time". Änderungen brauchen Zustimmung. Deshalb ohne KI. Quelle nennen. Nur wenige Meldungen pro Woche. |
| EFSA (ernaehrung, 3) | [Legal notice](https://www.efsa.europa.eu/en/legal-notice) | [robots](https://www.efsa.europa.eu/robots.txt): `*` sperrt nur `/news?`-Suchseiten, nicht den Feed (`/en/press/rss`). | erlaubt | unklar | false | "Re-use is authorised, provided that EFSA is acknowledged as the source". Zu Änderungen steht nichts da, deshalb (b) unklar und ohne KI. Einzelne Dokumente können Sonderbedingungen haben. Der Feed enthält auch Podcast-Folgen. |
| The Public Domain Review (geschichte, 2) | [Reusing material](https://publicdomainreview.org/reusing-material/) | `publicdomainreview.org/robots.txt` gibt 404, also keine Sperre. | erlaubt | unklar | false | Collections, Curator's Choice und Conjectures stehen unter "Creative Commons Attribution-ShareAlike 4.0". Die meisten Essays auch, "some" haben strengere Bedingungen, die am Ende des Essays stehen. Der vorgeschlagene Quellenhinweis nennt dagegen Version 3.0. Weil der Feed die Ausnahmen nicht zeigt, ist (b) unklar und es gibt keine KI. Share-Alike gilt nur für Bearbeitungen. |
| EU-Kommission, Presseraum (europa, 10) | [Legal notice](https://commission.europa.eu/legal-notice_en), [Europa-Web-Leitfaden zu Copyright](https://commission.europa.eu/resources/europa-web-guide/design-content-and-development/privacy-security-and-legal-notices/legal-notice-and-copyright_en) | [robots ec.europa.eu](https://ec.europa.eu/robots.txt): Feed-Pfad nicht gesperrt. Der Feed trägt nur "Copyright European Commission DG COMM". | erlaubt | erlaubt | true | Der Beschluss der Kommission über die Weiterverwendung gilt laut Leitfaden für "public documents produced by the Commission". Als offene Lizenz gilt CC BY 4.0: "reuse is allowed, provided appropriate credit is given and changes are indicated". Eine eigene Rechtsseite des Presseraums wurde nicht gefunden (die Seite ist ein Skript). Pressemitteilungen sind Dokumente der Kommission, die Einordnung ist aber eine Schlussfolgerung. Siehe Offene Punkte. |
| EZB (wirtschaft, 4) | [Disclaimer & copyright](https://www.ecb.europa.eu/services/disclaimer/html/index.en.html) | [robots](https://www.ecb.europa.eu/robots.txt): Feed nicht gesperrt. | erlaubt | erlaubt | true | "users of this website may make free use of the information". EZB als Quelle nennen. Eine Änderung muss ausdrücklich genannt werden. Ausnahme: Arbeitspapiere mit Autorennamen. |
| Verfassungsblog (recht, 16) | Beitragsseite, zum Beispiel [dieser Beitrag](https://verfassungsblog.de/independence-is-not-apolitical/) | [robots](https://verfassungsblog.de/robots.txt): leere Datei, nichts gesperrt. | erlaubt | erlaubt | true | Jeder Beitrag trägt "LICENSED UNDER CC BY-SA 4.0". Autor nennen. Share-Alike bei Bearbeitung. Der Feed ist Englisch und Deutsch gemischt. In der Datei steht `en`. |
| Der Standard (inland, wirtschaft, gesellschaft, recht, bildung, kultur, weltpolitik, ki; Meldungen 7 Tage: 31, 32, 32, 15, 17, 35, 35, 51) | [AGB, Abschnitt I bis VI](https://about.derstandard.at/agb/), [Nutzung von Inhalten](https://about.derstandard.at/nutzungsbedingungen/) | [robots](https://www.derstandard.at/robots.txt): `*` sperrt nur `/profil/`. Das gestattet nichts ausdrücklich. Benannte KI-Crawler gesperrt. | erlaubt | verboten | false | AGB VI: Crawler und Bots sind "nur zulässig, soweit der Verlag sie in der robots.txt ausdrücklich gestattet oder schriftlich bewilligt hat". Die robots.txt gestattet nichts ausdrücklich. Es gibt aber eine Verlagsseite, die die Feeds anbietet: "Alle Elemente, die in unseren RSS-Feeds verwendet werden, dürfen Sie auch in Ihren Verweisen" (Überschrift, Untertitel, Datum). Bedingungen dort: direkter Link, Quelle nennen ("Artikel von derStandard.at"), Texte unverändert, Inhalte des Standard höchstens ein Drittel einer Seite, keine Seite, die vor allem Werbung verkauft. AGB VI verbietet ohne Lizenz KI, Grounding und Zusammenfassungen. Nur ohne KI. Die Seite spricht von Verweisen auf Websites. Der automatische Abruf durch eine App wird nicht genannt. Siehe Offene Punkte. |
| The Conversation (wissenschaft, 15) | [Republishing guidelines](https://theconversation.com/republishing-guidelines) | [robots](https://theconversation.com/robots.txt): Feed-Pfad nicht gesperrt. | erlaubt | verboten | false | Lizenz Attribution/No derivatives: "You can't edit our material" (Ausnahme: Zeit, Ort, Stil). Auszüge mit Link sind erlaubt. Dazu: "You can't systematically republish all of our articles". Die App zeigt nur Überschrift, Teaser und Link von höchstens 15 Meldungen pro Woche und keine Artikel. Das ist ein Restrisiko. Übersetzung braucht Zustimmung des Autors, also keine KI. Autor und Quelle nennen. |
| Deutscher Bildungsserver (bildung: Neuigkeiten 9, Ressourcen 41) | [Copyright](https://www.bildungsserver.de/copyright/copyright-485-de.html), [RSS-Newsfeeds](https://www.bildungsserver.de/ueber-uns/rss-newsfeeds-3648-de.html) | [robots](https://www.bildungsserver.de/robots.txt): `*` sperrt viele Pfade, aber nicht `/rss.xml` und `/rss_neuigkeiten.xml`. | erlaubt | unklar | false | Verbreitung "in Teilen" ist "erwünscht", wenn Quelle und URL genannt werden. Kommerzielle Verbreitung und kommerzielle Nutzung der Datenbanken sind ohne Genehmigung untersagt. Die RSS-Seite bietet die Feeds an. Zu Änderungen steht nichts da. Der Feed Ressourcen listet neue Online-Angebote, die Meldungen sind Kurzberichte und Hinweise. |
| bpb, Online-Angebote (gesellschaft, 3) | [Nutzungsrechte](https://www.bpb.de/die-bpb/faq/184955/nutzungsrechte/), [RSS-Feeds der bpb](https://www.bpb.de/die-bpb/ueber-uns/service/rss/), [Impressum](https://www.bpb.de/die-bpb/ueber-uns/service/impressum/) | [robots](https://www.bpb.de/robots.txt): Feed-Pfad nicht gesperrt. | erlaubt | verboten | false | Beiträge stehen "in der Regel" unter CC. Am häufigsten CC BY-NC-ND ("nur exakte Kopien"), einige CC BY-SA. Beim Prüfen der Beiträge im Feed trugen 7 von 30 keinen Lizenzhinweis. Die bpb bietet den Feed an, um über neue Inhalte zu informieren. Das Impressum enthält keine Klausel zu automatischen Zugriffen. Überschrift und Teaser unverändert, Quelle nennen, nur nicht-kommerziell. Die Lizenz steht je Beitrag. Die App kann sie nicht prüfen. |

## Tabelle 3: Anbieter, die nicht in der App sind (6)

| Anbieter | Bedingungen gelesen | robots.txt | (a) | (b) | Begründung |
|---|---|---|---|---|---|
| ScienceDaily (Health, Psychology, Nutrition, Archaeology) | [Terms](https://www.sciencedaily.com/terms.htm), [RSS-Seite](https://www.sciencedaily.com/newsfeeds.htm) | [robots](https://www.sciencedaily.com/robots.txt): nur `/test/` gesperrt. | verboten | verboten | "you may not edit or modify the text". Feed-Daten dürfen nicht kopiert, gespeichert oder in eine Datenbank übernommen werden. Die App speichert 7 Tage. |
| BBC (World) | [Can I use BBC content?](https://www.bbc.co.uk/usingthebbc/terms/can-i-use-bbc-content/), [Business-Seite](https://www.bbc.co.uk/usingthebbc/terms/can-i-use-bbc-content-for-my-business/) | [robots](https://feeds.bbci.co.uk/robots.txt): Feeds nicht gesperrt. | verboten | unklar | "You're not allowed to pluck metadata from our content or RSS feeds". Gilt auch für `"ki": false`. |
| The Decoder (ki) | [Impressum](https://the-decoder.de/impressum/) | [robots](https://the-decoder.de/robots.txt): `User-agent: *` mit `Disallow: */feed/`. | verboten | unklar | robots.txt sperrt den Feed-Pfad für alle Abrufer. |
| ZEIT (Gesellschaft, Campus) | Seite nicht abrufbar: `https://www.zeit.de/` (HTTP 403) | [robots newsfeed.zeit.de](https://newsfeed.zeit.de/robots.txt): `User-agent: *` mit `Disallow: /`. Zusätzlich Vorbehalt § 44b UrhG. | verboten | unklar | robots.txt sperrt den Feed-Host für unbenannte Abrufer. |
| Guardian (Education, Archaeology) | [Terms of service](https://www.theguardian.com/help/terms-of-service), [RSS-Hilfe](https://www.theguardian.com/help/feeds) | [robots](https://www.theguardian.com/robots.txt): `*` erlaubt, Hinweis: andere Nutzungen "are not permitted". | verboten | verboten | Neu gelesen für `"ki": false`. Die RSS-Hilfe erlaubt nur "personal, non-commercial purposes". Die Terms verbieten jeden "robot", "bot", "scraper" oder "crawler" und: "you are not allowed to create a database in electronic or paper form". Die App ist ein automatischer Abruf mit Speicherung. Das ist ausdrücklich verboten. Bleibt draußen. |
| ProPublica (Hauptfeed) | [Steal our stories](https://www.propublica.org/steal-our-stories/) | [robots](https://www.propublica.org/robots.txt): nichts gesperrt. | verboten | verboten | Lizenz CC BY-NC-ND 3.0 US. Die Seite sagt: "You can't republish our material wholesale, or automatically". Jede Meldung muss einzeln ausgewählt werden. Ein automatischer Feed-Abruf ist das Gegenteil davon. Entfernt. |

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

1. Der Standard: Die Seite "Nutzung von Inhalten" bietet die RSS-Elemente an. Sie spricht aber von Verweisen auf Websites, nicht vom automatischen Abruf durch eine App. AGB VI verlangt für Bots eine ausdrückliche Erlaubnis. Schriftliche Erlaubnis des Verlags (legal@derstandard.at) wäre die sichere Lösung. Die App muss außerdem Standard-Meldungen auf höchstens ein Drittel einer Seite begrenzen und "derStandard.at" als Quelle nennen. Bei 8 Feeds und 248 Meldungen pro Woche ist das eine echte Grenze.
2. MIT Technology Review: Punkt (g) verbietet Roboter, Scraper und automatische Zwischenspeicherung. Das trifft den Feed-Abruf. Behalten oder entfernen?
3. ESA: "compile" und "derivative works" sind ausgeschlossen. Behalten oder entfernen?
4. EU-Kommission Presseraum: Keine eigene Rechtsseite gefunden. Der Beschluss gilt für Dokumente der Kommission. Reicht das?
5. BMJ und Spektrum: Bedingungen sind gesperrt (403). Im Browser lesen oder entfernen? BMJ-Feed lieferte 0 Meldungen.
6. The Conversation: "You can't systematically republish all of our articles". Reicht eine Liste aus Überschriften und Links?
7. bpb: Lizenz je Beitrag, einige ohne Hinweis. Reicht "in der Regel CC"?
8. Golem, klimareporter, Raumfahrer.net: Soll um Erlaubnis gebeten werden?
9. geschichte, ernaehrung: wenige Meldungen. Siehe Zusammenfassung.
