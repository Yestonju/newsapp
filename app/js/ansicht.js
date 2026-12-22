// Baut Titelseite und Themen. Texte aus Daten kommen nur über textContent in die Seite, Adressen nur über sichereUrl.
import { ALLE, BEREICHE, bereichName, direktlinks, istIos, leseminuten, meldungenZu, quellenteile, sichereUrl } from './logik.js';

const SVG = 'http://www.w3.org/2000/svg';
const $ = (id) => document.getElementById(id);
let artikelOeffner = () => {};

/** Verbindet den Knopf "Ganzen Artikel lesen" mit dem Leser. */
export function richteLeserEin(oeffne) {
  artikelOeffner = oeffne;
}

function el(tag, klasse, text, dokument = document) {
  const e = dokument.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined) e.textContent = text;
  return e;
}

function icon(name, dokument = document) {
  const svg = dokument.createElementNS(SVG, 'svg');
  svg.setAttribute('class', 'i');
  svg.setAttribute('aria-hidden', 'true');
  const use = dokument.createElementNS(SVG, 'use');
  use.setAttribute('href', `#i-${name}`);
  svg.append(use);
  return svg;
}

function externerLink(adresse, text, dokument = document) {
  const url = sichereUrl(adresse);
  if (!url) return null;
  const a = el('a', '', text, dokument);
  a.href = url;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
  return a;
}

// ---------------------------------------------------------------- Meldung

/** Anreißertext, auf 4 Zeilen begrenzt. Der Knopf erscheint erst, wenn `messeTexte` einen längeren Text findet. */
function teaser(m) {
  const p = el('p', 'teaser kurz', m.text);
  if (m.sprache === 'en') p.lang = 'en';
  const knopf = el('button', 'alles');
  knopf.type = 'button';
  knopf.hidden = true;
  const wort = el('span', '', 'Mehr anzeigen');
  knopf.append(wort, icon('mehr'));
  knopf.setAttribute('aria-expanded', 'false');
  const wechsle = () => {
    const auf = !p.classList.toggle('kurz');
    knopf.setAttribute('aria-expanded', String(auf));
    wort.textContent = auf ? 'Weniger anzeigen' : 'Mehr anzeigen';
  };
  knopf.addEventListener('click', wechsle);
  p.addEventListener('click', () => {
    if (!knopf.hidden && getSelection().isCollapsed) wechsle(); // Markieren von Text klappt nichts um
  });
  return [p, knopf];
}

/** Zeigt "Mehr anzeigen" nur dort, wo der Text wirklich abgeschnitten ist. Erst alles messen, dann ändern. */
function messeTexte(bereich) {
  const gemessen = [...bereich.querySelectorAll('.teaser.kurz')].map((p) => [p, p.scrollHeight > p.clientHeight + 1]);
  for (const [p, zuLang] of gemessen) {
    p.classList.toggle('lang', zuLang);
    p.nextElementSibling.hidden = !zuLang;
  }
}

function leseKnopf(m) {
  const minuten = leseminuten(m.volltext);
  const beschriftung = `Ganzen Artikel lesen, ${minuten}\u00a0Min.`;
  const knopf = el('button', 'lesen-knopf', beschriftung);
  knopf.type = 'button';
  knopf.setAttribute('aria-label', `${beschriftung}: ${m.titel}`);
  knopf.addEventListener('click', () => artikelOeffner(m, knopf));
  return knopf;
}

function merkenKnopf(m, dokument) {
  const nav = dokument.defaultView?.navigator ?? globalThis.navigator;
  const url = sichereUrl(m.url);
  if (m.volltext?.length || !url || typeof nav?.share !== 'function') return null;
  // Nur das Teilen-Menü von iPhone und iPad kennt die Leseliste
  if (!istIos({ userAgent: nav.userAgent, platform: nav.platform, beruehrungen: nav.maxTouchPoints })) return null;
  const knopf = el('button', 'merken', 'Teilen und in Leseliste sichern', dokument);
  knopf.type = 'button';
  knopf.setAttribute('aria-label', `Teilen und in Leseliste sichern: ${m.titel}`);
  knopf.addEventListener('click', async () => {
    const ziel = sichereUrl(m.url);
    if (!ziel) return;
    try {
      await nav.share({ title: m.titel, url: ziel });
    } catch (e) {
      if (e?.name === 'AbortError') return;
    }
  });
  return knopf;
}

export function quellzeile(m, { mitMerken = true, dokument = document } = {}) {
  const p = el('p', 'quelle', undefined, dokument);
  quellenteile(m, new Date()).forEach((teil, i, alle) => {
    const trenner = i < alle.length - 1 ? ', ' : '';
    const link = teil.url ? externerLink(teil.url, teil.text, dokument) : null;
    if (link) {
      if (teil.original) {
        link.className = 'original-link';
        link.setAttribute('aria-label', `Original lesen: ${m.titel}`);
      }
      p.append(link);
      if (teil.original) p.append(el('span', 'netz-hinweis', ' (braucht Internet)', dokument));
      if (trenner) p.append(trenner);
    } else {
      p.append(el('span', '', teil.text + trenner, dokument));
    }
  });
  if (mitMerken) {
    const merken = merkenKnopf(m, dokument);
    if (merken) p.append(' ', merken);
  }
  return p;
}

export function ressort(m, mitIcon, dokument = document) {
  const zeile = el('div', 'ressort', undefined, dokument);
  if (mitIcon) zeile.append(icon(m.bereich, dokument));
  zeile.append(el('span', '', bereichName(m.bereich), dokument));
  return zeile;
}

function inhalt(m, rang) {
  const titel = el(rang, '', m.titel);
  if (m.sprache === 'en' && !m.ki) titel.lang = 'en'; // unveränderte Überschrift ist noch englisch
  return [titel, ...(m.text ? teaser(m) : []), ...(m.volltext?.length ? [leseKnopf(m)] : []), quellzeile(m)];
}

function artikel(m, rang, mitRessort = true) {
  const a = el('article');
  if (mitRessort) a.append(ressort(m, true));
  a.append(...inhalt(m, rang));
  return a;
}

// ---------------------------------------------------------------- Titelseite

function baueOben(meldungen) {
  const [erste, ...rest] = meldungen;
  const oben = el('div', 'oben');
  const aufmacher = el('div', 'aufmacher');
  aufmacher.append(artikel(erste, 'h2'));
  oben.append(aufmacher);
  if (rest.length) {
    oben.classList.add('mit-neben');
    const neben = el('div', 'neben');
    neben.append(...rest.map((m) => artikel(m, 'h3')));
    oben.append(neben);
  }
  return oben;
}

function baueAusserdem(meldungen) {
  const teil = el('section', 'ausserdem');
  const reihe = el('div');
  reihe.dataset.zahl = meldungen.length;
  reihe.append(...meldungen.map((m) => artikel(m, 'h3')));
  teil.append(el('h2', '', 'Außerdem wichtig'), reihe);
  return teil;
}

function baueSpalten(spalten) {
  const teil = el('div', 'spalten');
  teil.dataset.zahl = spalten.length;
  teil.append(...spalten.map(({ bereich, meldungen }) => {
    const spalte = el('section', 'spalte');
    const titel = el('h2');
    titel.append(icon(bereich), el('span', '', bereichName(bereich)));
    spalte.append(titel, ...meldungen.map((m) => artikel(m, 'h3', false)));
    return spalte;
  }));
  return teil;
}

export function zeigeTitelseite({ oben, ausserdem, spalten }) {
  const teile = [];
  if (oben.length) teile.push(baueOben(oben));
  if (ausserdem.length) teile.push(baueAusserdem(ausserdem));
  if (spalten.length) teile.push(baueSpalten(spalten));
  if (!teile.length) teile.push(el('p', '', 'Für die Titelseite dieser Ausgabe gibt es keine Meldungen.'));
  $('titel').replaceChildren(...teile);
}

// ---------------------------------------------------------------- Themen

function listenArtikel(m) {
  const a = el('article');
  const marke = el('div', 'marke');
  marke.append(icon(m.bereich));
  const rechts = el('div');
  rechts.append(ressort(m, false), ...inhalt(m, 'h3'));
  a.append(marke, rechts);
  return a;
}

function zeigeDirektlinks(bereich) {
  const links = direktlinks(bereich);
  $('direkt').hidden = !links.length;
  $('direkt-liste').replaceChildren(...links.map((l) => {
    const a = externerLink(l.url, '');
    a.append(el('span', 'seite', l.name));
    const zusatz = el('span', 'zusatz');
    if (l.sprache === 'en') zusatz.append(el('span', 'sprache', 'auf Englisch'));
    zusatz.append(el('span', 'netz-hinweis', 'braucht Internet'));
    a.append(zusatz);
    const li = el('li');
    li.append(a);
    return li;
  }));
}

/** Zeigt einen Bereich und gibt einen kurzen Text für Vorleseprogramme zurück. */
export function zeigeThema(ausgabe, bereich) {
  const name = bereich === ALLE ? 'Alle Themen' : bereichName(bereich);
  const meldungen = meldungenZu(ausgabe, bereich);
  $('liste-titel').textContent = name;
  $('liste').replaceChildren(...(meldungen.length ? meldungen.map(listenArtikel)
    : [el('p', 'leer', 'In dieser Ausgabe gibt es dazu keine Meldungen.')]));
  zeigeDirektlinks(bereich);
  return `${name}, ${meldungen.length === 1 ? '1 Meldung' : `${meldungen.length} Meldungen`}`;
}

/** Baut die Filterknöpfe einmal. `waehle` bekommt den Bereich und gibt den Text für Vorleseprogramme zurück. */
export function baueFilter(waehle) {
  const filter = $('filter');
  const knoepfe = [{ id: ALLE, name: 'Alle' }, ...BEREICHE].map(({ id, name }) => {
    const b = el('button', 'knopf');
    b.type = 'button';
    b.dataset.bereich = id;
    b.setAttribute('aria-pressed', String(id === ALLE));
    b.append(icon(id), el('span', '', name));
    b.addEventListener('click', () => {
      for (const k of knoepfe) k.setAttribute('aria-pressed', String(k === b));
      $('anzahl').textContent = waehle(id);
    });
    return b;
  });
  const mehr = el('button', 'knopf mehr');
  mehr.type = 'button';
  mehr.setAttribute('aria-expanded', 'false');
  const wort = el('span', '', 'Mehr Bereiche');
  mehr.append(icon('mehr'), wort);
  mehr.addEventListener('click', () => {
    const auf = filter.classList.toggle('auf');
    mehr.setAttribute('aria-expanded', String(auf));
    wort.textContent = auf ? 'Weniger Bereiche' : 'Mehr Bereiche';
  });
  filter.replaceChildren(...knoepfe, mehr);
}

// ---------------------------------------------------------------- Reiter

const alleReiter = () => [...document.querySelectorAll('.reiter')];
const feldZu = (reiter) => $(reiter.getAttribute('aria-controls'));

export function richteReiterEin() {
  const reiter = alleReiter();
  const zeige = (aktiv) => {
    for (const r of reiter) {
      r.setAttribute('aria-selected', String(r === aktiv));
      r.tabIndex = r === aktiv ? 0 : -1;
      feldZu(r).hidden = r !== aktiv;
    }
    scrollTo(0, 0);
  };
  reiter.forEach((r, i) => {
    r.addEventListener('click', () => zeige(r));
    r.addEventListener('keydown', (e) => {
      const ziel = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: reiter.length - 1 }[e.key];
      if (ziel === undefined) return;
      e.preventDefault();
      const neu = reiter.at(ziel % reiter.length);
      zeige(neu);
      neu.focus();
    });
  });
  // Meldet sich auch, wenn ein Reiter sichtbar wird oder sich Breite und Schriftgröße ändern.
  const waechter = new ResizeObserver((liste) => requestAnimationFrame(() => liste.forEach((x) => messeTexte(x.target))));
  for (const r of reiter) waechter.observe(feldZu(r));
}

/** Blendet den gewählten Reiter samt Leiste und Fuß ein, oder alles davon aus. */
export function zeigeInhalt(sichtbar) {
  for (const r of alleReiter()) feldZu(r).hidden = !sichtbar || r.getAttribute('aria-selected') !== 'true';
  $('leiste').hidden = !sichtbar;
  $('fuss').hidden = !sichtbar;
}
