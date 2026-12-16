import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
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
  assert.equal(sw.veralteteAusgaben(gespeichert, [], ORDNER).length, 2);
});

test('index.json: ungültiger Inhalt löscht nichts', () => {
  assert.deepEqual(sw.kennungenAusIndex({ ausgaben: ['a'] }), ['a']);
  assert.equal(sw.kennungenAusIndex({}), null);
  assert.equal(sw.kennungenAusIndex({ ausgaben: [1] }), null);
  assert.equal(sw.kennungenAusIndex(null), null);
});

test('alte Caches dieser App werden gelöscht, fremde nicht', () => {
  const namen = ['newsapp-0', sw.CACHE_NAME, 'newsapp-9', 'andere-app-1'];
  assert.deepEqual(sw.alteCaches(namen), ['newsapp-0', 'newsapp-9']);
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

test('Dateiliste: keine Doppelten, nichts aus data/, eigene Dateien existieren', () => {
  const liste = sw.appDateien();
  assert.equal(new Set(liste).size, liste.length);
  assert.ok(liste.includes('') && liste.includes('index.html') && liste.includes('js/krypto.js'));
  assert.ok(!liste.some((d) => d.startsWith('data/')));
  for (const d of ['manifest.webmanifest', 'css/notizen.css', 'js/notizen.js', 'js/offline.js', 'js/krypto.js',
    'icons/icon.svg', 'icons/icon-180.png', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png']) {
    assert.ok(liste.includes(d), d + ' fehlt in der Liste');
    assert.ok(fs.existsSync(path.join(WURZEL, 'app', d)), d + ' fehlt auf der Platte');
  }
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
