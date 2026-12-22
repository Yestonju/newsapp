# Dreiblatt (Projektordner "newsapp"): Was gebaut wird

Stand: 16.12.2026. Status: freigegeben am 16.12.2026, am selben Tag geändert: privat mit Zugangswort, Quellen nach Prüfung.
Grundlage: `anforderungen.txt` (alle Anfragen) und `entwurf.html` (freigegebenes Design).
Mit **[Vorschlag]** markierte Punkte hat der Auftraggeber nicht selbst festgelegt.

## 1. Ziel
"Ich möchte einfach up to date sein mit dem, was so passiert."
Nach 5 bis 10 Minuten Lesen kennt man das Wichtigste des Tages: kurz, seriös, ohne Werbung.

**Nicht-Ziele:** Eilmeldungen, Push-Nachrichten, Benutzerkonten, Kommentare, Knöpfe für einzelne Firmen,
Abgleich der Notizen zwischen Geräten.

**Gescheitert wäre die App, wenn** sie etwas erfindet, Geld kostet, einen laufenden PC braucht,
werblich wirkt oder veraltete News zeigt, ohne das zu sagen.

## 2. Gewählter Weg

| Weg | Vorteil | Nachteil | Entscheidung |
|---|---|---|---|
| Web-App + GitHub | 0 €, kein eigener Server | nicht live | **gewählt** |
| Native iPhone-App | mehr iOS-Funktionen | ca. 99 $/Jahr, macOS nötig | abgelehnt: Kosten |
| PC als Server | volle Kontrolle | PC muss laufen | abgelehnt: Handy wäre abhängig |

## 3. Ablauf
1. GitHub Actions startet `fetcher/main.py`, dreimal täglich, Zeitzone `Europe/Vienna`.
2. Das Programm liest die RSS-Feeds aus `fetcher/sources.json`.
3. Es entfernt alte, doppelte und werbliche Meldungen und wählt aus.
4. Ein freies KI-Modell, das direkt in GitHub Actions läuft, schreibt sachliche Überschriften, wo es nötig ist.
5. Das Ergebnis wird geprüft, als JSON gespeichert, committet (`news: ...`) und auf GitHub Pages veröffentlicht.
6. Die App lädt beim Öffnen die neueste Ausgabe und behält sie für offline.

### Zeitplan [Vorschlag]
Ist der PC des Auftraggebers an, prüft er um 8:00, 12:50, 18:50 und nach dem Anmelden, ob eine Ausgabe fehlt, und startet sie.
Ist er aus, gilt der Zeitplan von GitHub: stündlich, nachts und morgens zwei Starts, oft um Stunden verspätet.
Die Ankunftszeit entscheidet, welche Ausgabe fällig ist:

| Ausgabe | wird gebaut vom ersten Start, der ankommt zwischen |
|---|---|
| 8 Uhr | 5:00 und 11:59 |
| 14 Uhr | 12:00 und 17:59 |
| 20 Uhr | 18:00 und 4:59 |

- Keine Starts zur vollen Stunde, weil GitHub dann am stärksten ausgelastet ist.
- Es läuft immer nur ein Abruf. Weitere Versuche enden sofort, wenn die Ausgabe schon existiert.
- Eine Ausgabe erscheint, sobald sie fertig ist. Pünktlichkeit ist nicht garantiert.

## 4. Inhalt

### Titelseite
1. **Oben:** je die wichtigste Meldung aus Medizin, Psychologie, Wissenschaft und Weltpolitik.
   Die wichtigste der vier ist der große Aufmacher.
2. **Außerdem wichtig:** 3 Meldungen aus drei verschiedenen übrigen Bereichen. Gibt es nur 2 gute, dann 2.
3. **Spalten:** je 3 weitere Meldungen aus den vier Hauptbereichen.

### Themen
18 Bereiche mit je bis zu 8 Meldungen **[Vorschlag]**, Filter per Knopf mit Icon.
Am Handy sind zuerst 6 Bereiche und "Alle" sichtbar, der Rest über "Mehr Bereiche".

### Ganze Artikel offline
- Erlaubt es die Quelle, liegt der ganze Artikeltext verschlüsselt in der Ausgabe und öffnet sich in der App, auch
  ohne Internet. Feld `volltext` in `sources.json`: `feed` (Text steht im Feed) oder `seite` (freie Lizenz, Text von
  der Seite). Der Text ist unverändert, Bilder und Tabellen fehlen.
- Bei allen anderen Quellen gibt es am iPhone "Teilen und in Leseliste sichern": Das Teilen-Menü legt den Artikel in die Leseliste des
  iPhones. Das ist eine Kopie, die man selbst auf dem eigenen Gerät macht.
- Unten in der App steht, wie viele Ausgaben im Gerät gespeichert sind.

### Direkt lesen
Am Ende des Themen-Tabs steht eine Liste mit Links zu Zeitungen, die nicht eingelesen werden dürfen.
Ein Tipp öffnet die Seite im Browser. Die App ruft von dort nichts ab.
Ist ein Bereich gewählt, zeigt die Liste die dazu passenden Seiten, z. B. bei Bildung ZEIT Campus und
Guardian Education. Bei "Alle" stehen alle Seiten da.

### Frühere Ausgaben [Vorschlag]
Die Ausgaben der letzten 7 Tage sind über die Ausgabe-Anzeige im Kopf erreichbar. Ältere werden gelöscht.

### Auswahl [Vorschlag]
- Meldungen sind höchstens 24 Stunden alt, in Medizin, Gesellschaft und Kultur 3 Tage. In Bereichen mit wenig News (Ernährung, Bildung, Geschichte,
  Psychologie, Umwelt und Klima, Weltraum) sind bis zu 7 Tage erlaubt, mit sichtbarem Datum.
- Höher gereiht wird, worüber mehrere Quellen berichten und was viele Menschen betrifft oder Neues belegt.
- Aussortiert werden Anzeigen, Gewinnspiele, Produkttests, Kaufberatung und reine Meinung.
- Dasselbe Ereignis erscheint nur einmal. Quellen mit festem Bereich bestimmen den Bereich.
- Gibt es nichts Gutes, bleibt ein Platz leer. Es wird nicht aufgefüllt.

## 5. Überschriften und Texte
- **Die KI bearbeitet nur Überschriften.** Der Text darunter ist der unveränderte Anreißertext aus dem Feed.
  Lange Texte werden nur in der Anzeige auf 4 Zeilen begrenzt, ein Tipp zeigt alles.
- Eine sachliche deutsche Überschrift bleibt. Eine werbliche oder anreißende wird durch die Information ersetzt.
- Englische Überschriften werden übersetzt, der englische Text darunter bleibt original. Die Meldung ist als "Original auf Englisch" markiert.
- Jede Quelle hat das Feld `ki`. Bei `ki: false` erscheinen Überschrift und Text genau wie im Feed, ohne jede KI.
  Anreißende Meldungen dieser Quellen werden weggelassen statt umgeschrieben.
- Werbung, Gewinnspiele und Produktempfehlungen werden als ganze Meldung entfernt.
- Jede Meldung zeigt die Quelle und den Link zum Original.
- Im Fuß der App steht, dass eine KI manche Überschriften umschreibt und das Original gilt.

### Schutz vor erfundenen Angaben
- Jede Zahl in einer KI-Überschrift muss auch im Feed-Text stehen. Sonst wird sie verworfen.
- Dann erscheint die Originalüberschrift. Ist sie anreißend, entfällt die Meldung.
- Diese Prüfung findet falsche Zahlen, aber nicht jeden inhaltlichen Fehler, z. B. "stieg" statt "fiel".

### KI-Modell: zuerst testen
Gewählt am 16.12.2026: **Gemma 4 12B** (`gemma4:12b`, Apache 2.0). Verglichen wurden 5 freie Modelle
mit 30 echten Meldungen und direkt in GitHub Actions (4 CPU-Kerne, 16 GB RAM, kein Grafikchip).

Bestanden ist der Test bei:
- 0 erfundenen Fakten in 30 Meldungen,
- mindestens 27 von 30 Überschriften in fehlerfreiem, natürlichem Deutsch,
- höchstens 50 Minuten für eine ganze Ausgabe,
- einer Lizenz, die diese Nutzung erlaubt.

Besteht kein Modell, wird nicht heimlich ein schlechteres verwendet. Dann entscheidet der Auftraggeber neu.

## 6. Quellen
Der Standard erlaubt höchstens ein Drittel einer Seite. Die App gilt dabei als eine Seite: Die Grenze gilt für die
Titelseite und für die ganze Ausgabe, nicht für einzelne Filter (Entscheidung des Auftraggebers, 16.12.2026).

**Es gilt die Liste in `docs/QUELLEN.md` und `fetcher/sources.json`.** Die Tabelle hier ist der Stand vor der Prüfung.
Quellen, deren Regeln unsere Nutzung verbieten, kommen nicht hinein, auch nicht über Umwege wie Suchmaschinen,
fremde Sammelseiten oder einen automatisch gesteuerten Browser. Lücken füllen frei lizenzierte Quellen.

Am 16.12.2026 abgerufen. Alle liefern Meldungen aus den letzten 7 Tagen.

| Bereich | Quellen |
|---|---|
| Medizin | Deutsches Ärzteblatt, BMJ (en), ScienceDaily Health (en) |
| Psychologie | PsyPost (en), ScienceDaily Psychology (en) |
| Wissenschaft | science.ORF.at, Spektrum, scinexx |
| Weltpolitik | tagesschau Ausland, BBC World (en) |
| Inland (Österreich, **Annahme**) | ORF Österreich, Der Standard Inland |
| Europa | tagesschau Europa |
| Wirtschaft | tagesschau Wirtschaft, Der Standard Wirtschaft |
| Technik | heise, Golem |
| KI | The Decoder, MIT Technology Review (en) |
| Weltraum | NASA (en), Raumfahrer.net, ESA (en) |
| Umwelt und Klima | klimareporter, Carbon Brief (en), tagesschau Klima |
| Gesellschaft | Der Standard Panorama, ZEIT Gesellschaft |
| Ernährung | ScienceDaily Nutrition (en) |
| Recht | Legal Tribune Online, Der Standard Recht |
| Bildung | Guardian Education (en), ZEIT Campus, Der Standard Karriere |
| Kultur | Der Standard Kultur, tagesschau Kultur |
| Geschichte | ScienceDaily Archaeology (en), Guardian Archaeology (en) |
| Sport | Sportschau |

**Schwach besetzt:** Bildung, Ernährung, Geschichte und Europa.
**Nicht nutzbar:** WHO (Feed veraltet), Psychologie Heute (404), News4teachers (401). Sperren werden nicht umgangen.

**Noch offen:** Die Nutzungsbedingungen der Feeds sind nicht geprüft. Vor der Veröffentlichung wird jede Quelle
geprüft. Wer die Nutzung oder die Verarbeitung durch KI nicht erlaubt, kommt nicht hinein.

## 7. App
- Reines HTML, CSS und JavaScript ohne Framework und ohne Build-Schritt. Fetcher in Python 3.11.
- Aussehen nach `entwurf.html`: dunkles Holzbraun, eckig, Serifenschrift, nur Dark Mode, keine Artikelbilder.
- iPhone: "Zum Home-Bildschirm" in Safari. Windows: in Edge oder Chrome als App installieren.
- Zuerst erscheint die gespeicherte Ausgabe, im Hintergrund wird die neue geladen.
- Die App zeigt immer Datum und Uhrzeit der Ausgabe. Ist sie älter als 14 Stunden, erscheint ein klarer Hinweis.
- Ohne Internet und ohne gespeicherte Ausgabe erscheint eine verständliche Meldung statt einer leeren Seite.

### Notizen
- Ein Textfeld, das sofort speichert, nur auf dem Gerät. Es verändert die App nicht und wird nie hochgeladen.
- "Alles kopieren" legt den Text in die Zwischenablage.
- Die App bittet das System um dauerhaften Speicher. iOS kann ihn trotzdem löschen, daher ab und zu kopieren.

## 8. Datenschutz und Öffentlichkeit
- Repo und App-Adresse sind technisch öffentlich. Keine persönlichen Angaben in Code, Texten oder Commits.
- **Die News sind verschlüsselt.** Ohne Zugangswort sieht man nur eine leere App mit Eingabefeld.
- Verfahren: AES-256-GCM, Schlüssel aus dem Zugangswort mit PBKDF2-SHA-256 und 600.000 Runden, ein fester Salt je
  Repo, ein neuer Zufallswert je Datei. Umgesetzt mit WebCrypto in Node und Browser, ohne Zusatzpakete.
- Das Zugangswort hat mindestens 5 zufällige Wörter, weil jeder die verschlüsselten Dateien laden kann.
  Es steht nur als Secret bei GitHub, nie im Code, in Protokollen oder in der Adresse.
- Nach der ersten Eingabe merkt sich das Gerät nur den nicht auslesbaren Schlüssel. Löscht iOS den Speicher,
  muss man das Zugangswort erneut eingeben.
- Meldungstexte stehen nie unverschlüsselt in Commits, Protokollen oder Downloads von GitHub Actions.
- Kein Tracking, keine Cookies, keine fremden Skripte oder Schriften.
- Suchmaschinen werden gebeten, die Seite nicht aufzunehmen (`noindex`).

## 9. Ordner
```text
newsapp\
├── AGENTS.md  CLAUDE.md  HANDOFF.md
├── .github\workflows\news.yml
├── app\        index.html, css\, js\, icons\, manifest.webmanifest, sw.js, data\
├── fetcher\    main.py, sources.json
├── tests\
└── docs\       SPEC.md, PLAN.md, anforderungen.txt, entwurf.html
```

## 10. Fehlerfälle
| Fall | Verhalten |
|---|---|
| Eine Quelle fällt aus | Die Ausgabe erscheint ohne sie, der Fehler steht im Protokoll |
| Über die Hälfte der Quellen fällt aus | Keine neue Ausgabe, der Lauf gilt als Fehler, die alte bleibt |
| KI fällt aus | Nur sachliche Originalüberschriften, Texte unverändert |
| GitHub lässt einen Lauf aus | 2. Versuch, danach der Hinweis in der App |

GitHub schaltet Zeitpläne nach 60 Tagen ohne Aktivität ab. Die `news:`-Commits sollten als Aktivität zählen.

## 11. Fertig ist die App, wenn
1. die automatischen Tests für Feeds, Doppeltes, Zahlenprüfung und Fehlerfälle bestehen,
2. 3 Tage lang alle 9 Ausgaben ohne Eingriff erschienen sind,
3. sie auf einem echten iPhone vom Home-Bildschirm startet, offline die letzte Ausgabe zeigt und Notizen behält,
4. sie am Windows-PC installiert funktioniert.

## 12. Bauschritte
1. KI-Modelle testen und Nutzungsbedingungen der Quellen prüfen
2. Fetcher mit Tests
3. App mit echten Daten
4. GitHub Actions und Pages
5. Test auf iPhone und PC

## 13. Offen für den Auftraggeber
- Bestätigung, dass "Inland" Österreich bedeutet
