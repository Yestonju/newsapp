// Merkt sich den nicht auslesbaren Schlüssel in IndexedDB. Das Zugangswort wird nie gespeichert.
// Ohne IndexedDB (z. B. gesperrt) läuft die App weiter, dann gilt der Schlüssel nur bis zum Schließen.

const DATENBANK = 'newsapp';
const LAGER = 'schluessel';
const EINTRAG = 'aktuell';
const WARTEN_MS = 3000; // manche Browser antworten bei gesperrtem Speicher gar nicht

function oeffne() {
  return new Promise((ja, nein) => {
    const anfrage = indexedDB.open(DATENBANK, 1);
    anfrage.onupgradeneeded = () => anfrage.result.createObjectStore(LAGER);
    anfrage.onsuccess = () => ja(anfrage.result);
    anfrage.onerror = () => nein(anfrage.error);
  });
}

async function fuehreAus(modus, aktion) {
  const db = await oeffne();
  try {
    return await new Promise((ja, nein) => {
      const vorgang = db.transaction(LAGER, modus);
      const anfrage = aktion(vorgang.objectStore(LAGER));
      vorgang.oncomplete = () => ja(anfrage.result);
      vorgang.onerror = () => nein(vorgang.error);
      vorgang.onabort = () => nein(vorgang.error);
    });
  } finally {
    db.close();
  }
}

const mitFrist = (arbeit) => Promise.race([arbeit,
  new Promise((_, nein) => { setTimeout(() => nein(new Error('Speicher antwortet nicht')), WARTEN_MS); })]);

/** Gespeicherter Schlüssel, oder null. */
export async function liesSchluessel() {
  try {
    return (await mitFrist(fuehreAus('readonly', (l) => l.get(EINTRAG)))) ?? null;
  } catch {
    return null;
  }
}

/** Gibt zurück, ob das Speichern geklappt hat. */
export async function merkeSchluessel(key) {
  try {
    await mitFrist(fuehreAus('readwrite', (l) => l.put(key, EINTRAG)));
    return true;
  } catch {
    return false;
  }
}
