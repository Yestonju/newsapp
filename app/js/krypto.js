// Verschlüsselung der Ausgaben, gemeinsam für Browser und Node 24. Nur WebCrypto und CompressionStream.
//
// Schlüssel: PBKDF2-SHA-256 aus dem Zugangswort. Paket: {v, iv, daten}, Base64. Inhalt: JSON, gzip, AES-256-GCM.
// Die Kennung (z. B. "2026-12-16-08") ist mitgesichert: Ein Paket unter falschem Namen lässt sich nicht öffnen.

export const RUNDEN = 600_000;
/** Kennung des Prüfwerts in schluessel.json. */
export const KENNUNG_PRUEFUNG = 'schluessel';
export const SALT_BYTES = 16;
const VERSION = 1;
const MAX_RUNDEN = 10_000_000; // schützt vor endlosem Rechnen bei einer defekten Datei
const IV_BYTES = 12;
const SIEGEL_BYTES = 16;

/** Fehler mit `code`: 'FALSCHES_ZUGANGSWORT' oder 'BESCHAEDIGT'. Der Text enthält nie Inhalte. */
export class KryptoFehler extends Error {
  constructor(code, text) {
    super(text);
    this.name = 'KryptoFehler';
    this.code = code;
  }
}
const beschaedigt = (text) => new KryptoFehler('BESCHAEDIGT', text);
const falschesWort = () => new KryptoFehler('FALSCHES_ZUGANGSWORT', 'falsches Zugangswort');

function zuBase64(bytes) {
  let text = '';
  for (let i = 0; i < bytes.length; i += 0x8000) text += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(text);
}

function ausBase64(text) {
  if (typeof text !== 'string') throw beschaedigt('Daten sind beschädigt');
  try {
    return Uint8Array.from(atob(text), (z) => z.charCodeAt(0));
  } catch {
    throw beschaedigt('Daten sind beschädigt');
  }
}

async function durch(bytes, umwandler) {
  const strom = new Blob([bytes]).stream().pipeThrough(umwandler);
  return new Uint8Array(await new Response(strom).arrayBuffer());
}

/** Gleicht Schreibweisen an: Handys ändern Großschreibung, Leerzeichen und Striche von selbst. */
export function normalisiere(wort) {
  return wort.normalize('NFKC').toLowerCase().replace(/[\s\p{Pd}−]+/gu, ' ').trim();
}

/** Leitet den nicht auslesbaren Schlüssel ab. `salt` als Uint8Array. Weniger als 600.000 Runden gibt es nicht. */
export async function schluessel(wort, salt, runden = RUNDEN) {
  if (!Number.isInteger(runden) || runden < RUNDEN || runden > MAX_RUNDEN) {
    throw beschaedigt('Rundenzahl ist nicht erlaubt');
  }
  const roh = await crypto.subtle.importKey('raw', new TextEncoder().encode(normalisiere(wort)), 'PBKDF2', false, ['deriveKey']);
  return crypto.subtle.deriveKey({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: runden }, roh,
    { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
}

function verfahren(iv, kennung) {
  if (typeof kennung !== 'string' || !kennung) throw new TypeError('Kennung fehlt');
  return { name: 'AES-GCM', iv, additionalData: new TextEncoder().encode(kennung), tagLength: SIEGEL_BYTES * 8 };
}

export async function verschluessle(key, objekt, kennung) {
  const iv = crypto.getRandomValues(new Uint8Array(IV_BYTES)); // je Aufruf neu, nie wiederverwenden
  const art = verfahren(iv, kennung);
  const json = JSON.stringify(objekt);
  if (json === undefined) throw new TypeError('Inhalt fehlt');
  const gepackt = await durch(new TextEncoder().encode(json), new CompressionStream('gzip'));
  const daten = new Uint8Array(await crypto.subtle.encrypt(art, key, gepackt));
  return { v: VERSION, iv: zuBase64(iv), daten: zuBase64(daten) };
}

/** Prüft die äußere Form, ohne zu entschlüsseln. */
function zerlege(paket) {
  if (!paket || typeof paket !== 'object' || paket.v !== VERSION) throw beschaedigt('Format ist unbekannt');
  const iv = ausBase64(paket.iv);
  const daten = ausBase64(paket.daten);
  if (iv.length !== IV_BYTES || daten.length <= SIEGEL_BYTES) throw beschaedigt('Daten sind beschädigt');
  return { iv, daten };
}

/** Wirft BESCHAEDIGT, wenn Inhalt, Kennung oder Schlüssel nicht passen. */
export async function entschluessle(key, paket, kennung) {
  const { iv, daten } = zerlege(paket);
  const art = verfahren(iv, kennung);
  try {
    const gepackt = await crypto.subtle.decrypt(art, key, daten);
    return JSON.parse(new TextDecoder().decode(await durch(gepackt, new DecompressionStream('gzip'))));
  } catch {
    throw beschaedigt('Daten sind beschädigt oder gehören zu einem anderen Schlüssel');
  }
}

/** Prüft das Zugangswort gegen schluessel.json. Gibt den Schlüssel zurück oder wirft FALSCHES_ZUGANGSWORT;
 *  ist die Datei selbst unbrauchbar, BESCHAEDIGT. */
export async function pruefeWort(schluesselDatei, wort) {
  if (!schluesselDatei || typeof schluesselDatei !== 'object' || schluesselDatei.v !== VERSION) {
    throw beschaedigt('Format ist unbekannt');
  }
  const salt = ausBase64(schluesselDatei.salt);
  if (salt.length !== SALT_BYTES) throw beschaedigt('Daten sind beschädigt');
  zerlege(schluesselDatei.pruefung);
  if (!normalisiere(wort)) throw falschesWort();
  const key = await schluessel(wort, salt, schluesselDatei.runden);
  try {
    await entschluessle(key, schluesselDatei.pruefung, KENNUNG_PRUEFUNG);
  } catch {
    throw falschesWort();
  }
  return key;
}
