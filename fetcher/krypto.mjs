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

function schreibeAtomar(ziel, text) {
  const tmp = path.join(path.dirname(ziel), `.tmp-${process.pid}-${Date.now()}.json`);
  try {
    fs.writeFileSync(tmp, text, { flag: 'wx' });
    fs.renameSync(tmp, ziel);
  } catch (e) {
    fs.rmSync(tmp, { force: true });
    throw e;
  }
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

/** Verschlüsselte Ausgabe aus app/data, oder null, wenn sie beschädigt ist. */
async function oeffne(key, daten, kennung) {
  try {
    return await entschluessle(key, JSON.parse(fs.readFileSync(path.join(daten, datei(kennung)), 'utf8')), kennung);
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
  for (const kennung of ausgabenIn(daten)) {
    const objekt = await oeffne(key, daten, kennung);
    if (objekt === null) {
      schlecht++;
      console.error(`${datei(kennung)} ist beschädigt, übersprungen`);
      continue;
    }
    fs.mkdirSync(ausgabe, { recursive: true });
    schreibeAtomar(path.join(ausgabe, datei(kennung)), JSON.stringify(objekt, null, 1) + '\n');
    gut++;
  }
  console.log(`Entschlüsselt: ${gut}, beschädigt: ${schlecht}`);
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

  // Erst alles im Speicher vorbereiten, dann schreiben.
  const schreiben = new Map();
  const loeschen = [];
  const index = [];
  let unveraendert = 0;
  let lesbar = 0;
  for (const kennung of new Set([...klar, ...alt])) {
    const neu = klar.includes(kennung) ? liesKlar(ausgabe, kennung) : null;
    const bisher = alt.includes(kennung) ? await oeffne(key, daten, kennung) : null;
    if (neu !== null) {
      lesbar++;
      index.push(kennung);
      if (bisher !== null && isDeepStrictEqual(neu, bisher)) unveraendert++;
      else schreiben.set(kennung, await verschluessle(key, neu, kennung));
      continue;
    }
    if (klar.includes(kennung)) console.error(`${datei(kennung)} ist nicht lesbar, nicht verschlüsselt`);
    if (bisher === null) {
      if (alt.includes(kennung)) console.error(`${datei(kennung)} ist beschädigt, bleibt liegen`);
    } else if (klar.includes(kennung)) index.push(kennung); // alte Fassung gilt weiter
    else loeschen.push(kennung);
  }
  if (!lesbar) throw new Abbruch('Keine Ausgabe ist lesbar, nichts geändert');

  fs.mkdirSync(daten, { recursive: true });
  if (neueDatei) schreibeAtomar(path.join(daten, SCHLUESSELDATEI), JSON.stringify(neueDatei, null, 1) + '\n');
  for (const [kennung, paket] of schreiben) schreibeAtomar(path.join(daten, datei(kennung)), JSON.stringify(paket) + '\n');
  for (const kennung of loeschen) fs.unlinkSync(path.join(daten, datei(kennung)));
  schreibeAtomar(path.join(daten, 'index.json'), JSON.stringify({ ausgaben: index.sort().reverse() }, null, 1) + '\n');
  console.log(`Verschlüsselt: ${schreiben.size}, unverändert: ${unveraendert}, gelöscht: ${loeschen.length}`);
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
  const ausgabe = path.resolve(auf.values.ausgabe ?? path.join(WURZEL, 'ausgabe'));
  const daten = path.resolve(auf.values.daten ?? path.join(WURZEL, 'app', 'data'));
  if (path.relative(ausgabe, daten) === '') throw new Abbruch('Beide Ordner sind gleich');
  return () => befehle[name]({ ausgabe, daten });
}

try {
  await liesAufruf()();
} catch (e) {
  // Bei unerwarteten Fehlern nur die Art nennen (z. B. EACCES), nie den Text.
  console.error(`Fehler: ${e instanceof Abbruch ? e.message : `unerwartet (${e?.code ?? e?.name ?? 'unbekannt'})`}`);
  process.exitCode = 1;
}
