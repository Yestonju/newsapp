# Nutzungsbedingungen der Quellen

Stand der Prüfung: 16.12.2026.

Das ist eine Recherche-Notiz. Es ist keine Rechtsberatung.

## Geprüfte Nutzung

- Private, nicht-kommerzielle Hobby-App ohne Werbung.
- Die Seite ist öffentlich erreichbar, mit `noindex`.
- Dreimal täglich wird der RSS-Feed gelesen.
- Die App zeigt: Überschrift (manchmal umformuliert oder übersetzt), 1-2 Sätze Kurztext, Quellenname, Link zum Original.
- Der Kurztext kommt von einem lokalen KI-Modell. Es sieht nur Titel und Teaser aus dem Feed.
- Keine Volltexte, keine Bilder, kein KI-Training. Daten bleiben 7 Tage.

## Bewertung

- (a) = Titel und Link anzeigen.
- (b) = KI-Verarbeitung zu einem Kurztext.
- erlaubt = die Bedingungen erlauben das ausdrücklich oder die Inhalte sind gesetzlich frei.
- verboten = die Bedingungen oder `robots.txt` verbieten das ausdrücklich.
- unklar = Schweigen, nur allgemeine Urheberrechtshinweise, oder Seite nicht lesbar.
- Schweigen zu KI ist immer "unklar".
- Alle Zitate sind höchstens eine kurze Wendung je Anbieter. Sie stammen von den verlinkten Seiten.

## Zusammenfassung

- 22 Anbieter für 38 Feeds geprüft.
- (a) Titel und Link: 4 erlaubt, 3 verboten, 15 unklar.
- (b) KI-Kurztext: 1 erlaubt, 3 verboten, 18 unklar.
- 15 Feeds aus `fetcher/sources.json` entfernt (5 Anbieter). 23 Feeds bleiben.
- "Verboten" nur bei (b) führt auch zur Entfernung, weil die App jede Meldung mit KI verarbeitet.
- Nur NASA ist bei (a) und (b) erlaubt.
- Bereiche nur mit "unklar"-Quellen: medizin, psychologie, weltpolitik, europa, wirtschaft, ki, recht, kultur, sport.
- Bereiche mit mindestens einer bei (a) erlaubten Quelle: wissenschaft, inland, technik, umwelt, weltraum.
- Bereiche ohne Quelle: gesellschaft, ernaehrung, bildung, geschichte.
- Bereiche mit nur einer Quelle: psychologie, inland, europa, wirtschaft, ki, recht, kultur, sport.
- Ersatzsuche: kein Ersatz übernommen. Siehe Abschnitt "Ersatzsuche".
- Wichtigster Punkt: Mehrere Anbieter erlauben Nutzung nur "privat" und verbieten "Veröffentlichung". Eine öffentlich erreichbare Seite und ein öffentliches GitHub-Repo mit den Meldungen könnten als Veröffentlichung zählen.

## Tabelle 1: Anbieter, die bleiben

Datum der Prüfung bei allen: 16.12.2026.

| Anbieter (Feeds in der App) | Bedingungen gelesen | robots.txt | (a) | (b) | Begründung |
|---|---|---|---|---|---|
| Deutsches Ärzteblatt (medizin) | [RSS-Seite](https://www.aerzteblatt.de/rss-feed), [Impressum](https://www.aerzteblatt.de/impressum), [AGB Verlag](https://www.aerzteverlag.de/agb) | [robots](https://www.aerzteblatt.de/robots.txt): Feed nicht gesperrt. Vorbehalt für kommerzielles Text- und Data-Mining (§ 44b UrhG). | unklar | unklar | RSS-Seite nennt keine Bedingungen. AGB gelten nur für Käufe. Kommentar in robots.txt: "without the express permission of aerzteblatt.de is strictly prohibited" (automatischer Zugriff). |
| BMJ (medizin) | Seite nicht abrufbar: `https://www.bmj.com/company/legal-and-terms/` (HTTP 403) | Seite nicht abrufbar: `https://www.bmj.com/robots.txt` (HTTP 403) | unklar | unklar | Bedingungen und robots.txt nicht lesbar. Der Feed lieferte beim Test 0 Meldungen. Keine Sperre umgangen. |
| PsyPost (psychologie) | [Terms](https://www.psypost.org/terms-and-conditions/) (Seite lädt, aber ohne Text), [Disclaimer](https://www.psypost.org/disclaimer/), [Datenschutz](https://www.psypost.org/privacy-policy/) | [robots](https://www.psypost.org/robots.txt): Feed nicht gesperrt. Kein KI-Vorbehalt. | unklar | unklar | Terms-Seite hat keinen Inhalt. Disclaimer und Datenschutz regeln keine Weiterverwendung. |
| ORF: science.ORF.at, ORF Österreich (wissenschaft, inland) | [Open News](https://rss.orf.at/), [Impressum](https://orf.at/stories/impressum/) | `rss.orf.at` hat keine robots.txt (404). [orf.at](https://www.orf.at/robots.txt) sperrt nur benannte KI-Crawler, nicht den Feed. | erlaubt | unklar | Feeds stehen "allen Internet-Nutzern für nicht-kommerzielle Zwecke kostenlos zur Verfügung". Zu KI steht nichts da. |
| Spektrum (wissenschaft) | Seite nicht abrufbar: `https://www.spektrum.de/impressum` (HTTP 403) | Seite nicht abrufbar: `https://www.spektrum.de/robots.txt` (HTTP 403) | unklar | unklar | Bedingungen und robots.txt gesperrt. Feed selbst lädt mit der App (20 Meldungen). Keine Sperre umgangen. |
| scinexx (wissenschaft) | [Impressum](https://www.scinexx.de/impressum/), [Datenschutz](https://www.scinexx.de/datenschutz/) | [robots](https://www.scinexx.de/robots.txt): Feed nicht gesperrt. | unklar | unklar | Keine Nutzungsbedingungen gefunden. Impressum lud erst nach einem Fehler 500. Der Feed gab beim App-Test HTTP 500 zurück. |
| ARD: tagesschau Ausland, Europa, Wirtschaft, Klima, Kultur; Sportschau (weltpolitik, europa, wirtschaft, umwelt, kultur, sport) | [RSS-Feeds tagesschau](https://www.tagesschau.de/infoservices/rssfeeds), [Impressum Sportschau](https://www.sportschau.de/impressum) | [tagesschau](https://www.tagesschau.de/robots.txt), [sportschau](https://www.sportschau.de/robots.txt): Feeds nicht gesperrt. Vorbehalt § 44b UrhG gegen KI-Training. Ausnahme für Abruf zu RAG oder Grounding mit Quellenangabe. | unklar | unklar | "nur für den privaten, nicht-kommerziellen Gebrauch gestattet, eine Veröffentlichung hingegen nicht". Ob eine öffentlich erreichbare Seite das ist, ist offen. Die Sportschau-RSS-Seite enthält diesen Satz nicht. KI-Kurztext ist nicht Training, aber nicht ausdrücklich erlaubt. |
| heise (technik) | [Impressum](https://www.heise.de/impressum.html) | [robots](https://www.heise.de/robots.txt): Feed nicht gesperrt. Vorbehalt für Text- und Data-Mining. | unklar | unklar | "Jegliche Vervielfältigung oder Weiterverbreitung in jedem Medium" braucht Zustimmung. Keine RSS-Bedingungen gefunden. |
| Golem (technik) | [Impressum](https://www.golem.de/sonstiges/impressum.html), [AGB Konto](https://account.golem.de/agb) | [www](https://www.golem.de/robots.txt) mit Vorbehalt für kommerzielles Text- und Data-Mining und Verbot automatischer Zugriffe ohne Erlaubnis. `rss.golem.de` hat keine robots.txt (404). | erlaubt | unklar | "Die Verbreitung unserer Artikellinks über News-Aggregatoren und Soziale Netzwerke ist gestattet". Kein Teil darf ohne Genehmigung "verarbeitet" werden: zu KI unklar. |
| MIT Technology Review (ki) | [Terms of Service](https://www.technologyreview.com/terms-of-service/) | [robots](https://www.technologyreview.com/robots.txt): Feed nicht gesperrt. KI-Trainings-Crawler gesperrt. | unklar | unklar | Gilt für registrierte Nutzer und RSS. KI-Klausel zielt auf Entwicklung und Training: "Any use of the Content to create, train, enhance, evolve, improve". Abgeleitete Werke außer für eigene nicht-kommerzielle Zwecke verboten. |
| NASA (weltraum) | [Media Usage Guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/) | [robots](https://www.nasa.gov/robots.txt): alles erlaubt. | erlaubt | erlaubt | Inhalte "generally are not subject to copyright in the United States". Quelle nennen. Nicht-kommerziell und sachlich. Hinweis: Material Dritter ist gekennzeichnet und nicht frei. |
| Raumfahrer.net (weltraum) | [Nutzungsbestimmungen](https://www.raumfahrer.net/nutzungs-urheber-und-datenschutzbestimmungen/) | [robots](https://www.raumfahrer.net/robots.txt): Feed nicht gesperrt. | unklar | unklar | "Dies gilt insbesondere für Vervielfältigung, Bearbeitung, Übersetzung und Einspeicherung". Allgemeiner Urheberrechtshinweis, nichts zu KI oder Feeds. |
| ESA (weltraum) | [Terms and conditions](https://www.esa.int/terms-and-conditions) | [robots](https://www.esa.int/robots.txt): alles erlaubt. | unklar | unklar | Nur persönliche, nicht-kommerzielle Nutzung. "ESA does not grant the right to resell or redistribute any information". Abgeleitete Werke ohne Genehmigung ausgeschlossen. Allgemeiner Hinweis, nicht feed-spezifisch, nichts zu KI. |
| klimareporter (umwelt) | [Impressum](https://www.klimareporter.de/impressum) | [robots](https://www.klimareporter.de/robots.txt): Feed nicht gesperrt. KI-Trainings-Crawler gesperrt. | unklar | unklar | Nutzung braucht vorherige schriftliche Zustimmung. "Eine Genehmigung wird nicht kommerziellen Projekten im Normalfall gegen Quellenangabe jedoch gern erteilt". |
| Carbon Brief (umwelt) | [About (Lizenzhinweis)](https://www.carbonbrief.org/about) | [robots](https://www.carbonbrief.org/robots.txt): Feed nicht gesperrt, Crawl-Delay 10. | erlaubt | unklar | Lizenz CC BY-NC-ND 4.0: "reproduce unadapted material in full for non-commercial use". Titel unverändert zeigen, Quelle und Link nennen. Umformuliert oder übersetzt wäre eine Bearbeitung (ND). KI-Kurztext ist keine Wiedergabe, aber nicht geklärt. |
| BBC (World; weltpolitik) | [Can I use BBC content?](https://www.bbc.co.uk/usingthebbc/terms/can-i-use-bbc-content/), [Business-Seite](https://www.bbc.co.uk/usingthebbc/terms/can-i-use-bbc-content-for-my-business/) | [robots](https://feeds.bbci.co.uk/robots.txt): Feeds nicht gesperrt. | unklar | unklar | Der BBC-News-Feed darf auf eigenen Seiten stehen, wenn er nicht verändert wird und die Quelle genannt wird. Die Seite verlangt Erlaubnis für KI-Entwicklung und "computer analysis" von Inhalten der Seiten. Ob ein lokaler KI-Kurztext darunter fällt, sagt sie nicht. Umformulierte oder übersetzte Titel wären eine Änderung. |
| LTO (recht) | [Nutzungsbedingungen](https://www.lto.de/rechtliches/nutzungsbedingungen) | [robots](https://www.lto.de/robots.txt): `Content-Signal: search=yes, ai-input=yes, ai-train=no`. Feed nicht gesperrt. | unklar | unklar | Nur eigene nicht-kommerzielle Zwecke, Inhalte "nicht in sonstiger Art und Weise bearbeitet oder verändert". Öffentlicher Gebrauch und Aufnahme in fremde Angebote brauchen Zustimmung. `ai-input=yes` spricht für KI-Zusammenfassungen. |

## Tabelle 2: Anbieter, deren Feeds entfernt wurden

BBC steht seit der Korrektur in Tabelle 1.

| Anbieter (entfernte Feeds) | Bedingungen gelesen | robots.txt | (a) | (b) | Begründung |
|---|---|---|---|---|---|
| ScienceDaily (Health, Psychology, Nutrition, Archaeology) | [Terms](https://www.sciencedaily.com/terms.htm), [RSS-Seite](https://www.sciencedaily.com/newsfeeds.htm) | [robots](https://www.sciencedaily.com/robots.txt): nur `/test/` gesperrt. | verboten | verboten | "you may not edit or modify the text". Feed-Daten dürfen nicht kopiert, gespeichert oder in eine Datenbank übernommen werden. Die App speichert 7 Tage, formuliert um und fasst mit KI zusammen. |
| Der Standard (Inland, Wirtschaft, Panorama, Recht, Karriere, Kultur) | [AGB, Abschnitt VI](https://about.derstandard.at/agb/) | [robots](https://www.derstandard.at/robots.txt): `*` erlaubt, benannte KI-Crawler gesperrt. | unklar | verboten | Ohne Lizenz untersagt: "das Erstellen von Zusammenfassungen, Antworten oder Empfehlungen". Dazu Grounding, Retrieval und KI-Training. Automatische Zugriffe nur nach robots.txt oder schriftlich. (a) nicht abschließend geprüft, wegen (b) entfernt. |
| The Decoder (ki) | [Impressum](https://the-decoder.de/impressum/) | [robots](https://the-decoder.de/robots.txt): `User-agent: *` mit `Disallow: */feed/`. | verboten | unklar | robots.txt sperrt den Feed-Pfad für alle Abrufer. Bedingungen hatten keine KI-Aussage. |
| ZEIT (Gesellschaft, Campus) | Seite nicht abrufbar: `https://www.zeit.de/` (HTTP 403) | [robots newsfeed.zeit.de](https://newsfeed.zeit.de/robots.txt): `User-agent: *` mit `Disallow: /`. Zusätzlich Vorbehalt § 44b UrhG und Verbot automatischer Zugriffe ohne Erlaubnis. | verboten | unklar | robots.txt sperrt den Feed-Host für unbenannte Abrufer. Nutzungsbedingungen konnten nicht geladen werden. |
| Guardian (Education, Archaeology) | [Terms of service](https://www.theguardian.com/help/terms-of-service), [RSS-Hilfe](https://www.theguardian.com/help/feeds) | [robots](https://www.theguardian.com/robots.txt): `*` erlaubt, benannte KI-Crawler gesperrt, Lizenzzeile. | unklar | verboten | Feeds nur für persönliche, nicht-kommerzielle Zwecke. Verboten: "any machine learning, machine learning language models and/or artificial intelligence-related purposes", dazu Text-Mining und Datenbanken. |

## Entscheidung nötig

Der Auftraggeber entscheidet vor der Veröffentlichung. Diese Anbieter sind "unklar".

Frage für alle: Darf die Seite öffentlich erreichbar bleiben, und darf das öffentliche Repo Meldungen speichern, wenn die Quelle nur "privat" erlaubt?

1. Deutsches Ärzteblatt: Der Feed wird angeboten und ist in robots.txt nicht gesperrt. Ein Kommentar dort verbietet aber Roboter-Zugriff ohne Erlaubnis. Reicht der Feed als Erlaubnis, oder soll die Redaktion gefragt werden?
2. BMJ: Seiten sind gesperrt (403). Soll jemand die Bedingungen im Browser lesen? Der Feed lieferte 0 Meldungen.
3. PsyPost: Terms-Seite ist leer. Soll Rückfrage oder Entfernung gelten?
4. ORF: Ist KI-Kurztext aus Titel und Teaser akzeptabel, obwohl nichts zu KI steht?
5. Spektrum: Bedingungen sind gesperrt (403). Im Browser lesen oder entfernen?
6. scinexx: Keine Bedingungen gefunden. Und der Feed gab beim Test Fehler 500. Behalten?
7. ARD (tagesschau, Sportschau): Gilt eine öffentlich erreichbare Seite als "Veröffentlichung"? Wenn ja: Seite hinter Zugang, oder Entfernung. Zählt der KI-Kurztext als erlaubtes Grounding?
8. BBC: Fällt ein lokaler KI-Kurztext unter "computer analysis"? Titel dort nie umformulieren oder übersetzen?
9. heise: Reicht ein Link plus Titel? Soll bei heise um Erlaubnis angefragt werden?
10. Golem: Titel und Link sind gestattet. Ist KI-Kurztext aus dem Teaser trotz "verarbeitet" akzeptabel?
11. MIT Technology Review: Fällt ein KI-Kurztext unter die KI-Klausel, die Training und Entwicklung meint?
12. Raumfahrer.net: Soll um Erlaubnis für Bearbeitung und Übersetzung gebeten werden?
13. ESA: Reicht "persönliche, nicht-kommerzielle Nutzung" für eine öffentlich erreichbare Seite?
14. klimareporter: Soll um die in Aussicht gestellte Genehmigung für nicht-kommerzielle Projekte gebeten werden?
15. Carbon Brief: Ist KI-Kurztext eine "Bearbeitung" (ND)? Titel dort nie umformulieren oder übersetzen?
16. LTO: Zählt die öffentlich erreichbare Seite als "öffentlicher Gebrauch"? Soll angefragt werden?

Leere Bereiche (Entscheidung: Ersatz suchen oder Bereich leer lassen): gesellschaft, ernaehrung, bildung, geschichte.

Bereiche mit nur einer Quelle (Entscheidung: Ersatz suchen oder so lassen): psychologie, inland, europa, wirtschaft, ki, recht, kultur, sport.

## Ersatzsuche

Diese Feeds wurden geprüft und nicht übernommen.

| Kandidat | Feed lädt | Ergebnis |
|---|---|---|
| UN News | ja | [Terms of use](https://www.un.org/en/about-us/terms-of-use): nur persönliche, nicht-kommerzielle Nutzung, "without any right to resell or redistribute". Abgeleitete Werke ausgeschlossen. Wie ESA: unklar, schwächer als vorhandene Quellen. |
| Deutschlandfunk (Politikportal) | ja | [Nutzungsbedingungen](https://www.deutschlandfunk.de/nutzungsbedingungen-102.html): Speicherung, Änderung, Übersetzung brauchen "die vorherige schriftliche Zustimmung". Nur privat. Wäre unklar. Thema mischt Inland und Ausland. |
| WHO News | ja | [Copyright-Seite](https://www.who.int/about/policies/publishing/copyright): CC BY-NC-SA 3.0 IGO gilt für Publikationen. Ob das für Nachrichten gilt, steht dort nicht. Unklar. Bereich medizin hat schon 2 Quellen. |
| Deutsche Welle | ja | Nutzungsbedingungen-Seite nicht gefunden (nur [Impressum](https://www.dw.com/de/impressum/a-66180469) gelesen, ohne Feed-Regeln). Nicht bewertbar. |
| Bundesverfassungsgericht (Recht) | nein | Feed nicht erreichbar (Timeout). Nicht geprüft. |
| NIH, Europäisches Parlament | nein | NIH-Feed gab 403, Parlament-Rechtsseite gab 403. Nicht geprüft, nichts umgangen. |

Ergebnis: Kein Ersatz hat klar erlaubte Bedingungen für (a) und (b). Die vier leeren Bereiche bleiben leer, bis der Auftraggeber entscheidet.
