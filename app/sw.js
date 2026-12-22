// Service Worker: macht die App offline nutzbar. Läuft ohne Module, damit er überall registriert werden kann.
//
// App-Dateien kommen immer aus dem Cache genau einer Version. Eine neue Version wird vollständig geladen und geprüft,
// bevor sie übernimmt, und erscheint beim nächsten Öffnen.
// Daten (index.json, schluessel.json, Ausgaben): erst Netz mit 4 Sekunden Frist, dann gespeicherte Kopie. Die App
// selbst liest beim Start die gespeicherte Ausgabe direkt aus diesem Speicher und fragt erst danach das Netz.
// Es wird nie etwas Lesbares gespeichert: Ausgaben bleiben so verschlüsselt, wie der Server sie liefert.

/** Prüfsumme aller App-Dateien (siehe `berechneVersion`). Den richtigen Wert nennt tests/sw.test.mjs. */
const VERSION = 'e6d6122bc21db086';
const CACHE_VORSILBE = 'newsapp-';
const CACHE_NAME = CACHE_VORSILBE + 'app-' + VERSION;
/** Verschlüsselte Daten, unabhängig von der App-Version. Gleicher Name wie in js/offline.js. */
const DATEN_CACHE = CACHE_VORSILBE + 'daten';
const NETZ_FRIST_MS = 4000;

/** Alle App-Dateien relativ zum Ordner des Service Workers. '' ist die Startseite selbst. */
const APP_DATEIEN = [
  '',
  'index.html',
  'css/app.css',
  'css/notizen.css',
  'js/ansicht.js',
  'js/app.js',
  'js/daten.js',
  'js/logik.js',
  'js/krypto.js',
  'js/lesen.js',
  'js/notizen.js',
  'js/offline.js',
  'js/speicher.js',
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

/** Gespeicherte Ausgaben-Adressen, die nicht mehr in index.json stehen und gelöscht werden müssen.
 *  Ist noch keine der neuen Ausgaben gespeichert, bleibt alles: Sonst gäbe es ohne Netz gar keine. */
function veralteteAusgaben(gespeicherteAdressen, kennungen, ordnerAdresse) {
  const behalten = new Set(kennungen);
  const kennung = (adresse) => AUSGABE_MUSTER.exec(relativerPfad(adresse, ordnerAdresse) ?? '')?.[1];
  const ausgaben = gespeicherteAdressen.filter(kennung);
  if (!ausgaben.some((a) => behalten.has(kennung(a)))) return [];
  return ausgaben.filter((a) => !behalten.has(kennung(a)));
}

/** Caches früherer App-Versionen. Die Daten und fremde Caches bleiben unberührt. */
function alteCaches(namen, aktuell = CACHE_NAME) {
  return namen.filter((n) => n.startsWith(CACHE_VORSILBE) && n !== aktuell && n !== DATEN_CACHE);
}

const hex = (puffer) => Array.from(new Uint8Array(puffer), (b) => b.toString(16).padStart(2, '0')).join('');

/** Prüfsumme über alle App-Dateien. `hole(pfad)` liefert die Bytes. CRLF zählt wie LF, weil Git Zeilenenden ändert. */
async function berechneVersion(hole) {
  const zeilen = [];
  for (const pfad of APP_DATEIEN.filter(Boolean).sort()) {
    const bytes = new Uint8Array(await hole(pfad));
    const ohneCr = bytes.filter((b, i) => !(b === 13 && bytes[i + 1] === 10));
    zeilen.push(pfad + ' ' + hex(await crypto.subtle.digest('SHA-256', ohneCr)));
  }
  return hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(zeilen.join('\n')))).slice(0, 16);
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

/** Lädt alle App-Dateien und speichert sie erst, wenn sie zusammen genau diese Version ergeben. Mitten in einer
 *  Veröffentlichung kann der Server alte und neue Dateien mischen, dann versucht es der Browser später noch einmal. */
async function installiere(ordnerAdresse) {
  const antworten = new Map(await Promise.all(APP_DATEIEN.map(async (rel) => {
    const antwort = await fetch(new Request(new URL(rel, ordnerAdresse), { cache: 'reload' }));
    if (!istSpeicherbar(antwort)) throw new Error('App-Datei nicht ladbar: ' + rel);
    // Den Inhalt gleich lesen: Ungelesene Antworten halten sonst Verbindungen, und Server mit HTTP/1.1 kommen ins Stocken.
    return [rel, new Response(await antwort.arrayBuffer(), { status: 200, headers: antwort.headers })];
  })));
  // Die Startseite ist index.html. Aus derselben Antwort, damit beide sicher gleich sind.
  antworten.set('', antworten.get('index.html').clone());
  if (await berechneVersion((rel) => antworten.get(rel).clone().arrayBuffer()) !== VERSION) {
    throw new Error('App-Dateien gehören nicht zu dieser Version');
  }
  const cache = await caches.open(CACHE_NAME);
  await Promise.all([...antworten].map(([rel, antwort]) => cache.put(new URL(rel, ordnerAdresse).href, antwort)));
}

async function raeumeAuf() {
  const namen = await caches.keys();
  await Promise.all(alteCaches(namen).map((n) => caches.delete(n)));
}

async function entferneVeraltete(cache, ordnerAdresse) {
  try {
    const index = await cache.match(new URL('data/index.json', ordnerAdresse).href);
    const kennungen = kennungenAusIndex(await index.json());
    if (!kennungen) return;
    const adressen = (await cache.keys()).map((k) => k.url);
    await Promise.all(veralteteAusgaben(adressen, kennungen, ordnerAdresse).map((a) => cache.delete(a)));
  } catch {
    // Eine fehlende oder kaputte index.json darf nichts löschen.
  }
}

/** Speichert eine frische Antwort. Hat sich die Schlüsseldatei geändert, sind alle gespeicherten Ausgaben mit dem
 *  alten Schlüssel verschlüsselt und damit unlesbar: löschen. */
async function speichereDaten(schluessel, antwort, ordnerAdresse) {
  const cache = await caches.open(DATEN_CACHE);
  if (schluessel.endsWith('/data/schluessel.json')) {
    const alt = await cache.match(schluessel);
    if (alt && await alt.text() !== await antwort.clone().text()) {
      for (const k of await cache.keys()) {
        if (AUSGABE_MUSTER.test(relativerPfad(k.url, ordnerAdresse) ?? '')) await cache.delete(k);
      }
    }
  }
  await cache.put(schluessel, antwort);
  await entferneVeraltete(cache, ordnerAdresse);
}

/** Nur aus dem Cache dieser Version. Das Netz hilft nur aus, wenn der Browser den Cache geleert hat. */
async function holeApp(anfrage, schluessel) {
  const cache = await caches.open(CACHE_NAME);
  return (await cache.match(schluessel)) ?? fetch(anfrage);
}

/** Kennzeichnet eine gespeicherte Kopie, damit die App "Offline" anzeigen kann. */
function alsGespeichert(antwort) {
  const kopf = new Headers(antwort.headers);
  kopf.set('X-Newsapp-Gespeichert', '1');
  return new Response(antwort.body, { status: antwort.status, headers: kopf });
}

async function holeDaten(anfrage, schluessel, ordnerAdresse) {
  const { antwort, fertig } = holeMitFrist(() => fetch(new Request(anfrage.url, { cache: 'no-cache' })));
  const speichern = fertig.then(async (a) => {
    if (istSpeicherbar(a)) await speichereDaten(schluessel, a.clone(), ordnerAdresse);
  }).catch(() => {});
  const frisch = await antwort;
  if (istSpeicherbar(frisch)) {
    // Erst das Aufräumen abwarten, sonst könnte es eine danach geladene Ausgabe treffen.
    if (schluessel.endsWith('/data/schluessel.json')) await speichern;
    return { antwort: frisch, warten: speichern };
  }
  const gespeichert = await (await caches.open(DATEN_CACHE)).match(schluessel);
  if (gespeichert) return { antwort: alsGespeichert(gespeichert), warten: speichern };
  // Weder Netz noch Kopie: bei später Antwort noch auf das Netz warten, sonst den Netzfehler weitergeben.
  return { antwort: (await fertig) ?? Response.error(), warten: speichern };
}

if (typeof self !== 'undefined' && self.registration && typeof self.addEventListener === 'function') {
  const ordner = () => self.registration.scope;

  self.addEventListener('install', (ereignis) => {
    ereignis.waitUntil(installiere(ordner()));
  });

  // Kein skipWaiting beim Installieren: Eine Seite, die gerade lädt, bekäme sonst Dateien aus zwei Versionen.
  // Die fertig geladene Seite bittet selbst darum. Ist noch ein Fenster offen, das vielleicht lädt, wird gewartet,
  // bis alle geschlossen sind.
  self.addEventListener('message', (ereignis) => {
    if (ereignis.data !== 'uebernehmen') return;
    ereignis.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true })
      .then((offen) => (offen.length <= 1 ? self.skipWaiting() : undefined)));
  });

  self.addEventListener('activate', (ereignis) => {
    ereignis.waitUntil(raeumeAuf().then(() => self.clients.claim()));
  });

  self.addEventListener('fetch', (ereignis) => {
    const anfrage = ereignis.request;
    const { art, schluessel } = klassifiziere({ methode: anfrage.method, adresse: anfrage.url, ordnerAdresse: ordner() });
    if (!art) return;
    if (art === 'app') {
      ereignis.respondWith(holeApp(anfrage, schluessel));
      return;
    }
    const arbeit = holeDaten(anfrage, schluessel, ordner());
    ereignis.respondWith(arbeit.then((r) => r.antwort));
    ereignis.waitUntil(arbeit.then((r) => r.warten));
  });
}

// Für Tests in Node (im Browser gibt es `module` nicht).
if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    VERSION, CACHE_NAME, DATEN_CACHE, berechneVersion, NETZ_FRIST_MS, appDateien, relativerPfad, klassifiziere, istSpeicherbar,
    kennungenAusIndex, veralteteAusgaben, alteCaches, holeMitFrist,
  };
}
