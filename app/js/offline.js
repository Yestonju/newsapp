// Offline-Betrieb: Service Worker anmelden, dauerhaften Speicher erbitten, Ausgaben im Gerät bereithalten.
// Jeder Fehler wird verschluckt: Die App muss auch ohne all das laufen.

/** Speicher der verschlüsselten Daten, gleicher Name wie in sw.js (ein Test vergleicht beide). */
export const DATEN_CACHE = 'newsapp-daten';
const AUSGABE = /\/data\/(\d{4}-\d{2}-\d{2}-(?:08|14|20))\.json$/;
const WARTEN_MS = 15_000;

/**
 * `fenster`: Standard ist `window`. `beiOffline(istOffline)` wird beim Start und bei jedem Wechsel aufgerufen.
 * Gibt ein Versprechen zurück, das immer erfüllt wird (nie ablehnt).
 */
export async function starteOffline({ fenster = globalThis.window, beiOffline = () => {}, pfad = 'sw.js', scope = './' } = {}) {
  try {
    const nav = fenster?.navigator;
    const melde = () => {
      try {
        beiOffline(nav?.onLine === false);
      } catch {
        // Fehler im Rückruf dürfen nichts stoppen.
      }
    };
    fenster?.addEventListener?.('online', melde);
    fenster?.addEventListener?.('offline', melde);
    melde();

    if (!nav || !('serviceWorker' in nav)) return false;
    // Relative Pfade: Die App liegt unter einem Unterordner (/newsapp/), nicht an der Wurzel.
    const anmeldung = await nav.serviceWorker.register(pfad, { scope });
    await geladen(fenster);
    uebergib(anmeldung);
    await nav.serviceWorker.ready;
    await bittePersistent(nav);
    return true;
  } catch {
    return false;
  }
}

/** Wartet, bis die Seite alle ihre Dateien hat. */
function geladen(fenster) {
  if (!fenster.document || fenster.document.readyState === 'complete') return Promise.resolve();
  return new Promise((ja) => { fenster.addEventListener('load', ja, { once: true }); });
}

/** Lässt eine neue App-Version erst übernehmen, wenn diese Seite fertig geladen ist. Sonst kämen ihre Dateien aus
 *  zwei Versionen. Zu sehen ist die neue Version beim nächsten Öffnen. */
function uebergib(anmeldung) {
  const bitte = () => anmeldung.waiting?.postMessage('uebernehmen');
  const beobachte = (neu) => neu?.addEventListener('statechange', () => { if (neu.state === 'installed') bitte(); });
  bitte();
  beobachte(anmeldung.installing);
  anmeldung.addEventListener?.('updatefound', () => beobachte(anmeldung.installing));
}

/** Sucht nach einer neuen App-Version, auch wenn die App tagelang offen bleibt. */
export async function sucheNeueVersion(nav = globalThis.navigator) {
  try {
    await (await nav.serviceWorker?.getRegistration())?.update();
  } catch { /* beim nächsten Mal */ }
}

/** Bittet das System, den Speicher nicht von selbst zu löschen. Ergebnis `true` nur, wenn es gewährt wurde. */
export async function bittePersistent(nav = globalThis.navigator) {
  try {
    if (!nav?.storage?.persist) return false;
    if (await nav.storage.persisted?.()) return true;
    return (await nav.storage.persist()) === true;
  } catch {
    return false;
  }
}

/** Kennungen der im Gerät gespeicherten Ausgaben, neueste zuerst. */
export async function gespeicherteAusgaben(speicher = globalThis.caches) {
  try {
    const anfragen = await (await speicher.open(DATEN_CACHE)).keys();
    return anfragen.map((a) => AUSGABE.exec(new URL(a.url).pathname)?.[1]).filter(Boolean).sort().reverse();
  } catch {
    return [];
  }
}

/** Liest eine Datei aus data/ direkt aus dem Gerätespeicher, ohne das Netz. Null, wenn sie fehlt oder kaputt ist. */
export async function leseGespeichert(name, speicher = globalThis.caches, basis = globalThis.document?.baseURI) {
  try {
    const lager = await speicher.open(DATEN_CACHE);
    const antwort = await lager.match(new URL(`data/${name}.json`, basis).href);
    return antwort ? await antwort.json() : null;
  } catch {
    return null;
  }
}

/** Beim allerersten Öffnen übernimmt der Service Worker erst nach dem Laden. Ergibt false, wenn er ausbleibt. */
function gesteuert(dienst) {
  if (dienst.controller) return true;
  return new Promise((ja) => {
    setTimeout(() => ja(false), WARTEN_MS);
    dienst.addEventListener('controllerchange', () => ja(true), { once: true });
  });
}

/** Speichert still, was noch fehlt: Schlüsseldatei, Index und die gezeigte Ausgabe, danach die übrigen Ausgaben.
 *  Die übrigen entfallen im Datensparmodus. Das Speichern selbst macht sw.js bei jedem Abruf. */
export async function haltebereit(gezeigte, ausgaben, nav = globalThis.navigator) {
  try {
    if (!nav.serviceWorker || !await gesteuert(nav.serviceWorker)) return;
    const uebrige = nav.connection?.saveData ? [] : ausgaben.filter((id) => id !== gezeigte);
    const lager = await caches.open(DATEN_CACHE);
    for (const name of ['schluessel', 'index', gezeigte, ...uebrige]) {
      const adresse = `data/${name}.json`;
      if (await lager.match(new URL(adresse, document.baseURI))) continue;
      const antwort = await fetch(adresse, { cache: 'no-cache', credentials: 'omit', priority: 'low' });
      await antwort.arrayBuffer();
    }
  } catch { /* ohne Verbindung beim nächsten Öffnen */ }
}
