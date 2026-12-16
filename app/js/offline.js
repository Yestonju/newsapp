// Offline-Betrieb: Service Worker anmelden, dauerhaften Speicher erbitten, Offline-Wechsel melden.
// Jeder Fehler wird verschluckt: Die App muss auch ohne all das laufen.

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
    await nav.serviceWorker.register(pfad, { scope });
    await nav.serviceWorker.ready;
    await bittePersistent(nav);
    return true;
  } catch {
    return false;
  }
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
