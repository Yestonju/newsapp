import assert from 'node:assert/strict';
import { describe, test } from 'node:test';
import { ALLE, BEREICHE, DIREKTLINKS, HAUPTBEREICHE, ausgabeName, ausgabenAus, bereichName, datumText, direktlinks,
  istVeraltet, meldungenZu, ordneAusgabe, quellenName, sichereUrl } from '../app/js/logik.js';

const ID = '2026-12-16-08';
const meldung = (mehr = {}) => ({ bereich: 'medizin', titel: 'Titel', text: 'Text', quelle: 'Quelle',
  url: 'https://example.org/a', zeit: '2026-12-16T05:00:00+00:00', sprache: 'de', ki: false, wichtig: 3, ...mehr });
const ausgabe = (mehr = {}) => ({ id: ID, erstellt: '2026-12-16T06:58:00+01:00',
  titelseite: { oben: [], ausserdem: [], spalten: {} }, themen: {}, meldungen: {}, ...mehr });

describe('istVeraltet', () => {
  const erstellt = '2026-12-16T06:00:00+01:00';
  test('genau 14 Stunden ist nicht veraltet', () => {
    assert.equal(istVeraltet(erstellt, new Date('2026-12-16T20:00:00+01:00')), false);
  });
  test('14 Stunden und 1 Minute ist veraltet', () => {
    assert.equal(istVeraltet(erstellt, new Date('2026-12-16T20:01:00+01:00')), true);
  });
  test('ohne lesbares Datum ist veraltet', () => {
    assert.equal(istVeraltet('unsinn', new Date()), true);
    assert.equal(istVeraltet(undefined, new Date()), true);
  });
});

describe('ausgabeName', () => {
  test('nennt Wochentag, Datum und Uhrzeit', () => {
    assert.equal(ausgabeName('2026-12-16-08'), 'Mittwoch, 16. Dezember, 8 Uhr');
    assert.equal(ausgabeName('2027-01-01-20'), 'Freitag, 1. Januar, 20 Uhr');
  });
  test('Ungültiges ergibt einen leeren Text', () => {
    for (const id of ['', '2026-12-16', '2026-12-16-09', '2026-02-30-08', '../x', null]) assert.equal(ausgabeName(id), '');
  });
});

describe('sichereUrl', () => {
  test('lässt https durch', () => {
    assert.equal(sichereUrl('https://example.org/a?b=1#c'), 'https://example.org/a?b=1#c');
  });
  test('alles andere ergibt null', () => {
    for (const url of ['javascript:alert(1)', ' javascript:alert(1)', 'http://example.org', 'data:text/html,x',
      '//example.org', '/pfad', 'https://', 'https://nutzer:wort@example.org/', '', null, undefined, {}]) {
      assert.equal(sichereUrl(url), null, String(url));
    }
  });
});

describe('Bereiche', () => {
  test('18 verschiedene, zuerst die Hauptbereiche', () => {
    assert.equal(BEREICHE.length, 18);
    assert.equal(new Set(BEREICHE.map((b) => b.id)).size, 18);
    assert.deepEqual(BEREICHE.slice(0, 4).map((b) => b.id), HAUPTBEREICHE);
    assert.equal(bereichName('umwelt'), 'Umwelt und Klima');
    assert.equal(bereichName('gibtsnicht'), '');
  });
});

describe('ausgabenAus', () => {
  test('neueste zuerst, ohne Doppelte und Ungültige', () => {
    assert.deepEqual(ausgabenAus({ ausgaben: ['2026-12-15-20', '2026-12-16-08', '../x', 5, '2026-12-16-08'] }),
      ['2026-12-16-08', '2026-12-15-20']);
  });
  test('höchstens 7 Tage vor der neuesten', () => {
    assert.deepEqual(ausgabenAus({ ausgaben: ['2026-12-16-08', '2026-12-09-08', '2026-12-08-20'] }),
      ['2026-12-16-08', '2026-12-09-08']);
  });
  test('leer ist erlaubt, falsche Form ergibt null', () => {
    assert.deepEqual(ausgabenAus({ ausgaben: [] }), []);
    for (const x of [null, {}, [], { ausgaben: 'x' }]) assert.equal(ausgabenAus(x), null);
  });
});

describe('datumText', () => {
  const jetzt = new Date('2026-12-16T12:00:00Z');
  test('erst nach mehr als 24 Stunden', () => {
    assert.equal(datumText('2026-12-15T12:00:00Z', jetzt), '');
    assert.equal(datumText('2026-12-15T11:59:00Z', jetzt), '15. Dezember');
  });
  test('rechnet in Wiener Zeit', () => {
    assert.equal(datumText('2026-12-13T23:30:00Z', jetzt), '14. Dezember');
  });
  test('ohne lesbare Zeit leer', () => assert.equal(datumText('', jetzt), ''));
});

describe('quellenName', () => {
  test('derstandard.at bekommt die verlangte Schreibweise', () => {
    assert.equal(quellenName(meldung({ quelle: 'Der Standard Web', url: 'https://www.derstandard.at/story/1' })), 'derStandard.at');
  });
  test('andere bleiben, auch ähnliche Adressen', () => {
    assert.equal(quellenName(meldung()), 'Quelle');
    assert.equal(quellenName(meldung({ url: 'https://falschderstandard.at/' })), 'Quelle');
    assert.equal(quellenName(meldung({ url: 'javascript:1' })), 'Quelle');
  });
});

describe('ordneAusgabe', () => {
  test('löst Kennungen auf und behält die Reihenfolge', () => {
    const a = ordneAusgabe(ausgabe({
      titelseite: { oben: ['b', 'a'], ausserdem: ['c'], spalten: { medizin: ['d'], psychologie: [], weltpolitik: ['e'] } },
      meldungen: Object.fromEntries(['a', 'b', 'c', 'd', 'e'].map((i) => [i, meldung({ titel: i })])),
    }), ID);
    assert.deepEqual(a.oben.map((m) => m.titel), ['b', 'a']);
    assert.deepEqual(a.ausserdem.map((m) => m.titel), ['c']);
    assert.deepEqual(a.spalten.map((s) => [s.bereich, s.meldungen.length]), [['medizin', 1], ['weltpolitik', 1]]);
  });
  test('Verweise ins Leere und unbrauchbare Meldungen entfallen', () => {
    const a = ordneAusgabe(ausgabe({
      titelseite: { oben: ['fehlt', 'constructor', 'ohne', 'fremd', 'gut'] },
      meldungen: { ohne: meldung({ titel: ' ' }), fremd: meldung({ bereich: 'x' }), gut: meldung({ text: null }) },
    }), ID);
    assert.deepEqual(a.oben.map((m) => [m.id, m.text]), [['gut', '']]);
    assert.deepEqual(a.ausserdem, []);
    assert.deepEqual(a.spalten, []);
    assert.deepEqual(meldungenZu(a, ALLE), []);
  });
  test('falsche Form oder falsche Kennung ergibt null', () => {
    for (const x of [null, [], 'x', {}, ausgabe({ id: '2026-12-16-14' }), ausgabe({ meldungen: null })]) {
      assert.equal(ordneAusgabe(x, ID), null);
    }
  });
});

describe('meldungenZu', () => {
  test('ein Bereich behält die Reihenfolge der Ausgabe, ein leerer ist leer', () => {
    const a = ordneAusgabe(ausgabe({ themen: { medizin: ['a', 'b'] },
      meldungen: { a: meldung({ wichtig: 1 }), b: meldung({ wichtig: 5 }) } }), ID);
    assert.deepEqual(meldungenZu(a, 'medizin').map((m) => m.id), ['a', 'b']);
    assert.deepEqual(meldungenZu(a, 'sport'), []);
  });
  test('Alle: nach Wichtigkeit, dann Zeit, ohne Doppelte', () => {
    const a = ordneAusgabe(ausgabe({ themen: { medizin: ['alt', 'neu'], sport: ['top', 'neu'] }, meldungen: {
      alt: meldung({ zeit: '2026-12-16T01:00:00Z' }), neu: meldung({ zeit: '2026-12-16T04:00:00+01:00' }),
      top: meldung({ bereich: 'sport', wichtig: 5, zeit: '2026-12-10T00:00:00Z' }),
    } }), ID);
    assert.deepEqual(meldungenZu(a, ALLE).map((m) => m.id), ['top', 'neu', 'alt']);
  });
  test('Alle: höchstens 60', () => {
    const ids = Array.from({ length: 70 }, (_, i) => `m${i}`);
    const a = ordneAusgabe(ausgabe({ themen: { medizin: ids },
      meldungen: Object.fromEntries(ids.map((i) => [i, meldung()])) }), ID);
    assert.equal(meldungenZu(a, ALLE).length, 60);
  });
});

describe('direktlinks', () => {
  const namen = (b) => direktlinks(b).map((l) => l.name);
  test('passend zum Bereich', () => {
    assert.deepEqual(namen('bildung'), ['ZEIT Campus', 'Guardian Education', 'bpb']);
    assert.deepEqual(namen('ki'), ['The Decoder', 'MIT Technology Review']);
    assert.ok(namen('weltpolitik').includes('BBC World'));
    assert.deepEqual(namen('sport'), []);
  });
  test('Alle zeigt jede Seite, jede hat sichere Adresse und bekannte Bereiche', () => {
    assert.equal(direktlinks(ALLE).length, 10);
    for (const l of DIREKTLINKS) {
      assert.equal(sichereUrl(l.url), l.url);
      assert.ok(l.bereiche.length && l.bereiche.every(bereichName), l.name);
    }
  });
});
