import assert from 'node:assert/strict';
import { describe, test } from 'node:test';
import { LESER_HINWEIS, baueLeser, gruppiereBloecke } from '../app/js/lesen.js';
import { quellzeile } from '../app/js/ansicht.js';

describe('gruppiereBloecke', () => {
  test('fasst aufeinanderfolgende Listenpunkte zusammen und behält andere Blöcke', () => {
    const eingabe = [
      ['h', 'Einstieg'],
      ['p', 'Absatz eins.'],
      ['l', 'Punkt A'],
      ['l', 'Punkt B'],
      ['z', 'Ein Zitat.'],
      ['l', 'Punkt C'],
      ['p', 'Schluss.'],
    ];
    assert.deepEqual(gruppiereBloecke(eingabe), [
      { art: 'h', text: 'Einstieg' },
      { art: 'p', text: 'Absatz eins.' },
      { art: 'l', punkte: ['Punkt A', 'Punkt B'] },
      { art: 'z', text: 'Ein Zitat.' },
      { art: 'l', punkte: ['Punkt C'] },
      { art: 'p', text: 'Schluss.' },
    ]);
  });

  test('leere Liste, nur Listenpunkte und ungültige Einträge', () => {
    assert.deepEqual(gruppiereBloecke([]), []);
    assert.deepEqual(gruppiereBloecke(null), []);
    assert.deepEqual(gruppiereBloecke([['l', 'Eins'], ['x', 'Weg'], ['p', '  '], ['l', 'Zwei']]), [
      { art: 'l', punkte: ['Eins', 'Zwei'] },
    ]);
  });
});

class Klassen {
  constructor() { this.werte = new Set(); }
  add(k) { this.werte.add(k); }
  remove(k) { this.werte.delete(k); }
  contains(k) { return this.werte.has(k); }
}

class El {
  constructor(tag) {
    Object.assign(this, {
      tag, kinder: [], attr: {}, ereignisse: {}, textContent: '', className: '', id: '', lang: '',
      href: '', target: '', rel: '', type: '', open: false, scrollTop: 0, fokus: 0, letzteFokusOpt: null,
      isConnected: true, classList: new Klassen(),
    });
  }
  append(...teile) { this.kinder.push(...teile); }
  replaceChildren(...teile) { this.kinder = [...teile]; }
  setAttribute(n, w) { this.attr[n] = w; }
  removeAttribute(n) { delete this.attr[n]; }
  hasAttribute(n) { return n in this.attr; }
  addEventListener(n, f) { (this.ereignisse[n] ||= []).push(f); }
  ausloesen(n, e = {}) { for (const f of this.ereignisse[n] || []) f(e); }
  focus(opt) { this.fokus++; this.letzteFokusOpt = opt ?? null; }
  showModal() { this.open = true; }
  close() { this.open = false; this.ausloesen('close'); }
}

function dokumentAttrappe() {
  const verlauf = { eintraege: [null], zeiger: 0, backAufrufe: 0 };
  const fenster = new El('window');
  fenster.navigator = {};
  fenster.history = {
    get state() { return verlauf.eintraege[verlauf.zeiger]; },
    pushState(s) {
      verlauf.eintraege = verlauf.eintraege.slice(0, verlauf.zeiger + 1);
      verlauf.eintraege.push(s);
      verlauf.zeiger++;
    },
    back() {
      verlauf.backAufrufe++;
      if (verlauf.zeiger > 0) {
        verlauf.zeiger--;
        fenster.ausloesen('popstate');
      }
    },
  };
  const dokument = {
    defaultView: fenster,
    body: new El('body'),
    activeElement: null,
    createElement: (t) => new El(t),
    createElementNS: (_ns, t) => new El(t),
  };
  return { dokument, fenster, verlauf };
}

const beispielMeldung = (mehr = {}) => ({
  id: 'm1',
  bereich: 'medizin',
  titel: 'Neue Studie zu Schlaf',
  text: 'Kurztext',
  quelle: 'Beispielzeitung',
  autor: 'Anna Muster',
  lizenz: 'CC BY 4.0',
  lizenzUrl: 'https://creativecommons.org/licenses/by/4.0/',
  url: 'https://example.org/artikel',
  zeit: '2020-01-01T10:00:00Z',
  sprache: 'de',
  ki: false,
  volltext: [
    ['h', 'Wichtige Ergebnisse'],
    ['p', 'Absatz mit <b>Klartext</b>.'],
    ['l', 'Erstens'],
    ['l', 'Zweitens'],
    ['z', 'Ein ruhiges Zitat.'],
  ],
  ...mehr,
});

describe('baueLeser', () => {
  test('baut Thema, Überschrift, Quellenzeile, Blöcke, Hinweis und lang="en"', () => {
    const { dokument, fenster } = dokumentAttrappe();
    const leser = baueLeser({ dokument, fenster });
    leser.oeffne(beispielMeldung({ sprache: 'en', ki: false }));

    const [thema, titel, quelle, text, hinweis] = leser.inhalt.kinder;
    assert.equal(thema.className, 'ressort');
    assert.equal(titel.tag, 'h2');
    assert.equal(titel.id, 'leser-titel');
    assert.equal(titel.lang, 'en');
    assert.equal(quelle.className, 'quelle');
    assert.equal(text.className, 'leser-text');
    assert.equal(text.lang, 'en');
    assert.deepEqual(text.kinder.map((k) => k.tag), ['h3', 'p', 'ul', 'blockquote']);
    assert.equal(text.kinder[1].textContent, 'Absatz mit <b>Klartext</b>.');
    assert.deepEqual(text.kinder[2].kinder.map((li) => [li.tag, li.textContent]), [['li', 'Erstens'], ['li', 'Zweitens']]);
    assert.equal(text.kinder[3].textContent, 'Ein ruhiges Zitat.');
    assert.equal(hinweis.textContent, LESER_HINWEIS);
    assert.equal(hinweis.lang, '');
  });

  test('jeder Artikel beginnt oben, auch nach dem Schließen mitten im Text', () => {
    const { dokument, fenster } = dokumentAttrappe();
    const leser = baueLeser({ dokument, fenster });
    // Wie der Browser: Beim Anzeigen kommt die alte Rollposition des Dialogs zurück.
    leser.dialog.showModal = function () { this.open = true; this.scrollTop = 3000; };
    leser.oeffne(beispielMeldung(), new El('button'));
    assert.equal(leser.dialog.scrollTop, 0);
  });

  test('Schließen per Knopf und Escape: genau ein history.back(), Fokus kehrt zurück', () => {
    const { dokument, fenster, verlauf } = dokumentAttrappe();
    const leser = baueLeser({ dokument, fenster });
    const knopf = new El('button');

    leser.oeffne(beispielMeldung(), knopf);
    assert.equal(leser.dialog.open, true);
    assert.equal(dokument.body.classList.contains('leser-offen'), true);
    assert.equal(verlauf.zeiger, 1);
    // Der Browser darf beim Zurück nicht selbst rollen: Oben kann inzwischen ein Knopf dazugekommen sein.
    assert.equal(fenster.history.scrollRestoration, 'manual');

    leser.zu.ausloesen('click');
    assert.equal(leser.dialog.open, false);
    assert.equal(dokument.body.classList.contains('leser-offen'), false);
    assert.equal(verlauf.backAufrufe, 1);
    assert.equal(verlauf.zeiger, 0);
    assert.equal(knopf.fokus, 1);
    assert.deepEqual(knopf.letzteFokusOpt, { preventScroll: true });

    // Zweites Öffnen, diesmal Schließen über Escape (Browser löst close-Ereignis aus)
    leser.oeffne(beispielMeldung(), knopf);
    assert.equal(verlauf.zeiger, 1);
    leser.dialog.close();
    assert.equal(verlauf.backAufrufe, 2);
    assert.equal(verlauf.zeiger, 0);
    assert.equal(knopf.fokus, 2);
  });

  test('Zurück-Geste (popstate) schließt ohne zweites history.back()', () => {
    const { dokument, fenster, verlauf } = dokumentAttrappe();
    const leser = baueLeser({ dokument, fenster });
    const knopf = new El('button');

    leser.oeffne(beispielMeldung(), knopf);
    assert.equal(verlauf.zeiger, 1);

    // Simuliert die Zurück-Geste des Browsers: Zeiger geht eins zurück, dann feuert popstate
    verlauf.zeiger--;
    fenster.ausloesen('popstate');

    assert.equal(leser.dialog.open, false);
    assert.equal(verlauf.backAufrufe, 0);
    assert.equal(knopf.fokus, 1);
  });
});

describe('quellzeile und Leseliste', () => {
  test('zeigt den Leselisten-Knopf nur am iPhone, ohne Volltext und mit navigator.share, ignoriert AbortError', async () => {
    const geteilt = [];
    const { dokument, fenster } = dokumentAttrappe();
    fenster.navigator.share = async (daten) => {
      geteilt.push(daten);
      const err = new Error('abgebrochen');
      err.name = 'AbortError';
      throw err;
    };

    const amPc = quellzeile(beispielMeldung({ volltext: [] }), { dokument });
    assert.equal(amPc.kinder.find((k) => k?.className === 'merken'), undefined);
    fenster.navigator.userAgent = 'Mozilla/5.0 (iPhone; CPU iPhone OS 26_0 like Mac OS X)';

    const ohneVolltext = quellzeile(beispielMeldung({ volltext: [] }), { dokument });
    const merken = ohneVolltext.kinder.find((k) => k?.className === 'merken');
    assert.ok(merken);
    assert.equal(merken.textContent, 'Teilen und in Leseliste sichern');
    await merken.ausloesen('click');
    assert.deepEqual(geteilt, [{ title: 'Neue Studie zu Schlaf', url: 'https://example.org/artikel' }]);

    const mitVolltext = quellzeile(beispielMeldung(), { dokument });
    assert.equal(mitVolltext.kinder.find((k) => k?.className === 'merken'), undefined);

    delete fenster.navigator.share;
    const ohneShare = quellzeile(beispielMeldung({ volltext: [] }), { dokument });
    assert.equal(ohneShare.kinder.find((k) => k?.className === 'merken'), undefined);
  });
});
