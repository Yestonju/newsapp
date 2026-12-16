// Lädt und entschlüsselt die Dateien aus data/. Alle Adressen sind relativ, die Seite liegt in einem Unterordner.
import { KENNUNG_PRUEFUNG, entschluessle, pruefeWort } from './krypto.js';
import { ausgabenAus, ordneAusgabe } from './logik.js';

/** Fehler mit `code`: KEINE_VERBINDUNG, KEINE_AUSGABE, AUSGABE_FEHLT oder BESCHAEDIGT (wie in krypto.js). */
class DatenFehler extends Error {
  constructor(code) {
    super(code);
    this.name = 'DatenFehler';
    this.code = code;
  }
}

let beiHerkunft = () => {};
/** `rueckruf(true)`, wenn Daten aus dem Gerätespeicher kommen oder das Netz fehlt, sonst `rueckruf(false)`. */
export function meldeHerkunft(rueckruf) {
  beiHerkunft = rueckruf;
}

async function ladeJson(name, codeWennFehlt) {
  let text;
  try {
    const antwort = await fetch(`data/${name}.json`, { cache: 'no-cache', credentials: 'omit' });
    beiHerkunft(antwort.headers.has('X-Newsapp-Gespeichert')); // setzt sw.js
    if (antwort.status === 404) throw new DatenFehler(codeWennFehlt);
    if (!antwort.ok) throw new DatenFehler('KEINE_VERBINDUNG');
    text = await antwort.text();
  } catch (e) {
    if (e instanceof DatenFehler) throw e;
    beiHerkunft(true);
    throw new DatenFehler('KEINE_VERBINDUNG');
  }
  try {
    return JSON.parse(text);
  } catch {
    throw new DatenFehler('BESCHAEDIGT');
  }
}

/** Lädt schluessel.json und prüft die Form. */
export async function ladeSchluesselDatei() {
  const datei = await ladeJson('schluessel', 'KEINE_AUSGABE');
  try {
    await pruefeWort(datei, ''); // leeres Wort: prüft nur die Form, ohne zu rechnen
  } catch (e) {
    if (e.code !== 'FALSCHES_ZUGANGSWORT') throw e;
  }
  return datei;
}

/** Gehört der gespeicherte Schlüssel noch zur Schlüsseldatei? */
export async function passt(key, datei) {
  try {
    await entschluessle(key, datei.pruefung, KENNUNG_PRUEFUNG);
    return true;
  } catch {
    return false;
  }
}

/** Kennungen der wählbaren Ausgaben, neueste zuerst, mindestens eine. */
export async function ladeAusgaben() {
  const ids = ausgabenAus(await ladeJson('index', 'KEINE_AUSGABE'));
  if (!ids) throw new DatenFehler('BESCHAEDIGT');
  if (!ids.length) throw new DatenFehler('KEINE_AUSGABE');
  return ids;
}

/** Entschlüsselt ein Paket, das schon geladen ist (z. B. aus dem Gerätespeicher). */
export async function oeffnePaket(key, id, paket) {
  const ausgabe = ordneAusgabe(await entschluessle(key, paket, id), id);
  if (!ausgabe) throw new DatenFehler('BESCHAEDIGT');
  return ausgabe;
}

export async function ladeAusgabe(key, id) {
  return oeffnePaket(key, id, await ladeJson(id, 'AUSGABE_FEHLT'));
}
