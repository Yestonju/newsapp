import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { DATEN_CACHE, gespeicherteAusgaben, haltebereit, leseGespeichert } from '../app/js/offline.js';
import sw from '../app/sw.js';

const WURZEL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ORDNER = 'https://beispiel.example/newsapp/';
const anfrage = (adresse, methode = 'GET') => sw.klassifiziere({ methode, adresse, ordnerAdresse: ORDNER });

test('App-Dateien: gespeicherte Kopie zuerst', () => {
  assert.equal(anfrage(ORDNER).art, 'app');
  assert.equal(anfrage(ORDNER + '?x=1#a').art, 'app');
  assert.equal(anfrage(ORDNER + 'index.html').art, 'app');
  assert.equal(anfrage(ORDNER + 'js/krypto.js').art, 'app');
  assert.equal(anfrage(ORDNER + 'js/krypto.js?v=2').schluessel, ORDNER + 'js/krypto.js');
});

test('Daten: erst Netz', () => {
  assert.equal(anfrage(ORDNER + 'data/index.json').art, 'daten');
  assert.equal(anfrage(ORDNER + 'data/schluessel.json').art, 'daten');
  assert.equal(anfrage(ORDNER + 'data/2026-12-16-08.json').art, 'daten');
  assert.equal(anfrage(ORDNER + 'data/2026-12-16-09.json').art, null);
  assert.equal(anfrage(ORDNER + 'data/anderes.json').art, null);
});

test('nur GET derselben Herkunft innerhalb des Ordners', () => {
  assert.equal(anfrage(ORDNER + 'data/index.json', 'POST').art, null);
  assert.equal(anfrage('https://fremd.example/newsapp/data/index.json').art, null);
  assert.equal(anfrage('https://beispiel.example/anderes/index.html').art, null);
  assert.equal(anfrage('kaputt').art, null);
});

test('nur vollständige Antworten dieser Seite werden gespeichert', () => {
  assert.equal(sw.istSpeicherbar({ ok: true, status: 200, type: 'basic' }), true);
  assert.equal(sw.istSpeicherbar({ ok: false, status: 404, type: 'basic' }), false);
  assert.equal(sw.istSpeicherbar({ ok: true, status: 206, type: 'basic' }), false);
  assert.equal(sw.istSpeicherbar({ ok: true, status: 200, type: 'opaque' }), false);
  assert.equal(sw.istSpeicherbar(null), false);
});

test('veraltete Ausgaben: nur Ausgaben, die nicht mehr im Index stehen', () => {
  const gespeichert = [
    ORDNER + 'data/index.json', ORDNER + 'data/schluessel.json', ORDNER + 'js/app.js',
    ORDNER + 'data/2026-12-16-08.json', ORDNER + 'data/2026-12-08-20.json',
  ];
  assert.deepEqual(sw.veralteteAusgaben(gespeichert, ['2026-12-16-08'], ORDNER), [ORDNER + 'data/2026-12-08-20.json']);
});

test('veraltete Ausgaben: ist noch keine neue gespeichert, bleibt die letzte erhalten', () => {
  const gespeichert = [ORDNER + 'data/index.json', ORDNER + 'data/2026-12-08-20.json'];
  assert.deepEqual(sw.veralteteAusgaben(gespeichert, ['2026-12-16-08'], ORDNER), []);
  assert.deepEqual(sw.veralteteAusgaben(gespeichert, [], ORDNER), []);
});

test('index.json: ungültiger Inhalt löscht nichts', () => {
  assert.deepEqual(sw.kennungenAusIndex({ ausgaben: ['a'] }), ['a']);
  assert.equal(sw.kennungenAusIndex({}), null);
  assert.equal(sw.kennungenAusIndex({ ausgaben: [1] }), null);
  assert.equal(sw.kennungenAusIndex(null), null);
});

test('alte App-Versionen werden gelöscht, Daten und fremde Caches nicht', () => {
  const namen = ['newsapp-1', sw.CACHE_NAME, 'newsapp-app-alt', sw.DATEN_CACHE, 'andere-app-1'];
  assert.deepEqual(sw.alteCaches(namen), ['newsapp-1', 'newsapp-app-alt']);
  assert.equal(sw.DATEN_CACHE, DATEN_CACHE);
});

test('holeMitFrist: schnelle Antwort, Fristende und Fehler', async () => {
  assert.equal(await sw.holeMitFrist(async () => 'ja', 200).antwort, 'ja');
  const langsam = sw.holeMitFrist(() => new Promise((r) => setTimeout(() => r('spät'), 80)), 10);
  assert.equal(await langsam.antwort, null);
  assert.equal(await langsam.fertig, 'spät'); // die späte Antwort lässt sich noch speichern
  assert.equal(await sw.holeMitFrist(async () => { throw new Error('offline'); }, 200).antwort, null);
});

test('Frist beträgt 4 Sekunden', () => {
  assert.equal(sw.NETZ_FRIST_MS, 4000);
});

const APP = path.join(WURZEL, 'app');
const lies = (d) => fs.readFileSync(path.join(APP, d), 'utf8');

/** Alles, was die App lädt: Verweise in index.html, Importe der Module, url() in CSS, Symbole im Manifest. */
function geladeneDateien() {
  const gefunden = new Set();
  const offen = ['index.html'];
  while (offen.length) {
    const d = offen.pop();
    if (gefunden.has(d)) continue;
    gefunden.add(d);
    const muster = { '.html': /\b(?:href|src)="([^"#][^"]*)"/g, '.js': /(?:\bfrom|\bimport)\s*\(?\s*['"]([^'"]+)['"]/g,
      '.css': /url\(\s*['"]?([^'")]+)/g, '.webmanifest': /"src":\s*"([^"]+)"/g }[path.extname(d)];
    for (const [, ziel] of muster ? lies(d).matchAll(muster) : []) {
      offen.push(path.posix.join(path.posix.dirname(d), ziel));
    }
  }
  return [...gefunden];
}

test('Dateiliste: keine Doppelten, nichts aus data/, jede Datei existiert', () => {
  const liste = sw.appDateien();
  assert.equal(new Set(liste).size, liste.length);
  assert.ok(liste.includes(''));
  for (const d of liste) {
    assert.ok(!d.startsWith('data/'), d);
    assert.ok(fs.existsSync(path.join(APP, d || 'index.html')), d + ' fehlt auf der Platte');
  }
});

test('Dateiliste: enthält alles, was die App lädt', () => {
  const geladen = geladeneDateien();
  for (const d of ['js/ansicht.js', 'js/krypto.js', 'css/notizen.css', 'icons/icon-512.png']) assert.ok(geladen.includes(d), d);
  assert.deepEqual(geladen.filter((d) => !sw.appDateien().includes(d)), []);
});

test('VERSION ist die Prüfsumme der App-Dateien', async () => {
  const richtig = await sw.berechneVersion((d) => fs.readFileSync(path.join(APP, d)));
  assert.equal(sw.VERSION, richtig, `App-Dateien geändert. In app/sw.js eintragen: const VERSION = '${richtig}';`);
});

test('Prüfsumme: Zeilenenden sind egal, Inhalt nicht', async () => {
  const mit = (text) => sw.berechneVersion(() => new TextEncoder().encode(text));
  assert.equal(await mit('a\r\nb\r\n'), await mit('a\nb\n'));
  assert.notEqual(await mit('a\nb'), await mit('a\nc'));
  assert.notEqual(await mit('a\rb'), await mit('ab'));
});

test('gespeicherte Ausgaben: neueste zuerst, ohne Speicher leer', async () => {
  const keys = ['index', '2026-12-15-20', 'schluessel', '2026-12-16-08'].map((n) => ({ url: `${ORDNER}data/${n}.json` }));
  assert.deepEqual(await gespeicherteAusgaben({ open: async () => ({ keys: async () => keys }) }), ['2026-12-16-08', '2026-12-15-20']);
  assert.deepEqual(await gespeicherteAusgaben(undefined), []);
});

test('leseGespeichert: liest aus dem Gerätespeicher, fehlend oder kaputt ergibt null', async () => {
  const eintraege = { [`${ORDNER}data/schluessel.json`]: { json: async () => ({ v: 1 }) },
    [`${ORDNER}data/2026-12-16-08.json`]: { json: async () => { throw new SyntaxError('kaputt'); } } };
  const speicher = { open: async (name) => { assert.equal(name, DATEN_CACHE); return { match: async (adresse) => eintraege[adresse] }; } };
  assert.deepEqual(await leseGespeichert('schluessel', speicher, ORDNER), { v: 1 });
  assert.equal(await leseGespeichert('index', speicher, ORDNER), null);
  assert.equal(await leseGespeichert('2026-12-16-08', speicher, ORDNER), null);
  assert.equal(await leseGespeichert('index', undefined, ORDNER), null);
});

test('haltebereit: lädt neueste Ausgabe zuerst, macht bei Fehlern weiter und wartet bis zum Ende', async () => {
  const geladen = [];
  const gespeichert = new Set([`${ORDNER}data/schluessel.json`, `${ORDNER}data/index.json`]);
  const speicher = {
    open: async (name) => {
      assert.equal(name, DATEN_CACHE);
      return { match: async (url) => (gespeichert.has(url.href) ? {} : undefined) };
    },
  };
  const holen = async (adresse) => {
    geladen.push(adresse);
    if (adresse === 'data/2026-12-21-14.json') throw new Error('netz weg');
    return { arrayBuffer: async () => new ArrayBuffer(0) };
  };
  const nav = { serviceWorker: { controller: {} } };
  const ok = await haltebereit('2026-12-21-08', ['2026-12-21-20', '2026-12-21-14', '2026-12-21-08'], nav, {
    speicher, holen, basis: ORDNER,
  });
  assert.equal(ok, true);
  assert.deepEqual(geladen, [
    'data/2026-12-21-20.json',
    'data/2026-12-21-08.json',
    'data/2026-12-21-14.json',
  ]);
  assert.equal(await haltebereit('2026-12-21-20', ['2026-12-21-20'], {}, { speicher, holen, basis: ORDNER }), false);
});

test('haltebereit: wartet, bis der Service Worker die Datei wirklich gespeichert hat', async () => {
  // Der Service Worker schreibt erst nach der Antwort in den Speicher, die Fußzeile zählt danach nach.
  const gespeichert = new Set();
  const speicher = { open: async () => ({ match: async (url) => (gespeichert.has(url.href) ? {} : undefined) }) };
  const holen = async (adresse) => {
    setTimeout(() => gespeichert.add(new URL(adresse, ORDNER).href), 120);
    return { ok: true, arrayBuffer: async () => new ArrayBuffer(0) };
  };
  await haltebereit('2026-12-21-20', ['2026-12-21-20'], { serviceWorker: { controller: {} } },
    { speicher, holen, basis: ORDNER });
  assert.equal(gespeichert.size, 3);
});

test('Manifest: relative Adressen, Symbole vorhanden', () => {
  const m = JSON.parse(fs.readFileSync(path.join(WURZEL, 'app', 'manifest.webmanifest'), 'utf8'));
  assert.equal(m.display, 'standalone');
  assert.equal(m.lang, 'de');
  assert.equal(m.start_url, './');
  assert.equal(m.scope, './');
  assert.ok(m.icons.some((i) => i.purpose === 'maskable'));
  for (const i of m.icons) assert.ok(fs.existsSync(path.join(WURZEL, 'app', i.src)), i.src);
});
