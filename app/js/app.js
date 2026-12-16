// Ablauf der App: Schlüssel holen oder erfragen, Ausgaben laden, anzeigen.
import { pruefeWort } from './krypto.js';
import { ALLE, ausgabeName, istVeraltet } from './logik.js';
import { ladeAusgabe, ladeAusgaben, ladeSchluesselDatei, passt } from './daten.js';
import { liesSchluessel, merkeSchluessel } from './speicher.js';
import { baueFilter, richteReiterEin, zeigeInhalt, zeigeThema, zeigeTitelseite } from './ansicht.js';

const $ = (id) => document.getElementById(id);
const NEU_PRUEFEN_NACH = 5 * 60_000;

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
let bereich = ALLE;
let laufend = 0; // Nummer des letzten Ladevorgangs, ältere Antworten werden verworfen
let zuletztGeprueft = 0;
let prueftWort = false;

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

function fuelleAuswahl() {
  $('ausgaben').replaceChildren(...ausgaben.map((id) => new Option(ausgabeName(id), id)));
  $('stand').hidden = false;
}

/** Nur die neueste Ausgabe kann veraltet sein. Eine frühere hat man selbst gewählt. */
function pruefeAlter() {
  const alt = gezeigt && gezeigt.id === ausgaben[0] && istVeraltet(gezeigt.erstellt, new Date());
  setzeHinweis('veraltet', alt ? 'Diese Ausgabe ist älter als 14 Stunden. Eine neuere gibt es noch nicht.' : '');
}

async function oeffneAusgabe(id) {
  const nummer = ++laufend;
  $('ausgaben').value = id;
  setzeHinweis('lage', 'Ausgabe wird geladen');
  try {
    const ausgabe = await ladeAusgabe(schluessel, id);
    if (nummer !== laufend) return;
    gezeigt = ausgabe;
    zeigeTitelseite(ausgabe);
    zeigeThema(ausgabe, bereich);
    setzeHinweis('lage', '');
    zeigeZustand('inhalt');
    pruefeAlter();
  } catch (e) {
    if (nummer !== laufend) return;
    const meldung = meldungZu(e);
    if (!gezeigt) {
      zeigeMeldung(meldung);
      return;
    }
    $('ausgaben').value = gezeigt.id; // die bisherige bleibt stehen
    setzeHinweis('lage', `${ausgabeName(id)}: ${meldung[1]}`);
  }
  scrollTo(0, 0);
}

/** Eine App am Home-Bildschirm bleibt oft tagelang offen. Beim Zurückkehren nach einer neueren Ausgabe sehen.
 *  Ohne Verbindung bleibt still alles, wie es ist. */
async function siehNach() {
  if (document.visibilityState !== 'visible' || !gezeigt) return;
  pruefeAlter();
  if (Date.now() - zuletztGeprueft < NEU_PRUEFEN_NACH) return;
  zuletztGeprueft = Date.now();
  try {
    const neu = await ladeAusgaben();
    if (neu.join() === ausgaben.join()) return;
    const gewaehlt = $('ausgaben').value;
    const warNeueste = gewaehlt === ausgaben[0];
    ausgaben = neu;
    fuelleAuswahl();
    if (warNeueste || !neu.includes(gewaehlt)) await oeffneAusgabe(neu[0]);
    else $('ausgaben').value = gewaehlt;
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

async function zeigeNachrichten() {
  zeigeZustand('laden');
  setzeHinweis('lage', 'Ausgabe wird geladen');
  try {
    ausgaben = await ladeAusgaben();
    zuletztGeprueft = Date.now();
    fuelleAuswahl();
    await oeffneAusgabe(ausgaben[0]);
  } catch (e) {
    zeigeMeldung(meldungZu(e));
  }
}

async function starte() {
  zeigeZustand('laden');
  setzeHinweis('lage', 'Wird geladen');
  try {
    const gespeichert = schluessel ?? await liesSchluessel();
    schluesselDatei = await ladeSchluesselDatei();
    if (gespeichert && await passt(gespeichert, schluesselDatei)) {
      schluessel = gespeichert;
      await zeigeNachrichten();
    } else {
      schluessel = null;
      zeigeEingabe(gespeichert ? 'Das Zugangswort wurde geändert. Bitte das neue eingeben.' : '');
    }
  } catch (e) {
    zeigeMeldung(meldungZu(e));
  }
}

const kannEntschluesseln = () => Boolean(globalThis.crypto?.subtle)
  && 'CompressionStream' in globalThis && 'DecompressionStream' in globalThis;

if (kannEntschluesseln()) {
  richteReiterEin();
  baueFilter((gewaehlt) => {
    bereich = gewaehlt;
    return zeigeThema(gezeigt, bereich);
  });
  $('formular').addEventListener('submit', sendeWort);
  $('zeigen').addEventListener('click', () => setzeWortSichtbar($('wort').type === 'password'));
  $('nochmal').addEventListener('click', starte);
  $('ausgaben').addEventListener('change', (e) => oeffneAusgabe(e.target.value));
  document.addEventListener('visibilitychange', siehNach);
  starte();
} else {
  zeigeMeldung(MELDUNGEN.ALTER_BROWSER, false);
}
