import assert from 'node:assert/strict';
import { test } from 'node:test';
import { baueNotizen, notizenSpeicher, sichtFlaeche, verschmelze } from '../app/js/notizen.js';

function speicherAttrappe(vorhanden = {}) {
  const d = { ...vorhanden };
  return { d, getItem: (k) => (k in d ? d[k] : null), setItem: (k, v) => { d[k] = String(v); }, removeItem: (k) => { delete d[k]; } };
}
const kaputt = { getItem() { throw new Error('gesperrt'); }, setItem() { throw new Error('gesperrt'); }, removeItem() { throw new Error('gesperrt'); } };

test('geschriebener Text wird wieder gelesen', () => {
  const s = notizenSpeicher(speicherAttrappe());
  assert.equal(s.lies(), '');
  assert.equal(s.schreibe('Hallo\nWelt'), true);
  assert.equal(s.lies(), 'Hallo\nWelt');
});

test('wirft der Speicher einen Fehler, ergibt schreibe false', () => {
  const s = notizenSpeicher(kaputt);
  assert.equal(s.schreibe('x'), false);
  assert.equal(s.lies(), '');
  assert.equal(s.pruefe(), false);
});

test('fehlender Speicher stürzt nicht ab', () => {
  for (const leer of [undefined, null]) {
    const s = notizenSpeicher(leer);
    assert.equal(s.schreibe('x'), false);
    assert.equal(s.lies(), '');
  }
});

test('verschmelze: unverändertes Feld übernimmt, geändertes behält beide Texte', () => {
  assert.deepEqual(verschmelze({ feld: 'a', letzter: 'a', neu: 'b' }), { text: 'b', zusammengefuehrt: false, geaendert: true });
  assert.deepEqual(verschmelze({ feld: 'a2', letzter: 'a', neu: 'b' }), { text: 'a2\n\nb', zusammengefuehrt: true, geaendert: true });
  assert.equal(verschmelze({ feld: 'a2', letzter: 'a', neu: 'a' }).text, 'a2');
  assert.equal(verschmelze({ feld: 'x', letzter: 'a', neu: 'x' }).geaendert, false);
});

// Kleine DOM-Attrappe, nur was notizen.js braucht.
class El {
  constructor(tag) {
    Object.assign(this, { tag, kinder: [], attr: {}, ereignisse: {}, value: '', textContent: '', className: '', id: '', fokus: 0, markiert: false, offen: false, style: {} });
  }
  appendChild(k) { this.kinder.push(k); return k; }
  setAttribute(n, w) { this.attr[n] = w; }
  removeAttribute(n) { delete this.attr[n]; }
  addEventListener(n, f) { (this.ereignisse[n] ||= []).push(f); }
  async ausloesen(n, e = {}) { for (const f of this.ereignisse[n] || []) await f(e); }
  focus() { this.fokus++; }
  select() { this.markiert = true; }
  showModal() { this.offen = true; }
  close() { this.offen = false; this.ausloesen('close'); }
}
function dokumentAttrappe({ zwischenablage } = {}) {
  const fenster = new El('window');
  fenster.navigator = zwischenablage ? { clipboard: zwischenablage } : {};
  return {
    defaultView: fenster, body: new El('body'),
    createElement: (t) => new El(t), createElementNS: (_n, t) => new El(t),
    createTextNode: (t) => ({ text: t }),
    execCommand: () => false,
  };
}
const tippe = async (ui, text) => { ui.feld.value = text; await ui.feld.ausloesen('input'); };

test('Eingabe wird gespeichert und angezeigt', async () => {
  const roh = speicherAttrappe({ 'newsapp-notizen': 'alt' });
  const ui = baueNotizen({ speicher: notizenSpeicher(roh), dokument: dokumentAttrappe() });
  assert.equal(ui.feld.value, 'alt');
  assert.equal(ui.status.textContent, 'Wird auf diesem Gerät gespeichert');
  await tippe(ui, 'neu');
  assert.equal(roh.d['newsapp-notizen'], 'neu');
  assert.equal(ui.status.textContent, 'Gespeichert');
});

test('gesperrter Speicher: Meldung, Text bleibt im Feld', async () => {
  const ui = baueNotizen({ speicher: notizenSpeicher(kaputt), dokument: dokumentAttrappe() });
  assert.equal(ui.status.textContent, 'Speichern ist hier nicht möglich');
  await tippe(ui, 'bleibt');
  assert.equal(ui.feld.value, 'bleibt');
  assert.equal(ui.status.textContent, 'Speichern ist hier nicht möglich');
});

test('Reiter öffnet, Schließen und Escape geben den Fokus zurück', () => {
  const ui = baueNotizen({ speicher: notizenSpeicher(speicherAttrappe()), dokument: dokumentAttrappe() });
  ui.lasche.ausloesen('click');
  assert.equal(ui.tafel.offen, true);
  ui.zu.ausloesen('click');
  assert.equal(ui.tafel.offen, false);
  assert.ok(ui.lasche.fokus >= 1);
  const vorher = ui.lasche.fokus;
  ui.tafel.ausloesen('close'); // Escape löst im Browser dieses Ereignis aus
  assert.equal(ui.lasche.fokus, vorher + 1);
});

test('Alles kopieren: Zwischenablage, sonst Text markieren', async () => {
  let gesendet = null;
  const gut = baueNotizen({ speicher: notizenSpeicher(speicherAttrappe()), dokument: dokumentAttrappe({ zwischenablage: { writeText: async (t) => { gesendet = t; } } }) });
  gut.feld.value = 'Text';
  await gut.kopieren.ausloesen('click');
  assert.equal(gesendet, 'Text');
  assert.equal(gut.status.textContent, 'Kopiert');

  const schlecht = baueNotizen({ speicher: notizenSpeicher(speicherAttrappe()), dokument: dokumentAttrappe() });
  schlecht.feld.value = 'Text';
  await schlecht.kopieren.ausloesen('click');
  assert.equal(schlecht.feld.markiert, true);
  assert.equal(schlecht.status.textContent, 'Text ist markiert, bitte selbst kopieren');
});

test('anderes Fenster: unverändertes Feld wird aktualisiert', async () => {
  const roh = speicherAttrappe();
  const doc = dokumentAttrappe();
  const ui = baueNotizen({ speicher: notizenSpeicher(roh), dokument: doc });
  await tippe(ui, 'eins');
  roh.d['newsapp-notizen'] = 'zwei'; // anderes Fenster hat geschrieben
  await doc.defaultView.ausloesen('storage', { key: 'newsapp-notizen' });
  assert.equal(ui.feld.value, 'zwei');
});

test('anderes Fenster: eigene ungespeicherte Eingabe bleibt, beide Texte werden angehängt', async () => {
  const roh = speicherAttrappe();
  const doc = dokumentAttrappe();
  const ui = baueNotizen({ speicher: notizenSpeicher(roh), dokument: doc });
  await tippe(ui, 'eins');
  ui.feld.value = 'eins plus'; // getippt, aber noch nicht gespeichert
  roh.d['newsapp-notizen'] = 'fremd';
  await doc.defaultView.ausloesen('storage', { key: 'newsapp-notizen' });
  assert.equal(ui.feld.value, 'eins plus\n\nfremd');
  assert.equal(roh.d['newsapp-notizen'], 'eins plus\n\nfremd');
  assert.match(ui.status.textContent, /angehängt/);
});

test('Ereignisse zu anderen Schlüsseln werden ignoriert', async () => {
  const roh = speicherAttrappe();
  const doc = dokumentAttrappe();
  const ui = baueNotizen({ speicher: notizenSpeicher(roh), dokument: doc });
  roh.d['newsapp-notizen'] = 'x';
  await doc.defaultView.ausloesen('storage', { key: 'etwas-anderes' });
  assert.equal(ui.feld.value, '');
});

test('sichtFlaeche: nur bei Tastatur, nicht bei Zoom oder fehlenden Werten', () => {
  assert.deepEqual(sichtFlaeche({ height: 400, offsetTop: 0, scale: 1 }, 800), { oben: 0, hoehe: 400 });
  assert.deepEqual(sichtFlaeche({ height: 400, offsetTop: 36.5, scale: 1 }, 800), { oben: 36.5, hoehe: 400 });
  assert.equal(sichtFlaeche({ height: 800, offsetTop: 0, scale: 1 }, 800), null); // keine Tastatur
  assert.equal(sichtFlaeche({ height: 400, offsetTop: 0, scale: 2 }, 800), null); // Zoom mit zwei Fingern
  for (const x of [undefined, null, {}, { height: 0, offsetTop: 0 }, { height: NaN, offsetTop: 0 }]) assert.equal(sichtFlaeche(x, 800), null);
});

test('Seitenfenster folgt dem sichtbaren Bereich, solange es offen ist', () => {
  const dokument = dokumentAttrappe();
  const fenster = dokument.defaultView;
  fenster.innerHeight = 800;
  const sicht = new El('visualViewport');
  Object.assign(sicht, { height: 800, offsetTop: 0, scale: 1 });
  sicht.removeEventListener = (n, f) => { sicht.ereignisse[n] = (sicht.ereignisse[n] || []).filter((g) => g !== f); };
  fenster.visualViewport = sicht;
  const ui = baueNotizen({ speicher: notizenSpeicher(speicherAttrappe()), dokument });
  ui.lasche.ausloesen('click');
  assert.equal(ui.tafel.style.height, '');
  Object.assign(sicht, { height: 450, offsetTop: 20 });
  sicht.ausloesen('resize');
  assert.deepEqual([ui.tafel.style.top, ui.tafel.style.height], ['20px', '450px']);
  Object.assign(sicht, { height: 800, offsetTop: 0 }); // Tastatur weg
  sicht.ausloesen('resize');
  assert.deepEqual([ui.tafel.style.top, ui.tafel.style.height, ui.tafel.style.paddingBottom], ['', '', '']);
  Object.assign(sicht, { height: 450 });
  sicht.ausloesen('resize');
  ui.zu.ausloesen('click');
  assert.equal(ui.tafel.style.height, '', 'beim Schließen zurückgesetzt');
  assert.equal((sicht.ereignisse.resize || []).length, 0, 'nach dem Schließen kein Beobachter mehr');
});
