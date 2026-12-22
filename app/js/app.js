// Ablauf der App: Schlüssel holen oder erfragen, Ausgaben laden, anzeigen.
import { pruefeWort } from './krypto.js';
import { ALLE, ausgabeName, istIosImBrowser, istVeraltet, neuesteAktion, offlineStandText } from './logik.js';
import { ladeAusgabe, ladeAusgaben, ladeSchluesselDatei, meldeHerkunft, oeffnePaket, passt } from './daten.js';
import { liesSchluessel, merkeSchluessel } from './speicher.js';
import { gespeicherteAusgaben, haltebereit, leseGespeichert, starteOffline, sucheNeueVersion } from './offline.js';
import { baueNotizen, notizenSpeicher } from './notizen.js';
import { baueFilter, richteLeserEin, richteReiterEin, zeigeInhalt, zeigeThema, zeigeTitelseite } from './ansicht.js';
import { istLeserOffen, oeffneArtikel } from './lesen.js';

const $ = (id) => document.getElementById(id);
const NEU_PRUEFEN_NACH = 5 * 60_000;
const NOCH_NICHT = 'Neue Ausgabe noch nicht geladen';
const NACHHOLEN_NACH = 60_000;
const GEAENDERT = 'Das Zugangswort wurde geändert. Bitte das neue eingeben.';

const MELDUNGEN = {
  ALTER_BROWSER: ['Browser zu alt', 'Dieser Browser kann die Nachrichten nicht entschlüsseln. Bitte das iPhone oder den '
    + 'Browser aktualisieren. Nötig ist iOS 16.4 oder neuer, am PC eine aktuelle Version von Edge oder Chrome.'],
  KEINE_VERBINDUNG: ['Keine Verbindung', 'Die Nachrichten konnten nicht geladen werden. Bitte die Internetverbindung prüfen.'],
  KEINE_AUSGABE: ['Noch keine Ausgabe', 'Es wurde noch keine Ausgabe veröffentlicht. Bitte später noch einmal öffnen.'],
  AUSGABE_FEHLT: ['Ausgabe nicht gefunden', 'Diese Ausgabe ist nicht vorhanden. Bitte eine andere wählen.'],
  BESCHAEDIGT: ['Daten beschädigt', 'Die geladenen Daten sind nicht lesbar. Das liegt nicht am Zugangswort. '
    + 'Bitte später noch einmal versuchen.'],
  UNERWARTET: ['Das hat nicht geklappt', 'Ein unerwarteter Fehler ist aufgetreten. Bitte noch einmal versuchen.'],
};
const meldungZu = (fehler) => MELDUNGEN[fehler?.code] ?? MELDUNGEN.UNERWARTET;

let schluessel = null;
let schluesselDatei = null;
let ausgaben = []; // Kennungen, neueste zuerst
let gezeigt = null;
let ersatz = null; // Kennung der gezeigten Ausgabe, wenn sie nur für eine neuere einspringt
let offline = false;
let bereich = ALLE;
let laufend = 0; // Nummer des letzten Ladevorgangs, ältere Antworten werden verworfen
let zuletztGeprueft = 0;
let prueftWort = false;
let imHintergrund = false; // prüft gerade, ob es etwas Neueres gibt, nachdem die gespeicherte Ausgabe erschien
let beruehrt = false; // die Leserin hat seit dem Start etwas angetippt oder getippt
let ausstehend = false; // ausgaben[0] ist neuer als die gezeigte und konnte noch nicht geladen werden
let nachholUhr = null;
let wartende = null; // neuere Ausgabe, die auf "Neue Ausgabe anzeigen" wartet
let speichertOffline = false;
let nochmalSpeichern = false;

const hatServiceWorker = () => Boolean(navigator.serviceWorker);

async function aktualisiereOfflineStand() {
  const moeglich = hatServiceWorker();
  const ids = moeglich ? await gespeicherteAusgaben() : [];
  $('offline-stand').textContent = offlineStandText({ ids, moeglich });
}

async function halteAusgabenBereit() {
  if (!gezeigt || !hatServiceWorker()) {
    $('offline-stand').textContent = '';
    return;
  }
  if (navigator.onLine === false) {
    await aktualisiereOfflineStand();
    return;
  }
  if (speichertOffline) {
    nochmalSpeichern = true;
    return;
  }
  speichertOffline = true;
  try {
    do {
      nochmalSpeichern = false;
      $('offline-stand').textContent = offlineStandText({ laedt: true, moeglich: true });
      await haltebereit(gezeigt.id, ausgaben);
    } while (nochmalSpeichern && navigator.onLine !== false && gezeigt);
  } finally {
    speichertOffline = false;
  }
  await aktualisiereOfflineStand();
}

function setzeHinweis(id, text) {
  $(id).textContent = text;
  $(id).hidden = !text;
}

/** Zeigt genau einen Zustand: 'start' (Zugangswort), 'meldung', 'inhalt' oder 'laden'. */
function zeigeZustand(zustand) {
  $('start').hidden = zustand !== 'start';
  $('meldung').hidden = zustand !== 'meldung';
  zeigeInhalt(zustand === 'inhalt');
  if (zustand !== 'inhalt') setzeHinweis('veraltet', '');
}

function zeigeMeldung([titel, text], nochmal = true) {
  setzeHinweis('lage', '');
  $('meldung-titel').textContent = titel;
  $('meldung-text').textContent = text;
  $('nochmal').hidden = !nochmal;
  zeigeZustand('meldung');
  $('meldung-titel').focus();
}

// ---------------------------------------------------------------- Ausgaben

function setzeOffline(istOffline) {
  offline = istOffline;
  $('offline').hidden = !istOffline;
  document.body.classList.toggle('ist-offline', istOffline); // blendet die Hinweise an den Links ein
}

function fuelleAuswahl() {
  const ids = ersatz && !ausgaben.includes(ersatz) ? [...ausgaben, ersatz] : ausgaben;
  $('ausgaben').replaceChildren(...ids.map((id) => new Option(ausgabeName(id), id)));
  $('stand').hidden = false;
}

/** Nur die neueste Ausgabe kann veraltet sein. Eine frühere hat man selbst gewählt. */
function pruefeAlter() {
  const alt = !imHintergrund && gezeigt && gezeigt.id === ausgaben[0] && istVeraltet(gezeigt.erstellt, new Date());
  const grund = offline ? 'Ohne Verbindung lässt sich nicht nach einer neueren sehen.' : 'Eine neuere gibt es noch nicht.';
  setzeHinweis('veraltet', alt ? `Diese Ausgabe ist älter als 14 Stunden. ${grund}` : '');
}

function zeigeAusgabe(ausgabe) {
  if (wartende?.id === ausgabe.id) {
    wartende = null;
    $('neu').hidden = true;
  }
  if (ausgabe.id === ausgaben[0] && ausstehend) {
    ausstehend = false;
    if ($('lage').textContent === NOCH_NICHT) setzeHinweis('lage', '');
  }
  gezeigt = ausgabe;
  zeigeTitelseite(ausgabe);
  zeigeThema(ausgabe, bereich);
  fuelleAuswahl();
  $('ausgaben').value = ausgabe.id;
  zeigeZustand('inhalt');
  pruefeAlter();
}

/** Neueste gespeicherte Ausgabe, falls die neueste nicht erreichbar ist. Null, wenn keine lesbar ist. */
async function holeErsatz() {
  for (const id of await gespeicherteAusgaben()) {
    try {
      return await ladeAusgabe(schluessel, id);
    } catch { /* die nächste */ }
  }
  return null;
}

async function oeffneAusgabe(id, { sonstGespeicherte = false } = {}) {
  const nummer = ++laufend;
  $('ausgaben').value = id;
  setzeHinweis('lage', 'Ausgabe wird geladen');
  try {
    const ausgabe = await ladeAusgabe(schluessel, id);
    if (nummer !== laufend) return;
    ersatz = null;
    // Von selbst geholt, während jemand liest: die Seite dahinter bleibt stehen, der Knopf bietet die neue an.
    if (sonstGespeicherte && istLeserOffen() && gezeigt && gezeigt.id !== ausgabe.id) {
      wartende = ausgabe;
      $('neu').hidden = false;
      fuelleAuswahl();
      $('ausgaben').value = gezeigt.id;
    } else {
      zeigeAusgabe(ausgabe);
    }
    setzeHinweis('lage', '');
  } catch (e) {
    const andere = sonstGespeicherte && e.code === 'KEINE_VERBINDUNG' ? await holeErsatz() : null;
    if (nummer !== laufend) return;
    const meldung = meldungZu(e);
    if (andere) {
      ersatz = andere.id;
      zeigeAusgabe(andere);
      setzeHinweis('lage', 'Es gibt eine neuere Ausgabe, sie ist ohne Verbindung nicht ladbar. '
        + 'Das ist die neueste gespeicherte.');
    } else if (gezeigt) {
      $('ausgaben').value = gezeigt.id; // die bisherige bleibt stehen
      setzeHinweis('lage', `${ausgabeName(id)}: ${meldung[1]}`);
    } else {
      zeigeMeldung(meldung);
      return;
    }
  }
  if (!istLeserOffen()) scrollTo(0, 0);
}

async function oeffneNeueste() {
  await oeffneAusgabe(ausgaben[0], { sonstGespeicherte: true });
  if (gezeigt) halteAusgabenBereit(); // läuft nebenher
}

/** Eine App am Home-Bildschirm bleibt oft tagelang offen. Beim Zurückkehren nach einer neueren Ausgabe sehen.
 *  Ohne Verbindung bleibt still alles, wie es ist. */
async function siehNach(sofort = false) {
  if (document.visibilityState !== 'visible' || !gezeigt || imHintergrund) return;
  pruefeAlter();
  if (!sofort && !ersatz && !ausstehend && Date.now() - zuletztGeprueft < NEU_PRUEFEN_NACH) return;
  zuletztGeprueft = Date.now();
  sucheNeueVersion();
  try {
    const neu = await ladeAusgaben();
    const nachholen = ausstehend || Boolean(wartende && wartende.id !== neu[0]);
    if (offline || (neu.join() === ausgaben.join() && !ersatz && !nachholen)) {
      pruefeAlter();
      return;
    }
    if (nachholen) { // die neueste fehlte beim letzten Mal oder der Knopf wäre veraltet: erneut versuchen
      uebernimmListe(neu);
      await holeNeueste(laufend, gezeigt.id);
      return;
    }
    const gewaehlt = $('ausgaben').value;
    const warNeueste = ersatz || gewaehlt === ausgaben[0];
    ausgaben = neu;
    if (warNeueste || !neu.includes(gewaehlt)) {
      await oeffneNeueste();
    } else {
      fuelleAuswahl();
      $('ausgaben').value = gewaehlt;
      halteAusgabenBereit();
    }
  } catch { /* beim nächsten Mal */ }
}

// ---------------------------------------------------------------- Zugangswort

function zeigeEingabe(hinweis) {
  setzeHinweis('lage', '');
  meldeWort(hinweis, false);
  zeigeZustand('start');
}

function meldeWort(text, falsch) {
  $('wort-meldung').textContent = text;
  if (falsch) {
    $('wort').setAttribute('aria-invalid', 'true');
    $('wort').focus();
  } else {
    $('wort').removeAttribute('aria-invalid');
  }
}

function setzeWortSichtbar(sichtbar) {
  $('wort').type = sichtbar ? 'text' : 'password';
  $('zeigen').textContent = sichtbar ? 'Verbergen' : 'Zeigen';
}

async function sendeWort(ereignis) {
  ereignis.preventDefault();
  if (prueftWort) return;
  if (!$('wort').value.trim()) {
    meldeWort('Bitte das Zugangswort eingeben.', true);
    return;
  }
  prueftWort = true;
  $('oeffnen').setAttribute('aria-disabled', 'true');
  $('oeffnen').textContent = 'Wird geprüft';
  meldeWort('Das dauert einen Moment.', false);
  try {
    schluessel = await pruefeWort(schluesselDatei, $('wort').value);
    $('wort').value = '';
    setzeWortSichtbar(false);
    const gemerkt = await merkeSchluessel(schluessel);
    await zeigeNachrichten();
    if (gezeigt) $('inhalt').focus({ preventScroll: true });
    if (gezeigt && !gemerkt) {
      setzeHinweis('lage', 'Dieser Browser kann den Zugang nicht speichern. Beim nächsten Öffnen ist das Zugangswort wieder nötig.');
    }
  } catch (e) {
    if (e.code === 'FALSCHES_ZUGANGSWORT') meldeWort('Das Zugangswort stimmt nicht. Bitte noch einmal eingeben.', true);
    else zeigeMeldung(meldungZu(e));
  } finally {
    prueftWort = false;
    $('oeffnen').removeAttribute('aria-disabled');
    $('oeffnen').textContent = 'Öffnen';
  }
}

// ---------------------------------------------------------------- Start

async function zeigeNachrichten(liste = ladeAusgaben()) {
  zeigeZustand('laden');
  setzeHinweis('lage', 'Ausgabe wird geladen');
  try {
    ausgaben = await liste;
    zuletztGeprueft = Date.now();
    fuelleAuswahl();
    await oeffneNeueste();
  } catch (e) {
    zeigeMeldung(meldungZu(e));
  }
}

/** Zeigt die neueste lesbare Ausgabe aus dem Gerätespeicher sofort, ohne auf das Netz zu warten.
 *  Ergibt false, wenn es nichts Brauchbares gibt: dann läuft der normale Start über das Netz. */
async function zeigeGespeicherte(gespeichert) {
  const datei = await leseGespeichert('schluessel');
  if (!datei || !await passt(gespeichert, datei)) return false;
  const ids = await gespeicherteAusgaben();
  for (const id of ids) {
    try {
      const paket = await leseGespeichert(id);
      if (!paket) continue;
      const ausgabe = await oeffnePaket(gespeichert, id, paket);
      schluessel = gespeichert;
      schluesselDatei = datei;
      ausgaben = ids;
      imHintergrund = true;
      zeigeAusgabe(ausgabe);
      setzeHinweis('lage', '');
      aktualisiereOfflineStand();
      return true;
    } catch { /* kaputter Eintrag: die nächste */ }
  }
  return false;
}

/** Ändert die Liste der Ausgaben nur, wenn sie sich wirklich ändert. Sonst flackert die Auswahl. */
function uebernimmListe(neu) {
  ersatz = gezeigt && !neu.includes(gezeigt.id) ? gezeigt.id : null;
  if (neu.join() === ausgaben.join() && !ersatz) return;
  const gewaehlt = $('ausgaben').value;
  ausgaben = neu;
  fuelleAuswahl();
  $('ausgaben').value = gewaehlt;
}

/** Schaut nach der ersten Anzeige im Hintergrund nach einer neueren Ausgabe. Wer noch oben steht und nichts
 *  angerührt hat, bekommt sie sofort. Allen anderen bietet ein Knopf sie an. Fehler bleiben still. */
async function pruefeImHintergrund() {
  const nummer = laufend;
  const startId = gezeigt.id;
  try {
    const [datei, neu] = await Promise.all([ladeSchluesselDatei(), ladeAusgaben()]); // gleichzeitig
    if (!await passt(schluessel, datei)) {
      schluessel = null;
      schluesselDatei = datei;
      gezeigt = null;
      imHintergrund = false;
      laufend++; // eine noch ladende, gewählte Ausgabe darf die Eingabe nicht mehr überschreiben
      wartende = null;
      ausstehend = false;
      $('neu').hidden = true;
      zeigeEingabe(GEAENDERT);
      return;
    }
    schluesselDatei = datei;
    zuletztGeprueft = Date.now();
    uebernimmListe(neu);
    await holeNeueste(nummer, startId);
  } catch { /* ohne Netz bleibt die gespeicherte Ausgabe stehen */ } finally {
    imHintergrund = false;
    if (gezeigt) {
      pruefeAlter();
      halteAusgabenBereit(); // läuft nebenher
    }
  }
}

/** Plant einen neuen Versuch, solange die neueste Ausgabe aussteht. */
function planeNachholen() {
  if (!ausstehend || nachholUhr) return;
  nachholUhr = setTimeout(() => {
    nachholUhr = null;
    siehNach(true);
  }, NACHHOLEN_NACH);
}

/** Lädt ausgaben[0], wenn sie nicht gezeigt wird. Wer noch oben steht und nichts angerührt hat, bekommt sie sofort,
 *  allen anderen bietet ein Knopf sie an. Scheitert das Laden, bleibt sie vorgemerkt und wird später erneut versucht. */
async function holeNeueste(nummer, startId) {
  const id = ausgaben[0];
  const frage = { gezeigtId: gezeigt?.id, neuesteId: id, wartendeId: wartende?.id };
  if (neuesteAktion(frage) === 'nichts') {
    ausstehend = false;
    return;
  }
  ausstehend = true;
  let neue;
  try {
    neue = await ladeAusgabe(schluessel, id);
  } catch {
    if (!$('lage').textContent || $('lage').textContent === NOCH_NICHT) setzeHinweis('lage', NOCH_NICHT);
    planeNachholen();
    return;
  }
  if (!schluessel || !gezeigt || id !== ausgaben[0]) return; // inzwischen überholt
  ausstehend = false;
  if ($('lage').textContent === NOCH_NICHT) setzeHinweis('lage', '');
  const unberuehrt = laufend === nummer && gezeigt.id === startId && !beruehrt && window.scrollY < 2;
  if (neuesteAktion({ ...frage, geladen: true, unberuehrt }) === 'wechseln') {
    laufend++;
    ersatz = null;
    zeigeAusgabe(neue);
  } else if (neuesteAktion({ ...frage, geladen: true }) === 'knopf') {
    wartende = neue;
    $('neu').hidden = false;
  }
  if (!imHintergrund) halteAusgabenBereit();
}

/** Der Knopf zeigt immer die neueste Ausgabe. Ist die wartende schon überholt, wird die neueste geladen. */
function zeigeWartende() {
  if (!wartende) return;
  setzeHinweis('lage', '');
  if (wartende.id === ausgaben[0]) {
    laufend++;
    ersatz = null;
    zeigeAusgabe(wartende);
    if (!istLeserOffen()) scrollTo(0, 0);
    halteAusgabenBereit();
    return;
  }
  wartende = null;
  $('neu').hidden = true;
  oeffneNeueste();
}

async function starte() {
  zeigeZustand('laden');
  setzeHinweis('lage', 'Wird geladen');
  try {
    const gespeichert = schluessel ?? await liesSchluessel();
    if (gespeichert && await zeigeGespeicherte(gespeichert)) {
      pruefeImHintergrund();
      return;
    }
    const liste = gespeichert ? ladeAusgaben() : null; // gleichzeitig, spart bei schlechtem Netz Sekunden
    liste?.catch(() => {}); // den Fehler meldet zeigeNachrichten
    schluesselDatei = await ladeSchluesselDatei();
    if (gespeichert && await passt(gespeichert, schluesselDatei)) {
      schluessel = gespeichert;
      await zeigeNachrichten(liste);
    } else {
      schluessel = null;
      zeigeEingabe(gespeichert ? 'Das Zugangswort wurde geändert. Bitte das neue eingeben.' : '');
    }
  } catch (e) {
    zeigeMeldung(meldungZu(e));
  }
}

/** Notizen gehen immer, auch ohne Zugangswort und ohne Ausgabe. */
function starteNotizen() {
  let speicher;
  try {
    speicher = window.localStorage;
  } catch { /* gesperrt: steht dann im Fenster der Notizen */ }
  baueNotizen({ speicher: notizenSpeicher(speicher), dokument: document });
}

const kannEntschluesseln = () => Boolean(globalThis.crypto?.subtle)
  && 'CompressionStream' in globalThis && 'DecompressionStream' in globalThis;

starteNotizen();
const alsApp = () => navigator.standalone === true || Boolean(matchMedia?.('(display-mode: standalone)').matches);
$('ios-hinweis').hidden = !istIosImBrowser({ userAgent: navigator.userAgent, platform: navigator.platform,
  beruehrungen: navigator.maxTouchPoints, alsApp: alsApp() });

if (kannEntschluesseln()) {
  for (const art of ['pointerdown', 'keydown', 'touchstart', 'wheel']) {
    document.addEventListener(art, () => { beruehrt = true; }, { capture: true, passive: true });
  }
  richteReiterEin();
  richteLeserEin(oeffneArtikel);
  baueFilter((gewaehlt) => {
    bereich = gewaehlt;
    return zeigeThema(gezeigt, bereich);
  });
  $('formular').addEventListener('submit', sendeWort);
  $('zeigen').addEventListener('click', () => setzeWortSichtbar($('wort').type === 'password'));
  $('nochmal').addEventListener('click', starte);
  $('neu-knopf').addEventListener('click', zeigeWartende);
  $('ausgaben').addEventListener('change', (e) => oeffneAusgabe(e.target.value));
  document.addEventListener('visibilitychange', () => siehNach());
  meldeHerkunft(setzeOffline);
  starteOffline({ beiOffline: (istOffline) => {
    setzeOffline(istOffline);
    if (!istOffline) {
      siehNach(true).then(() => { if (gezeigt) halteAusgabenBereit(); });
    }
  } });
  starte();
} else {
  zeigeMeldung(MELDUNGEN.ALTER_BROWSER, false);
}
