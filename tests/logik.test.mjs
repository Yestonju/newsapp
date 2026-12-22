import assert from 'node:assert/strict';
import { describe, test } from 'node:test';
import { ALLE, BEREICHE, DIREKTLINKS, HAUPTBEREICHE, ausgabeName, ausgabenAus, bereichName, datumText, direktlinks,
  istIosImBrowser, istVeraltet, leseminuten, meldungenZu, neuesteAktion, offlineStandText, ordneAusgabe, quellenName,
  quellenteile, sichereUrl } from '../app/js/logik.js';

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

describe('quellenteile', () => {
  const jetzt = new Date('2026-12-16T12:00:00+01:00');
  const lies = (mehr) => ordneAusgabe(ausgabe({ titelseite: { oben: ['a'] }, meldungen: { a: meldung(mehr) } }), ID).oben[0];
  const texte = (m) => quellenteile(m, jetzt).map((t) => t.text);

  test('ohne Autor und Lizenz: Quelle, Original', () => {
    assert.deepEqual(texte(lies()), ['Quelle', 'Original\u00a0lesen']);
  });
  test('Reihenfolge: Autor, Quelle, Datum, Hinweise, Lizenz, Original', () => {
    const m = lies({ autor: 'Anna Muster', lizenz: 'CC BY 4.0', lizenz_url: 'https://creativecommons.org/licenses/by/4.0/',
      zeit: '2026-12-14T10:00:00+01:00', sprache: 'en', ki: true });
    const teile = quellenteile(m, jetzt);
    assert.deepEqual(teile.map((t) => t.text), ['Von Anna Muster', 'Quelle', '14.\u00a0Dezember', 'Original auf Englisch',
      'Überschrift von KI geändert', 'Lizenz\u00a0CC\u00a0BY\u00a04.0', 'Original\u00a0lesen']);
    assert.equal(teile[5].url, 'https://creativecommons.org/licenses/by/4.0/');
    assert.equal(teile[6].original, true);
    assert.equal(teile[0].url, null);
  });
  test('Lizenz ohne sichere Adresse ist nur Text', () => {
    for (const lizenz_url of ['', 'javascript:alert(1)', 'http://x.org/', undefined]) {
      const teile = quellenteile(lies({ lizenz: 'CC0', lizenz_url }), jetzt);
      assert.deepEqual(teile.map((t) => [t.text, t.url]).slice(1, 2), [['Lizenz\u00a0CC0', null]], String(lizenz_url));
    }
  });
  test('lange Lizenz darf umbrechen, unsichere Original-Adresse entfällt', () => {
    const lang = 'Creative Commons Namensnennung Weitergabe 4.0';
    const teile = quellenteile(lies({ lizenz: lang, url: 'http://example.org' }), jetzt);
    assert.equal(teile.at(-1).text, `Lizenz\u00a0${lang}`);
    assert.ok(!teile.some((t) => t.original));
  });
  test('ältere Ausgaben ohne die neuen Felder gehen', () => {
    const m = lies();
    assert.deepEqual([m.autor, m.lizenz, m.lizenzUrl], ['', '', '']);
    assert.deepEqual(texte({ quelle: 'Q', url: 'https://example.org/', zeit: null, sprache: 'de' }), ['Q', 'Original\u00a0lesen']);
  });
});

describe('istIosImBrowser', () => {
  const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 Version/17.4 Mobile/15E148 Safari/604.1';
  const MAC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.4 Safari/605.1.15';
  test('iPhone im Browser: ja, als App vom Home-Bildschirm: nein', () => {
    assert.equal(istIosImBrowser({ userAgent: IPHONE }), true);
    assert.equal(istIosImBrowser({ userAgent: IPHONE, alsApp: true }), false);
  });
  test('iPadOS meldet sich als Mac mit Touch-Bedienung', () => {
    assert.equal(istIosImBrowser({ userAgent: MAC, platform: 'MacIntel', beruehrungen: 5 }), true);
    assert.equal(istIosImBrowser({ userAgent: MAC, platform: 'MacIntel', beruehrungen: 5, alsApp: true }), false);
  });
  test('Mac ohne Touch, Windows und Android: nein', () => {
    assert.equal(istIosImBrowser({ userAgent: MAC, platform: 'MacIntel', beruehrungen: 0 }), false);
    assert.equal(istIosImBrowser({ userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120', platform: 'Win32', beruehrungen: 10 }), false);
    assert.equal(istIosImBrowser({ userAgent: 'Mozilla/5.0 (Linux; Android 14) Chrome/120 Mobile', platform: 'Linux armv8l', beruehrungen: 5 }), false);
    assert.equal(istIosImBrowser(), false);
  });
});

describe('neuesteAktion', () => {
  const a = { gezeigtId: 'alt', neuesteId: 'neu' };
  test('nichts, wenn die neueste gezeigt wird oder schon wartet', () => {
    assert.equal(neuesteAktion({ gezeigtId: 'neu', neuesteId: 'neu' }), 'nichts');
    assert.equal(neuesteAktion({ ...a, wartendeId: 'neu' }), 'nichts');
    assert.equal(neuesteAktion({ gezeigtId: 'alt', neuesteId: undefined }), 'nichts');
  });
  test('eine überholte wartende Ausgabe wird ersetzt', () => {
    assert.equal(neuesteAktion({ ...a, wartendeId: 'mittel' }), 'laden');
  });
  test('nach dem Laden: wechseln nur wenn unberührt, sonst Knopf', () => {
    assert.equal(neuesteAktion({ ...a, geladen: true, unberuehrt: true }), 'wechseln');
    assert.equal(neuesteAktion({ ...a, geladen: true }), 'knopf');
  });
});

describe('volltext', () => {
  const lies = (mehr) => ordneAusgabe(ausgabe({ titelseite: { oben: ['a'] }, meldungen: { a: meldung(mehr) } }), ID).oben[0];

  test('behält nur gültige Paare mit bekannter Art und nicht leerem Text', () => {
    const m = lies({
      volltext: [
        ['h', '  Abschnitt  '],
        ['p', 'Erster Absatz.'],
        ['l', 'Punkt eins'],
        ['z', 'Ein Zitat.'],
        ['x', 'Unbekannte Art'],
        ['p', '   '],
        ['p', 42],
        ['p'],
        ['p', 'zu', 'lang'],
        null,
        'kein Paar',
      ],
    });
    assert.deepEqual(m.volltext, [
      ['h', 'Abschnitt'],
      ['p', 'Erster Absatz.'],
      ['l', 'Punkt eins'],
      ['z', 'Ein Zitat.'],
    ]);
  });

  test('fehlendes oder falsches Feld ergibt eine leere Liste (ältere Ausgaben)', () => {
    for (const wert of [undefined, null, 'Text', {}, 5, [['x', 'weg'], ['p', '']]]) {
      assert.deepEqual(lies({ volltext: wert }).volltext, []);
    }
  });
});

describe('leseminuten', () => {
  const woerter = (n) => Array.from({ length: n }, (_, i) => `wort${i}`).join(' ');

  test('200 Wörter pro Minute, mindestens 1', () => {
    assert.equal(leseminuten([]), 1);
    assert.equal(leseminuten([['p', 'Kurzer Satz.']]), 1);
    assert.equal(leseminuten([['p', woerter(200)]]), 1);
    assert.equal(leseminuten([['p', woerter(299)]]), 1);
    assert.equal(leseminuten([['p', woerter(300)]]), 2);
    assert.equal(leseminuten([['h', woerter(100)], ['p', woerter(900)], ['l', woerter(150)], ['z', woerter(50)]]), 6);
  });

  test('ungültige Eingaben ergeben 1', () => {
    assert.equal(leseminuten(null), 1);
    assert.equal(leseminuten([null, ['p', '']]), 1);
  });
});

describe('offlineStandText', () => {
  test('während des Speicherns', () => {
    assert.equal(offlineStandText({ laedt: true, moeglich: true }), 'Ausgaben werden für offline gespeichert');
  });

  test('nach dem Speichern: Einzahl, Mehrzahl und neuestes Datum ohne Wochentag', () => {
    assert.equal(
      offlineStandText({ ids: ['2026-12-21-08'] }),
      'Offline gespeichert: 1 Ausgabe, zuletzt 21. Dezember, 8 Uhr',
    );
    const zwoelf = [
      '2026-12-18-08', '2026-12-18-14', '2026-12-18-20',
      '2026-12-19-08', '2026-12-19-14', '2026-12-19-20',
      '2026-12-20-08', '2026-12-20-14', '2026-12-20-20',
      '2026-12-21-08', '2026-12-21-14', '2026-12-21-20',
    ];
    assert.equal(
      offlineStandText({ ids: zwoelf }),
      'Offline gespeichert: 12 Ausgaben, zuletzt 21. Dezember, 20 Uhr',
    );
  });

  test('ohne Service Worker oder ohne gültige Ausgaben leer', () => {
    assert.equal(offlineStandText({ ids: ['2026-12-21-20'], moeglich: false }), '');
    assert.equal(offlineStandText({ laedt: true, moeglich: false }), '');
    assert.equal(offlineStandText({ ids: [] }), '');
    assert.equal(offlineStandText({ ids: ['kaputt', null] }), '');
  });
});
