// Ausgaben ver- und entschlüsseln, vor und nach fetcher/main.py. Nur Node 24, keine Pakete.
//
//   node fetcher/krypto.mjs entschluesseln   app/data/ nach ausgabe/
//   node fetcher/krypto.mjs verschluesseln   ausgabe/ nach app/data/
//   Andere Ordner: --ausgabe ORDNER, --daten ORDNER
//
// Das Zugangswort kommt nur aus der Umgebungsvariable ZUGANGSWORT. Das Protokoll enthält nur Zahlen und
// Dateinamen. Fehlertexte von Node werden nie ausgegeben, weil sie Inhalte oder Argumente zitieren können.
// Exit 0: erledigt oder nichts zu tun. Exit 1: Abbruch.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { isDeepStrictEqual, parseArgs } from 'node:util';
import { KENNUNG_PRUEFUNG, RUNDEN, SALT_BYTES, entschluessle, normalisiere, pruefeWort, schluessel,
  verschluessle } from '../app/js/krypto.js';

const WURZEL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SCHLUESSELDATEI = 'schluessel.json';
const AUFBEWAHREN_TAGE = 7; // wie in fetcher/ausgabe.py
const MIN_WOERTER = 5;
const MIN_BUCHSTABEN = 3;

/** Abbruch mit einem Text, der gefahrlos ins Protokoll darf. */
class Abbruch extends Error {}

const datei = (kennung) => `${kennung}.json`;

function istAusgabe(name) {
  const m = /^(\d{4}-\d{2}-\d{2})-(?:08|14|20)\.json$/.exec(name);
  if (!m) return false;
  const tag = new Date(`${m[1]}T00:00:00Z`);
  return !Number.isNaN(tag.getTime()) && tag.toISOString().startsWith(m[1]);
}

/** Kennungen aller Ausgaben im Ordner, neueste zuerst. Nur echte Dateien mit passendem Namen. */
function ausgabenIn(ordner) {
  if (!fs.existsSync(ordner)) return [];
  return fs.readdirSync(ordner, { withFileTypes: true })
    .filter((e) => e.isFile() && istAusgabe(e.name)).map((e) => e.name.slice(0, -5)).sort().reverse();
}

/** Mit `neu` wird eine vorhandene Datei nie ersetzt, sondern EEXIST geworfen. */
function schreibeAtomar(ziel, text, { neu = false } = {}) {
  const tmp = path.join(path.dirname(ziel), `.tmp-${process.pid}-${Date.now()}.json`);
  try {
    fs.writeFileSync(tmp, text, { flag: 'wx' });
    if (neu) fs.linkSync(tmp, ziel);
    else fs.renameSync(tmp, ziel);
  } finally {
    fs.rmSync(tmp, { force: true });
  }
}

/** Reste abgebrochener Läufe. Fehler beim Löschen stoppen nichts. */
function raeumeZwischendateien(ordner) {
  for (const e of fs.readdirSync(ordner, { withFileTypes: true })) {
    if (!e.isFile() || !/^\.tmp-.*\.json$/.test(e.name)) continue;
    try {
      fs.unlinkSync(path.join(ordner, e.name));
    } catch { /* beim nächsten Lauf */ }
  }
}

/** Erster Tag, der noch aufbewahrt wird, gerechnet ab dem Tag der neuesten Ausgabe (wie `_aufraeumen`). */
function aeltesterTag(neueste) {
  const tag = new Date(`${neueste.slice(0, 10)}T00:00:00Z`);
  tag.setUTCDate(tag.getUTCDate() - AUFBEWAHREN_TAGE);
  return tag.toISOString().slice(0, 10);
}

function zugangswort() {
  const wort = process.env.ZUGANGSWORT ?? '';
  if (!normalisiere(wort)) throw new Abbruch('Umgebungsvariable ZUGANGSWORT fehlt');
  return wort;
}

function istStark(wort) {
  const gezaehlt = normalisiere(wort).split(' ').filter((w) => (w.match(/\p{L}/gu) ?? []).length >= MIN_BUCHSTABEN);
  return new Set(gezaehlt).size >= MIN_WOERTER;
}

/** Schlüssel zur vorhandenen Schlüsseldatei, oder null, wenn es noch keine gibt. */
async function vorhandenerSchluessel(daten, wort) {
  const pfad = path.join(daten, SCHLUESSELDATEI);
  if (!fs.existsSync(pfad)) {
    if (ausgabenIn(daten).length) throw new Abbruch(`${SCHLUESSELDATEI} fehlt, aber es gibt verschlüsselte Ausgaben`);
    return null;
  }
  try {
    return await pruefeWort(JSON.parse(fs.readFileSync(pfad, 'utf8')), wort);
  } catch (e) {
    if (e.code === 'FALSCHES_ZUGANGSWORT') throw new Abbruch('falsches Zugangswort');
    throw new Abbruch(`${SCHLUESSELDATEI} ist nicht lesbar oder beschädigt`);
  }
}

async function neuerSchluessel(wort) {
  if (!istStark(wort)) {
    throw new Abbruch(`Zugangswort ist zu schwach: mindestens ${MIN_WOERTER} verschiedene Wörter `
      + `mit je mindestens ${MIN_BUCHSTABEN} Buchstaben`);
  }
  const salt = crypto.getRandomValues(new Uint8Array(SALT_BYTES));
  const key = await schluessel(wort, salt);
  const pruefung = await verschluessle(key, 'newsapp', KENNUNG_PRUEFUNG);
  return { key, inhalt: { v: 1, salt: Buffer.from(salt).toString('base64'), runden: RUNDEN, pruefung } };
}

function istPaket(x) {
  const base64 = (t) => typeof t === 'string' && /^[A-Za-z0-9+/]*={0,2}$/.test(t);
  return x !== null && typeof x === 'object' && Object.keys(x).sort().join() === 'daten,iv,v'
    && Number.isInteger(x.v) && base64(x.iv) && base64(x.daten);
}

/** Alle Pakete aus app/data: Kennung zu Paket. Hat eine Datei nicht die Form eines Pakets, ist sie vielleicht
 *  lesbarer Klartext in einem öffentlichen Ordner: Abbruch, damit sie nicht mit veröffentlicht wird. */
function liesPakete(daten) {
  return new Map(ausgabenIn(daten).map((kennung) => {
    let paket = null;
    try {
      paket = JSON.parse(fs.readFileSync(path.join(daten, datei(kennung)), 'utf8'));
    } catch { /* unten gemeldet */ }
    if (!istPaket(paket)) throw new Abbruch(`${datei(kennung)} ist keine verschlüsselte Ausgabe, nichts geschrieben`);
    return [kennung, paket];
  }));
}

/** Inhalt des Pakets, oder null, wenn es beschädigt ist. */
async function oeffne(key, paket, kennung) {
  try {
    return await entschluessle(key, paket, kennung);
  } catch {
    return null;
  }
}

/** Lesbare Ausgabe, oder null, wenn sie ungültig ist oder unter falschem Namen liegt. */
function liesKlar(ordner, kennung) {
  try {
    const objekt = JSON.parse(fs.readFileSync(path.join(ordner, datei(kennung)), 'utf8'));
    return objekt?.id === kennung ? objekt : null;
  } catch {
    return null;
  }
}

async function entschluesseln({ ausgabe, daten }) {
  const wort = zugangswort();
  const key = await vorhandenerSchluessel(daten, wort);
  if (!key) {
    console.log('Noch keine verschlüsselten Ausgaben, nichts zu tun');
    return;
  }
  let gut = 0;
  let schlecht = 0;
  let ueberschrieben = 0;
  for (const [kennung, paket] of liesPakete(daten)) {
    const objekt = await oeffne(key, paket, kennung);
    if (objekt === null) {
      schlecht++;
      console.error(`${datei(kennung)} ist beschädigt, übersprungen`);
      continue;
    }
    fs.mkdirSync(ausgabe, { recursive: true });
    const ziel = path.join(ausgabe, datei(kennung));
    const text = JSON.stringify(objekt, null, 1) + '\n';
    if (fs.existsSync(ziel) && fs.readFileSync(ziel, 'utf8') !== text) ueberschrieben++;
    schreibeAtomar(ziel, text);
    gut++;
  }
  console.log(`Entschlüsselt: ${gut}, beschädigt: ${schlecht}, überschrieben: ${ueberschrieben}`);
}

async function verschluesseln({ ausgabe, daten }) {
  const wort = zugangswort();
  const klar = ausgabenIn(ausgabe);
  const alt = ausgabenIn(daten);
  if (!klar.length) {
    if (alt.length) throw new Abbruch('Keine lesbaren Ausgaben gefunden, es wird nichts gelöscht');
    console.log('Keine Ausgaben vorhanden, nichts zu tun');
    return;
  }
  let key = await vorhandenerSchluessel(daten, wort);
  let neueDatei = null;
  if (!key) ({ key, inhalt: neueDatei } = await neuerSchluessel(wort));
  const pakete = liesPakete(daten);

  // Erst alles im Speicher vorbereiten, dann schreiben.
  const schreiben = new Map();
  const nichtInAusgabe = []; // verschlüsselt und lesbar, aber ohne Gegenstück in ausgabe/
  const index = [];
  let unveraendert = 0;
  let neueste = ''; // neueste lesbare Ausgabe in ausgabe/
  for (const kennung of new Set([...klar, ...pakete.keys()])) {
    const neu = klar.includes(kennung) ? liesKlar(ausgabe, kennung) : null;
    const bisher = pakete.has(kennung) ? await oeffne(key, pakete.get(kennung), kennung) : null;
    if (neu !== null) {
      if (kennung > neueste) neueste = kennung;
      index.push(kennung);
      if (bisher !== null && isDeepStrictEqual(neu, bisher)) unveraendert++;
      else schreiben.set(kennung, await verschluessle(key, neu, kennung));
      continue;
    }
    if (klar.includes(kennung)) console.error(`${datei(kennung)} ist nicht lesbar, nicht verschlüsselt`);
    if (bisher === null) {
      if (pakete.has(kennung)) console.error(`${datei(kennung)} ist beschädigt, bleibt liegen`);
    } else if (klar.includes(kennung)) index.push(kennung); // alte Fassung gilt weiter
    else nichtInAusgabe.push(kennung);
  }
  if (!neueste) throw new Abbruch('Keine Ausgabe ist lesbar, nichts geändert');
  // Nur Abgelaufenes löschen. Fehlt eine jüngere Ausgabe, lief `entschluesseln` nicht oder nicht bis zum Ende.
  const grenze = aeltesterTag(neueste);
  const fehlend = nichtInAusgabe.filter((kennung) => kennung.slice(0, 10) >= grenze);
  if (fehlend.length) {
    throw new Abbruch(`In ausgabe/ fehlen: ${fehlend.sort().join(', ')}. Nichts geändert, zuerst entschluesseln ausführen`);
  }

  fs.mkdirSync(daten, { recursive: true });
  if (neueDatei) {
    try {
      schreibeAtomar(path.join(daten, SCHLUESSELDATEI), JSON.stringify(neueDatei, null, 1) + '\n', { neu: true });
    } catch (e) {
      if (e.code === 'EEXIST') throw new Abbruch(`${SCHLUESSELDATEI} wurde gerade von einem anderen Lauf angelegt`);
      throw e;
    }
  }
  raeumeZwischendateien(daten); // erst hier: Abbrüche ändern nichts, und nur der Lauf mit gültigem Schlüssel räumt auf
  for (const [kennung, paket] of schreiben) schreibeAtomar(path.join(daten, datei(kennung)), JSON.stringify(paket) + '\n');
  for (const kennung of nichtInAusgabe) fs.unlinkSync(path.join(daten, datei(kennung)));
  schreibeAtomar(path.join(daten, 'index.json'), JSON.stringify({ ausgaben: index.sort().reverse() }, null, 1) + '\n');
  console.log(`Verschlüsselt: ${schreiben.size}, unverändert: ${unveraendert}, gelöscht: ${nichtInAusgabe.length}`);
}

/** Echter Pfad ohne Links. Was noch nicht existiert, wird an den nächsten vorhandenen Ordner angehängt. */
function echterPfad(pfad) {
  try {
    return fs.realpathSync.native(pfad);
  } catch (e) {
    const oben = path.dirname(pfad);
    if (e.code !== 'ENOENT' || oben === pfad || fs.lstatSync(pfad, { throwIfNoEntry: false })) {
      throw new Abbruch('Ein Ordner ist nicht erreichbar');
    }
    return path.join(echterPfad(oben), path.basename(pfad));
  }
}

function liegtIn(innen, aussen) {
  const weg = path.relative(aussen, innen);
  return weg !== '..' && !weg.startsWith(`..${path.sep}`) && !path.isAbsolute(weg);
}

function liesAufruf() {
  const befehle = { entschluesseln, verschluesseln };
  let auf;
  try {
    auf = parseArgs({ allowPositionals: true, options: { ausgabe: { type: 'string' }, daten: { type: 'string' } } });
  } catch {
    auf = { positionals: [] };
  }
  const [name] = auf.positionals;
  if (auf.positionals.length !== 1 || !Object.hasOwn(befehle, name)) {
    throw new Abbruch('Aufruf: node fetcher/krypto.mjs entschluesseln|verschluesseln [--ausgabe ORDNER] [--daten ORDNER]');
  }
  const ausgabe = echterPfad(path.resolve(auf.values.ausgabe ?? path.join(WURZEL, 'ausgabe')));
  const daten = echterPfad(path.resolve(auf.values.daten ?? path.join(WURZEL, 'app', 'data')));
  if (liegtIn(ausgabe, daten) || liegtIn(daten, ausgabe)) {
    throw new Abbruch('Die beiden Ordner sind gleich oder liegen ineinander');
  }
  return () => befehle[name]({ ausgabe, daten });
}

try {
  await liesAufruf()();
} catch (e) {
  // Bei unerwarteten Fehlern nur die Art nennen (z. B. EACCES), nie den Text.
  console.error(`Fehler: ${e instanceof Abbruch ? e.message : `unerwartet (${e?.code ?? e?.name ?? 'unbekannt'})`}`);
  process.exitCode = 1;
}
