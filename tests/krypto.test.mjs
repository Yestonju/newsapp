import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { after, describe, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { entschluessle, normalisiere, pruefeWort, schluessel, verschluessle } from '../app/js/krypto.js';

const WURZEL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PROGRAMM = path.join(WURZEL, 'fetcher', 'krypto.mjs');
// Nur für Tests erfunden. Nie als echtes Zugangswort verwenden.
const WORT = 'Testapfel Brücke Cello Dampfer Eichhorn';
const ANDERES = 'Testbirne Tunnel Geige Segler Biber';
const SLOT = '2026-12-16-08';
const SLOT2 = '2026-12-16-14';
const SLOT3 = '2026-12-15-20';
const GRENZE = '2026-12-09-08'; // 7 Tage vor SLOT: bleibt noch
const ABGELAUFEN = '2026-12-08-20'; // 8 Tage vor SLOT: darf weg

const TITEL = 'Überschwemmung bedroht Dörfer an der Donau';
const TEASER = 'Der Pegel steigt seit Dienstag, sagt die Feuerwehr in Krems.';
const ADRESSE = 'https://nachrichten.example.org/donau-pegel?id=4711';

function ausgabe(id, zusatz = '') {
  return {
    id, erstellt: '2026-12-16T08:00:00+01:00',
    titelseite: { oben: ['a1'], ausserdem: [], spalten: { medizin: [] } },
    themen: { inland: ['a1'] },
    meldungen: {
      a1: { bereich: 'inland', titel: TITEL + zusatz, text: TEASER, quelle: 'Beispielblatt', url: ADRESSE, zeit: '2026-12-16T06:00:00+00:00', sprache: 'de', ki: false, wichtig: 3, bewertet: true },
    },
  };
}

const temporaer = [];
after(() => temporaer.forEach((o) => fs.rmSync(o, { recursive: true, force: true })));

/** Zwei leere Ordner wie ausgabe/ und app/data. */
function ordner() {
  const basis = fs.mkdtempSync(path.join(os.tmpdir(), 'newsapp-krypto-'));
  temporaer.push(basis);
  const o = { klar: path.join(basis, 'ausgabe'), daten: path.join(basis, 'data') };
  fs.mkdirSync(o.klar);
  fs.mkdirSync(o.daten);
  return o;
}

function lauf(befehl, o, wort = WORT, zusatz = []) {
  const env = { ...process.env };
  delete env.ZUGANGSWORT;
  if (wort !== null) env.ZUGANGSWORT = wort;
  const r = spawnSync(process.execPath, [PROGRAMM, befehl, '--ausgabe', o.klar, '--daten', o.daten, ...zusatz], { env, encoding: 'utf8' });
  const protokoll = r.stdout + r.stderr;
  // Gilt für jeden Lauf: weder Inhalt noch Zugangswort im Protokoll.
  for (const geheim of [TITEL, TEASER, ADRESSE, 'Donau', ...(wort ? wort.split(/\s+/).filter((w) => w.length > 2) : [])]) {
    assert.ok(!protokoll.includes(geheim), `Protokoll verrät etwas: ${befehl}`);
  }
  return { code: r.status, protokoll };
}

const pfad = (wo, id) => path.join(wo, `${id}.json`);
const schreibe = (o, id, objekt = ausgabe(id)) => fs.writeFileSync(pfad(o.klar, id), JSON.stringify(objekt, null, 1) + '\n');
const liesJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const stand = (wo) => Object.fromEntries(fs.readdirSync(wo).sort().map((n) => [n, fs.readFileSync(path.join(wo, n), 'base64')]));

function gefuellt(ids = [SLOT, SLOT2]) {
  const o = ordner();
  ids.forEach((id) => schreibe(o, id));
  const r = lauf('verschluesseln', o);
  assert.equal(r.code, 0, r.protokoll);
  return o;
}

/** Ändert ein Zeichen in der Mitte der verschlüsselten Daten. */
function beschaedige(p) {
  const paket = liesJson(p);
  const bytes = Buffer.from(paket.daten, 'base64');
  bytes[bytes.length >> 1] ^= 1;
  fs.writeFileSync(p, JSON.stringify({ ...paket, daten: bytes.toString('base64') }));
}

const salt = randomBytes(16);
const key = await schluessel(WORT, salt);
const beschaedigt = (e) => e.code === 'BESCHAEDIGT';
const falsch = (e) => e.code === 'FALSCHES_ZUGANGSWORT' && /falsches Zugangswort/.test(e.message);

describe('krypto.js', () => {
  test('normalisiere gleicht Schreibweisen an', () => {
    for (const w of ['  apfel BAUM\tcello ', 'Apfel-Baum-Cello', 'apfel – baum — cello', 'Apfel Baum  Cello\n',
      'apfel - baum ‑ cello', 'ａpfel baum cello']) {
      assert.equal(normalisiere(w), 'apfel baum cello');
    }
    assert.equal(normalisiere('Brücke'), normalisiere('BRÜCKE'));
    assert.notEqual(normalisiere('apfelbaum'), normalisiere('apfel baum'));
  });

  test('Schlüssel ist nicht auslesbar und AES-256-GCM', async () => {
    assert.equal(key.extractable, false);
    assert.equal(key.algorithm.name, 'AES-GCM');
    assert.equal(key.algorithm.length, 256);
    await assert.rejects(crypto.subtle.exportKey('raw', key));
  });

  test('entspricht PBKDF2-SHA-256 mit 600.000 Runden und AES-256-GCM aus node:crypto', async () => {
    const { pbkdf2Sync, createDecipheriv } = await import('node:crypto');
    const { gunzipSync } = await import('node:zlib');
    const roh = pbkdf2Sync(normalisiere(WORT), salt, 600000, 32, 'sha256');
    const paket = await verschluessle(key, { a: 'ä' }, SLOT);
    const daten = Buffer.from(paket.daten, 'base64');
    const d = createDecipheriv('aes-256-gcm', roh, Buffer.from(paket.iv, 'base64'));
    d.setAAD(Buffer.from(SLOT));
    d.setAuthTag(daten.subarray(-16));
    assert.equal(gunzipSync(Buffer.concat([d.update(daten.subarray(0, -16)), d.final()])).toString(), '{"a":"ä"}');
  });

  test('weniger als 600.000 Runden werden abgelehnt', async () => {
    await assert.rejects(schluessel(WORT, salt, 599999), beschaedigt);
    await assert.rejects(schluessel(WORT, salt, 1e12), beschaedigt);
  });

  test('hin und zurück, auch große Objekte', async () => {
    const gross = { liste: Array.from({ length: 20000 }, (_, i) => `Meldung ${i} äöü 😀`) };
    for (const objekt of [ausgabe(SLOT), gross, [], {}]) {
      const paket = await verschluessle(key, objekt, SLOT);
      assert.deepEqual(Object.keys(paket), ['v', 'iv', 'daten']);
      assert.equal(paket.v, 1);
      assert.equal(Buffer.from(paket.iv, 'base64').length, 12);
      assert.deepEqual(await entschluessle(key, JSON.parse(JSON.stringify(paket)), SLOT), objekt);
    }
  });

  test('zwei Verschlüsselungen desselben Objekts unterscheiden sich', async () => {
    const a = await verschluessle(key, ausgabe(SLOT), SLOT);
    const b = await verschluessle(key, ausgabe(SLOT), SLOT);
    assert.notEqual(a.iv, b.iv);
    assert.notEqual(a.daten, b.daten);
  });

  test('veränderte, vertauschte oder unvollständige Daten werfen BESCHAEDIGT', async () => {
    const paket = await verschluessle(key, ausgabe(SLOT), SLOT);
    const kippe = (text, i) => { const b = Buffer.from(text, 'base64'); b[i < 0 ? b.length + i : i] ^= 1; return b.toString('base64'); };
    for (const p of [{ ...paket, daten: kippe(paket.daten, 0) }, { ...paket, daten: kippe(paket.daten, -1) },
      { ...paket, iv: kippe(paket.iv, 0) }, { ...paket, v: 2 }, { ...paket, iv: '' }, { ...paket, daten: '%%%' },
      { ...paket, daten: 'AAAA' }, {}, null, 'x', []]) {
      await assert.rejects(entschluessle(key, p, SLOT), beschaedigt);
    }
    await assert.rejects(entschluessle(key, paket, SLOT2), beschaedigt);
  });

  test('gekürzte Pakete werfen BESCHAEDIGT', async () => {
    const paket = await verschluessle(key, ausgabe(SLOT), SLOT);
    const bytes = Buffer.from(paket.daten, 'base64');
    for (const laenge of [bytes.length - 1, bytes.length >> 1]) {
      await assert.rejects(entschluessle(key, { ...paket, daten: bytes.subarray(0, laenge).toString('base64') }, SLOT), beschaedigt);
    }
  });

  test('ohne Kennung oder ohne Inhalt geht nichts', async () => {
    await assert.rejects(verschluessle(key, {}), TypeError);
    await assert.rejects(verschluessle(key, {}, ''), TypeError);
    await assert.rejects(verschluessle(key, undefined, SLOT), TypeError);
  });

  test('pruefeWort unterscheidet falsches Wort und beschädigte Datei', async () => {
    const datei = { v: 1, salt: salt.toString('base64'), runden: 600000, pruefung: await verschluessle(key, 'newsapp', 'schluessel') };
    const k = await pruefeWort(datei, '  testapfel-BRÜCKE cello  dampfer eichhorn ');
    assert.equal(k.extractable, false);
    const paket = await verschluessle(key, ausgabe(SLOT), SLOT);
    assert.deepEqual(await entschluessle(k, paket, SLOT), ausgabe(SLOT));
    await assert.rejects(pruefeWort(datei, ANDERES), falsch);
    await assert.rejects(pruefeWort(datei, ' '), falsch);
    for (const d of [null, {}, { ...datei, v: 2 }, { ...datei, runden: 599999 }, { ...datei, runden: '600000' },
      { ...datei, salt: 'AAAA' }, { ...datei, salt: undefined }, { ...datei, pruefung: {} }, { ...datei, pruefung: undefined }]) {
      await assert.rejects(pruefeWort(d, WORT), beschaedigt);
    }
  });

  test('nutzt keine Node-Module', () => {
    const quelltext = fs.readFileSync(path.join(WURZEL, 'app', 'js', 'krypto.js'), 'utf8');
    assert.doesNotMatch(quelltext, /\bimport\b|\brequire\b|\bBuffer\b|\bprocess\b/);
  });
});

describe('verschluesseln', () => {
  test('erster Lauf: Schlüsseldatei, Ausgaben, Index; dann zurück', async () => {
    const o = gefuellt([SLOT, SLOT2, SLOT3]);
    assert.deepEqual(fs.readdirSync(o.daten).sort(), [`${SLOT3}.json`, `${SLOT}.json`, `${SLOT2}.json`, 'index.json', 'schluessel.json']);
    assert.deepEqual(liesJson(path.join(o.daten, 'index.json')), { ausgaben: [SLOT2, SLOT, SLOT3] });
    const datei = liesJson(path.join(o.daten, 'schluessel.json'));
    assert.deepEqual(Object.keys(datei), ['v', 'salt', 'runden', 'pruefung']);
    assert.equal(datei.runden, 600000);
    assert.equal(Buffer.from(datei.salt, 'base64').length, 16);
    const k = await pruefeWort(datei, WORT);
    assert.deepEqual(await entschluessle(k, liesJson(pfad(o.daten, SLOT)), SLOT), ausgabe(SLOT));

    const vorher = stand(o.klar);
    fs.rmSync(o.klar, { recursive: true });
    assert.equal(lauf('entschluesseln', o).code, 0);
    assert.deepEqual(stand(o.klar), vorher); // Byte für Byte, auch Einrückung und Zeilenende
  });

  test('kein Klartext in app/data, auch nicht als Base64', () => {
    const o = gefuellt();
    const gesucht = [TITEL, TEASER, ADRESSE, 'Donau', 'Beispielblatt', 'nachrichten.example.org', 'meldungen', WORT, 'Testapfel', normalisiere(WORT)];
    for (const name of fs.readdirSync(o.daten)) {
      const roh = fs.readFileSync(path.join(o.daten, name));
      const inhalte = [roh];
      const sammle = (x) => {
        if (typeof x === 'string') inhalte.push(Buffer.from(x, 'base64'));
        else if (x && typeof x === 'object') Object.values(x).forEach(sammle);
      };
      sammle(JSON.parse(roh));
      for (const g of gesucht) {
        for (const inhalt of inhalte) assert.ok(!inhalt.includes(Buffer.from(g)), `${name}: Klartext`);
        for (let versatz = 0; versatz < 3; versatz++) { // Base64 hängt von der Lage im Text ab
          const b = Buffer.concat([Buffer.alloc(versatz), Buffer.from(g)]).toString('base64').replace(/=+$/, '');
          const kern = b.slice(versatz ? versatz + 1 : 0, -1);
          assert.ok(!roh.includes(kern), `${name}: Klartext als Base64`);
        }
      }
      // Auch nicht nur gepackt: gzip beginnt mit 1f 8b.
      for (const i of inhalte.slice(1)) assert.ok(i.length < 100 || i.indexOf(Buffer.from([0x1f, 0x8b, 0x08])) !== 0);
    }
  });

  test('unveränderte Ausgaben, Schlüsseldatei und Index bleiben Byte für Byte', () => {
    const o = gefuellt();
    const vorher = stand(o.daten);
    const r = lauf('verschluesseln', o, ' testapfel brücke-CELLO dampfer eichhorn');
    assert.equal(r.code, 0);
    assert.deepEqual(stand(o.daten), vorher);
  });

  test('nur geänderte und neue werden geschrieben, abgelaufene gelöscht', () => {
    const o = gefuellt([SLOT, SLOT2, ABGELAUFEN]);
    const vorher = stand(o.daten);
    schreibe(o, SLOT2, ausgabe(SLOT2, ' neu'));
    schreibe(o, '2026-12-16-20');
    fs.rmSync(pfad(o.klar, ABGELAUFEN));
    assert.equal(lauf('verschluesseln', o).code, 0);
    const nachher = stand(o.daten);
    assert.equal(nachher[`${SLOT}.json`], vorher[`${SLOT}.json`]);
    assert.equal(nachher['schluessel.json'], vorher['schluessel.json']);
    assert.notEqual(nachher[`${SLOT2}.json`], vorher[`${SLOT2}.json`]);
    assert.ok(!(`${ABGELAUFEN}.json` in nachher));
    assert.deepEqual(liesJson(path.join(o.daten, 'index.json')).ausgaben, ['2026-12-16-20', SLOT2, SLOT]);
  });

  test('entschluesseln ausgelassen oder abgebrochen: Exit 1, nichts gelöscht, fehlende genannt', () => {
    for (const da of [[], [SLOT2, GRENZE]]) { // 4 von 4 und 2 von 4 fehlen
      const alle = [SLOT, SLOT2, SLOT3, GRENZE];
      const o = gefuellt(alle);
      const vorher = stand(o.daten);
      alle.filter((id) => !da.includes(id)).forEach((id) => fs.rmSync(pfad(o.klar, id)));
      schreibe(o, '2026-12-16-20'); // main.py hat eine neue Ausgabe erstellt
      const r = lauf('verschluesseln', o);
      assert.equal(r.code, 1);
      for (const id of alle) assert.equal(r.protokoll.includes(id), !da.includes(id), id);
      assert.deepEqual(stand(o.daten), vorher);
    }
  });

  test('Aufbewahrung zählt ab der neuesten lesbaren Ausgabe und ist gleich lang wie in ausgabe.py', () => {
    const o = gefuellt([SLOT, ABGELAUFEN]);
    const vorher = stand(o.daten);
    fs.rmSync(pfad(o.klar, ABGELAUFEN));
    fs.rmSync(pfad(o.klar, SLOT));
    schreibe(o, '2026-12-15-08'); // genau 7 Tage nach ABGELAUFEN
    fs.writeFileSync(pfad(o.klar, '2027-12-16-08'), 'defekt'); // zählt nicht als neueste
    schreibe(o, SLOT, 'defekt');
    assert.equal(lauf('verschluesseln', o).code, 1);
    assert.deepEqual(stand(o.daten), vorher);
    const py = fs.readFileSync(path.join(WURZEL, 'fetcher', 'ausgabe.py'), 'utf8');
    const js = fs.readFileSync(PROGRAMM, 'utf8');
    assert.equal(/^const AUFBEWAHREN_TAGE = (\d+);/m.exec(js)?.[1], /^AUFBEWAHREN_TAGE = (\d+)/m.exec(py)[1]);
  });

  test('Datei mit Ausgaben-Namen ohne Paketform: Exit 1 mit Namen, nichts geschrieben', () => {
    const o = gefuellt([SLOT, SLOT2]);
    const p = pfad(o.daten, SLOT);
    const text = fs.readFileSync(p, 'utf8');
    for (const inhalt of [JSON.stringify(ausgabe(SLOT)), TITEL, '', '[]', 'null', text.slice(0, text.length >> 1),
      JSON.stringify({ ...JSON.parse(text), titel: TITEL }), JSON.stringify({ v: 1, iv: 'AAAA', daten: TITEL })]) {
      fs.writeFileSync(p, inhalt);
      fs.rmSync(o.klar, { recursive: true });
      const vorher = stand(o.daten);
      let r = lauf('entschluesseln', o);
      assert.equal(r.code, 1);
      assert.match(r.protokoll, /2026-12-16-08\.json/);
      assert.ok(!fs.existsSync(o.klar));
      fs.mkdirSync(o.klar);
      [SLOT, SLOT2, '2026-12-16-20'].forEach((id) => schreibe(o, id));
      r = lauf('verschluesseln', o);
      assert.equal(r.code, 1);
      assert.match(r.protokoll, /2026-12-16-08\.json/);
      assert.deepEqual(stand(o.daten), vorher);
    }
  });

  test('gekürzte Pakete: melden und behalten', () => {
    const o = gefuellt([SLOT, SLOT2, SLOT3]);
    for (const [id, kuerze] of [[SLOT, (n) => n - 1], [SLOT3, (n) => n >> 1]]) {
      const paket = liesJson(pfad(o.daten, id));
      const bytes = Buffer.from(paket.daten, 'base64');
      fs.writeFileSync(pfad(o.daten, id), JSON.stringify({ ...paket, daten: bytes.subarray(0, kuerze(bytes.length)).toString('base64') }));
      fs.rmSync(pfad(o.klar, id));
    }
    const vorher = stand(o.daten);
    const r = lauf('verschluesseln', o);
    assert.equal(r.code, 0);
    assert.match(r.protokoll, /2026-12-16-08\.json/);
    assert.match(r.protokoll, /2026-12-15-20\.json/);
    const nachher = stand(o.daten);
    for (const id of [SLOT, SLOT3]) assert.equal(nachher[`${id}.json`], vorher[`${id}.json`]);
  });

  test('zwei erste Läufe zugleich: genau einer gewinnt, sein Schlüssel passt', async () => {
    for (let runde = 0; runde < 3; runde++) {
      const o = ordner();
      schreibe(o, SLOT);
      const codes = await Promise.all([WORT, ANDERES].map((wort) => new Promise((fertig) => {
        spawn(process.execPath, [PROGRAMM, 'verschluesseln', '--ausgabe', o.klar, '--daten', o.daten],
          { env: { ...process.env, ZUGANGSWORT: wort }, stdio: 'ignore' }).on('close', fertig);
      })));
      assert.deepEqual([...codes].sort(), [0, 1]);
      const k = await pruefeWort(liesJson(path.join(o.daten, 'schluessel.json')), codes[0] === 0 ? WORT : ANDERES);
      assert.deepEqual(await entschluessle(k, liesJson(pfad(o.daten, SLOT)), SLOT), ausgabe(SLOT));
      assert.deepEqual(fs.readdirSync(o.daten).sort(), [`${SLOT}.json`, 'index.json', 'schluessel.json']);
    }
  });

  test('liegengebliebene Zwischendateien in app/data werden entfernt', () => {
    const o = gefuellt([SLOT]);
    const vorher = stand(o.daten);
    for (const n of ['.tmp-1-2.json', '.tmp-abc.json']) fs.writeFileSync(path.join(o.daten, n), 'rest');
    fs.writeFileSync(path.join(o.daten, '.tmp-notiz.txt'), 'fremd');
    assert.equal(lauf('verschluesseln', o).code, 0);
    assert.deepEqual(stand(o.daten), { ...vorher, '.tmp-notiz.txt': Buffer.from('fremd').toString('base64') });
  });

  test('Zugangswort fehlt oder ist zu schwach: Exit 1, nichts geschrieben', () => {
    for (const wort of [null, '', '   ', 'eins zwei drei vier', 'Haus Haus HAUS Baum Katze Vogel haus', 'ab cd ef gh ij kl mn',
      'Haus Baum Katze Vogel 12345', 'donaudampfschifffahrtsgesellschaft']) {
      const o = ordner();
      schreibe(o, SLOT);
      fs.rmdirSync(o.daten);
      assert.equal(lauf('verschluesseln', o, wort).code, 1);
      assert.ok(!fs.existsSync(o.daten));
    }
  });

  test('falsches Zugangswort: Exit 1, nichts geändert', () => {
    const o = gefuellt();
    schreibe(o, '2026-12-16-20');
    const [klar, daten] = [stand(o.klar), stand(o.daten)];
    for (const befehl of ['verschluesseln', 'entschluesseln']) {
      const r = lauf(befehl, o, ANDERES);
      assert.equal(r.code, 1);
      assert.match(r.protokoll, /falsches Zugangswort/);
    }
    assert.deepEqual([stand(o.klar), stand(o.daten)], [klar, daten]);
  });

  test('fehlende oder leere ausgabe/ löscht nichts', () => {
    const o = gefuellt();
    const vorher = stand(o.daten);
    fs.readdirSync(o.klar).forEach((n) => fs.rmSync(path.join(o.klar, n)));
    assert.equal(lauf('verschluesseln', o).code, 1);
    fs.rmdirSync(o.klar);
    assert.equal(lauf('verschluesseln', o).code, 1);
    assert.deepEqual(stand(o.daten), vorher);
  });

  test('ohne Ausgaben auf beiden Seiten passiert nichts', () => {
    const o = ordner();
    assert.equal(lauf('verschluesseln', o).code, 0);
    assert.deepEqual(fs.readdirSync(o.daten), []);
  });

  test('defekte Schlüsseldatei wird gemeldet und nie ersetzt', () => {
    const o = gefuellt([SLOT]);
    const p = path.join(o.daten, 'schluessel.json');
    const gut = liesJson(p);
    for (const inhalt of ['', 'kaputt', JSON.stringify({ ...gut, runden: 1000 })]) {
      fs.writeFileSync(p, inhalt);
      const vorher = stand(o.daten);
      for (const befehl of ['verschluesseln', 'entschluesseln']) {
        const r = lauf(befehl, o);
        assert.equal(r.code, 1);
        assert.match(r.protokoll, /schluessel\.json/);
      }
      assert.deepEqual(stand(o.daten), vorher);
    }
  });

  test('Schlüsseldatei fehlt, aber Ausgaben sind da: Exit 1, kein neuer Schlüssel', () => {
    const o = gefuellt([SLOT]);
    fs.rmSync(path.join(o.daten, 'schluessel.json'));
    const vorher = stand(o.daten);
    assert.equal(lauf('verschluesseln', o).code, 1);
    assert.equal(lauf('entschluesseln', o).code, 1);
    assert.deepEqual(stand(o.daten), vorher);
  });

  test('nicht lesbare Ausgabe in ausgabe/: alte Fassung bleibt, kein Inhalt im Protokoll', () => {
    const o = gefuellt();
    const vorher = stand(o.daten);
    fs.writeFileSync(pfad(o.klar, SLOT), `${TITEL} {`);
    fs.writeFileSync(pfad(o.klar, '2026-12-16-20'), JSON.stringify(ausgabe(SLOT))); // falsche Kennung
    const r = lauf('verschluesseln', o);
    assert.equal(r.code, 0);
    assert.match(r.protokoll, /2026-12-16-08\.json/);
    assert.match(r.protokoll, /2026-12-16-20\.json/);
    assert.deepEqual(stand(o.daten), vorher);
    fs.writeFileSync(pfad(o.klar, SLOT2), TITEL);
    assert.equal(lauf('verschluesseln', o).code, 1);
    assert.deepEqual(stand(o.daten), vorher);
  });

  test('fremde Dateien bleiben unberührt und werden nicht übernommen', () => {
    const o = gefuellt();
    const fremd = ['notiz.json', '2026-99-99-08.json', '2026-12-16-09.json', '2026-12-16-08.json.bak', 'x2026-12-16-08.json'];
    for (const n of fremd) {
      fs.writeFileSync(path.join(o.daten, n), 'fremd');
      fs.writeFileSync(path.join(o.klar, `k${n}`), 'fremd');
    }
    fs.mkdirSync(pfad(o.daten, '2026-12-14-08'));
    assert.equal(lauf('verschluesseln', o).code, 0);
    assert.equal(lauf('entschluesseln', o).code, 0);
    for (const n of fremd) assert.equal(fs.readFileSync(path.join(o.daten, n), 'utf8'), 'fremd');
    assert.deepEqual(fs.readdirSync(o.daten).sort(), [...fremd, '2026-12-14-08.json', `${SLOT}.json`, `${SLOT2}.json`, 'index.json', 'schluessel.json'].sort());
  });
});

describe('entschluesseln', () => {
  test('noch keine Schlüsseldatei: Exit 0, nichts zu tun', () => {
    const o = ordner();
    fs.rmdirSync(o.daten);
    fs.rmdirSync(o.klar);
    assert.equal(lauf('entschluesseln', o).code, 0);
    assert.ok(!fs.existsSync(o.klar) && !fs.existsSync(o.daten));
  });

  test('Zugangswort fehlt: Exit 1', () => {
    const o = gefuellt([SLOT]);
    fs.rmSync(pfad(o.klar, SLOT));
    assert.equal(lauf('entschluesseln', o, null).code, 1);
    assert.deepEqual(fs.readdirSync(o.klar), []);
  });

  test('beschädigte und vertauschte Ausgaben: melden, überspringen, nie löschen', () => {
    const o = gefuellt([SLOT, SLOT2, SLOT3]);
    beschaedige(pfad(o.daten, SLOT));
    fs.copyFileSync(pfad(o.daten, SLOT2), pfad(o.daten, SLOT3)); // Dateien vertauscht
    const vorher = stand(o.daten);
    fs.rmSync(o.klar, { recursive: true });
    let r = lauf('entschluesseln', o);
    assert.equal(r.code, 0);
    assert.match(r.protokoll, /2026-12-16-08\.json/);
    assert.match(r.protokoll, /2026-12-15-20\.json/);
    assert.deepEqual(fs.readdirSync(o.klar), [`${SLOT2}.json`]);
    r = lauf('verschluesseln', o);
    assert.equal(r.code, 0);
    const nachher = stand(o.daten);
    for (const id of [SLOT, SLOT2, SLOT3]) assert.equal(nachher[`${id}.json`], vorher[`${id}.json`]);
    assert.deepEqual(liesJson(path.join(o.daten, 'index.json')).ausgaben, [SLOT2]); // nur lesbare
    schreibe(o, SLOT); // neu erstellt: ersetzt die beschädigte
    assert.equal(lauf('verschluesseln', o).code, 0);
    assert.deepEqual(liesJson(path.join(o.daten, 'index.json')).ausgaben, [SLOT2, SLOT]);
  });
});

describe('Aufruf und Ablage', () => {
  test('entschluesseln zählt überschriebene abweichende Dateien', () => {
    const o = gefuellt([SLOT, SLOT2]);
    assert.match(lauf('entschluesseln', o).protokoll, /überschrieben: 0/);
    schreibe(o, SLOT, ausgabe(SLOT, ' lokal'));
    assert.match(lauf('entschluesseln', o).protokoll, /überschrieben: 1/);
    assert.deepEqual(liesJson(pfad(o.klar, SLOT)), ausgabe(SLOT));
  });

  test('gleiche, verschachtelte und verlinkte Ordner werden abgelehnt', () => {
    const o = ordner();
    schreibe(o, SLOT);
    const link = path.join(path.dirname(o.klar), 'link');
    fs.symlinkSync(o.klar, link, 'junction');
    const vorher = stand(o.klar);
    for (const daten of [o.klar, path.join(o.klar, 'neu', 'data'), path.dirname(o.klar), link, path.join(link, 'data')]) {
      for (const befehl of ['verschluesseln', 'entschluesseln']) {
        assert.equal(lauf(befehl, { klar: o.klar, daten }).code, 1, `${befehl} ${path.basename(daten)}`);
      }
    }
    assert.deepEqual(stand(o.klar), vorher);
    assert.equal(lauf('verschluesseln', { klar: link, daten: o.daten }).code, 0); // Link auf getrennten Ordner ist erlaubt
  });

  test('falsche Aufrufe: Exit 1, Argumente erscheinen nicht im Protokoll', () => {
    const o = ordner();
    schreibe(o, SLOT);
    for (const [befehl, zusatz] of [['loeschen', []], ['verschluesseln', ['geheimes-argument']], ['verschluesseln', ['--wort', 'geheimes-argument']]]) {
      const r = lauf(befehl, o, WORT, zusatz);
      assert.equal(r.code, 1);
      assert.doesNotMatch(r.protokoll, /geheimes-argument/);
    }
    assert.equal(lauf('verschluesseln', { klar: o.klar, daten: o.klar }).code, 1);
    assert.deepEqual(fs.readdirSync(o.daten), []);
    assert.deepEqual(fs.readdirSync(o.klar), [`${SLOT}.json`]);
  });

  test('ausgabe/ ist von Git ausgeschlossen, app/data nicht', () => {
    const git = (...a) => spawnSync('git', a, { cwd: WURZEL, encoding: 'utf8' });
    assert.equal(git('check-ignore', '-q', `ausgabe/${SLOT}.json`).status, 0);
    assert.equal(git('check-ignore', '-q', `app/data/${SLOT}.json`).status, 1);
    assert.equal(git('ls-files', 'ausgabe').stdout, '');
  });
});
