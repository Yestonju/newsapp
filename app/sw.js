// Service Worker: macht die App offline nutzbar. Läuft ohne Module, damit er überall registriert werden kann.
//
// App-Dateien: gespeicherte Kopie sofort, die neue Version wird im Hintergrund geholt (erscheint beim nächsten Öffnen).
// Daten (index.json, schluessel.json, Ausgaben): erst Netz mit 4 Sekunden Frist, dann gespeicherte Kopie.
// Es wird nie etwas Lesbares gespeichert: Ausgaben bleiben so verschlüsselt, wie der Server sie liefert.

/** Bei jeder Änderung an einer App-Datei erhöhen: Der Browser installiert dann den neuen Service Worker. */
const VERSION = '1';
const CACHE_VORSILBE = 'newsapp-';
const CACHE_NAME = CACHE_VORSILBE + VERSION;
const NETZ_FRIST_MS = 4000;

/** Alle App-Dateien relativ zum Ordner des Service Workers. '' ist die Startseite selbst. */
const APP_DATEIEN = [
  '',
  'index.html',
  'css/app.css',
  'css/notizen.css',
  'js/app.js',
  'js/logik.js',
  'js/krypto.js',
  'js/notizen.js',
  'js/offline.js',
  'manifest.webmanifest',
  'icons/icon.svg',
  'icons/icon-180.png',
  'icons/icon-192.png',
  'icons/icon-512.png',
  'icons/icon-maskable-512.png',
];

const DATEN_FESTE = ['data/index.json', 'data/schluessel.json'];
const AUSGABE_MUSTER = /^data\/(\d{4}-\d{2}-\d{2}-(?:08|14|20))\.json$/;

/** Gibt die Liste der App-Dateien zurück (eine Kopie). */
function appDateien() {
  return APP_DATEIEN.slice();
}

/** Pfad der Adresse relativ zum Ordner des Service Workers, oder null, wenn sie außerhalb liegt. */
function relativerPfad(adresse, ordnerAdresse) {
  const url = new URL(adresse);
  const ordner = new URL(ordnerAdresse);
  if (url.origin !== ordner.origin || !url.pathname.startsWith(ordner.pathname)) return null;
  return decodeURIComponent(url.pathname.slice(ordner.pathname.length));
}

/**
 * Entscheidet, wie eine Anfrage behandelt wird.
 * Rückgabe: {art: 'app' | 'daten' | null, schluessel}. `null` heißt: nicht anfassen, der Browser macht es selbst.
 * `schluessel` ist die Adresse ohne Suchteil und ohne #, unter der gespeichert wird.
 */
function klassifiziere({ methode, adresse, ordnerAdresse }) {
  const nein = { art: null, schluessel: null };
  if (methode !== 'GET') return nein;
  let rel;
  try {
    rel = relativerPfad(adresse, ordnerAdresse);
  } catch {
    return nein;
  }
  if (rel === null) return nein;
  const url = new URL(adresse);
  const schluessel = url.origin + url.pathname;
  if (DATEN_FESTE.includes(rel) || AUSGABE_MUSTER.test(rel)) return { art: 'daten', schluessel };
  if (APP_DATEIEN.includes(rel)) return { art: 'app', schluessel };
  return nein;
}

/** Nur vollständige Antworten dieser Seite werden gespeichert. */
function istSpeicherbar(antwort) {
  return Boolean(antwort) && antwort.ok === true && antwort.status === 200 && antwort.type === 'basic';
}

/** Kennungen aus index.json (`{"ausgaben": [...]}`). Ungültiges ergibt `null`. */
function kennungenAusIndex(inhalt) {
  if (!inhalt || !Array.isArray(inhalt.ausgaben)) return null;
  if (!inhalt.ausgaben.every((k) => typeof k === 'string')) return null;
  return inhalt.ausgaben;
}

/** Gespeicherte Ausgaben-Adressen, die nicht mehr in index.json stehen und gelöscht werden müssen. */
function veralteteAusgaben(gespeicherteAdressen, kennungen, ordnerAdresse) {
  const behalten = new Set(kennungen);
  return gespeicherteAdressen.filter((adresse) => {
    const rel = relativerPfad(adresse, ordnerAdresse);
    const treffer = rel === null ? null : AUSGABE_MUSTER.exec(rel);
    return Boolean(treffer) && !behalten.has(treffer[1]);
  });
}

/** Alte Caches dieser App (gleiche Vorsilbe, anderer Name). Fremde Caches bleiben unberührt. */
function alteCaches(namen, aktuell = CACHE_NAME) {
  return namen.filter((n) => n.startsWith(CACHE_VORSILBE) && n !== aktuell);
}

/**
 * Wartet höchstens `frist` Millisekunden auf `start()`. Bei Fehler oder Fristende ergibt es `null`.
 * `start` läuft weiter und ist auch in `fertig` abrufbar (damit eine späte Antwort noch gespeichert werden kann).
 */
function holeMitFrist(start, frist = NETZ_FRIST_MS) {
  const fertig = Promise.resolve().then(start).catch(() => null);
  let uhr;
  const spaet = new Promise((aufloesen) => {
    uhr = setTimeout(() => aufloesen(null), frist);
  });
  const antwort = Promise.race([fertig, spaet]).finally(() => clearTimeout(uhr));
  return { antwort, fertig };
}

// ---- ab hier nur im Browser ----

async function installiere(ordnerAdresse) {
  const cache = await caches.open(CACHE_NAME);
  await Promise.all(APP_DATEIEN.map(async (rel) => {
    const adresse = new URL(rel, ordnerAdresse);
    const antwort = await fetch(new Request(adresse, { cache: 'reload' }));
    if (!istSpeicherbar(antwort)) throw new Error('App-Datei nicht ladbar: ' + rel);
    await cache.put(adresse.origin + adresse.pathname, antwort);
  }));
}

async function raeumeAuf() {
  const namen = await caches.keys();
  await Promise.all(alteCaches(namen).map((n) => caches.delete(n)));
}

async function entferneVeraltete(indexAntwort, ordnerAdresse) {
  try {
    const kennungen = kennungenAusIndex(await indexAntwort.json());
    if (!kennungen) return;
    const cache = await caches.open(CACHE_NAME);
    const adressen = (await cache.keys()).map((k) => k.url);
    await Promise.all(veralteteAusgaben(adressen, kennungen, ordnerAdresse).map((a) => cache.delete(a)));
  } catch {
    // Eine kaputte index.json darf nichts löschen.
  }
}

async function holeApp(anfrage, schluessel) {
  const cache = await caches.open(CACHE_NAME);
  const gespeichert = await cache.match(schluessel);
  const imHintergrund = fetch(new Request(anfrage.url, { cache: 'no-cache' })).then(async (antwort) => {
    if (istSpeicherbar(antwort)) await cache.put(schluessel, antwort.clone());
    return antwort;
  });
  if (gespeichert) {
    imHintergrund.catch(() => {});
    return { antwort: gespeichert, warten: imHintergrund.catch(() => null) };
  }
  return { antwort: await imHintergrund, warten: Promise.resolve() };
}

async function holeDaten(anfrage, schluessel, ordnerAdresse) {
  const cache = await caches.open(CACHE_NAME);
  const { antwort, fertig } = holeMitFrist(() => fetch(new Request(anfrage.url, { cache: 'no-cache' })));
  const speichern = fertig.then(async (a) => {
    if (!istSpeicherbar(a)) return;
    await cache.put(schluessel, a.clone());
    if (schluessel.endsWith('/data/index.json')) await entferneVeraltete(a.clone(), ordnerAdresse);
  });
  const frisch = await antwort;
  if (istSpeicherbar(frisch)) return { antwort: frisch, warten: speichern };
  const gespeichert = await cache.match(schluessel);
  if (gespeichert) return { antwort: gespeichert, warten: speichern };
  // Weder Netz noch Kopie: bei später Antwort noch kurz auf das Netz warten, sonst Fehler des Netzes weitergeben.
  const spaet = await fertig;
  if (spaet) return { antwort: spaet, warten: speichern };
  return { antwort: Response.error(), warten: speichern };
}

if (typeof self !== 'undefined' && self.registration && typeof self.addEventListener === 'function') {
  const ordner = () => self.registration.scope;

  self.addEventListener('install', (ereignis) => {
    ereignis.waitUntil(installiere(ordner()).then(() => self.skipWaiting()));
  });

  self.addEventListener('activate', (ereignis) => {
    ereignis.waitUntil(raeumeAuf().then(() => self.clients.claim()));
  });

  self.addEventListener('fetch', (ereignis) => {
    const anfrage = ereignis.request;
    const { art, schluessel } = klassifiziere({ methode: anfrage.method, adresse: anfrage.url, ordnerAdresse: ordner() });
    if (!art) return;
    const arbeit = art === 'app' ? holeApp(anfrage, schluessel) : holeDaten(anfrage, schluessel, ordner());
    ereignis.respondWith(arbeit.then((r) => {
      ereignis.waitUntil(r.warten.catch(() => {}));
      return r.antwort;
    }));
  });
}

// Für Tests in Node (im Browser gibt es `module` nicht).
if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    VERSION, CACHE_NAME, NETZ_FRIST_MS, appDateien, relativerPfad, klassifiziere, istSpeicherbar,
    kennungenAusIndex, veralteteAusgaben, alteCaches, holeMitFrist,
  };
}
