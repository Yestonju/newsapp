// Volltext-Leser: zeigt Artikel im Vollbild-Dialog, ganz ohne Netz. Texte kommen nur über textContent in die Seite.
import { quellzeile, ressort } from './ansicht.js';

const SVG = 'http://www.w3.org/2000/svg';
export const LESER_HINWEIS = 'Bilder und Tabellen fehlen hier. Es gilt das Original.';

/** Gruppiert aufeinanderfolgende Listenpunkte ("l") zu einem Listenblock. */
export function gruppiereBloecke(volltext) {
  if (!Array.isArray(volltext)) return [];
  const bloecke = [];
  for (const eintrag of volltext) {
    if (!Array.isArray(eintrag) || eintrag.length !== 2) continue;
    const [art, text] = eintrag;
    if (typeof text !== 'string' || !text.trim()) continue;
    if (art === 'l') {
      const letzter = bloecke.at(-1);
      if (letzter?.art === 'l') letzter.punkte.push(text);
      else bloecke.push({ art: 'l', punkte: [text] });
    } else if (art === 'h' || art === 'p' || art === 'z') {
      bloecke.push({ art, text });
    }
  }
  return bloecke;
}

function el(tag, klasse, text, dokument) {
  const e = dokument.createElement(tag);
  if (klasse) e.className = klasse;
  if (text !== undefined) e.textContent = text;
  return e;
}

function schliessenIcon(dokument) {
  const svg = dokument.createElementNS(SVG, 'svg');
  svg.setAttribute('class', 'i');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  const pfad = dokument.createElementNS(SVG, 'path');
  pfad.setAttribute('d', 'M5 5l14 14M19 5L5 19');
  svg.append(pfad);
  return svg;
}

function baueBloecke(volltext, sprache, dokument) {
  const koerper = el('div', 'leser-text', undefined, dokument);
  if (sprache === 'en') koerper.lang = 'en';
  for (const block of gruppiereBloecke(volltext)) {
    if (block.art === 'h') koerper.append(el('h3', '', block.text, dokument));
    else if (block.art === 'p') koerper.append(el('p', '', block.text, dokument));
    else if (block.art === 'z') koerper.append(el('blockquote', '', block.text, dokument));
    else if (block.art === 'l') {
      const ul = el('ul', '', undefined, dokument);
      for (const punkt of block.punkte) ul.append(el('li', '', punkt, dokument));
      koerper.append(ul);
    }
  }
  return koerper;
}

/** Baut den Vollbild-Dialog einmal und gibt seine Steuerung zurück. */
export function baueLeser({ dokument = globalThis.document, fenster = dokument?.defaultView ?? globalThis.window } = {}) {
  const dialog = el('dialog', 'leser', undefined, dokument);
  dialog.setAttribute('aria-labelledby', 'leser-titel');

  const kopf = el('div', 'leser-kopf', undefined, dokument);
  const innen = el('div', 'leser-innen', undefined, dokument);
  const zu = el('button', 'leser-zu', undefined, dokument);
  zu.type = 'button';
  zu.append(schliessenIcon(dokument), el('span', '', 'Schließen', dokument));
  innen.append(zu);
  kopf.append(innen);

  const inhalt = el('article', 'leser-inhalt', undefined, dokument);
  dialog.append(kopf, inhalt);
  dokument.body.append(dialog);

  let ausloeser = null;
  let mitVerlauf = false;
  let lauf = 0;

  const istOffen = () => Boolean(dialog.open || dialog.hasAttribute?.('open'));

  function aufraeumen() {
    dokument.body.classList?.remove('leser-offen');
    if (mitVerlauf) {
      mitVerlauf = false;
      fenster?.history?.back?.();
    }
    const ziel = ausloeser;
    ausloeser = null;
    if (ziel && ziel.isConnected !== false && typeof ziel.focus === 'function') {
      ziel.focus({ preventScroll: true });
    }
  }

  function schliesse() {
    if (!istOffen()) return;
    if (typeof dialog.close === 'function') dialog.close();
    else {
      dialog.removeAttribute('open');
      aufraeumen();
    }
  }

  function oeffne(meldung, knopf = dokument.activeElement) {
    if (!meldung) return;
    const warOffen = istOffen();
    if (!warOffen) ausloeser = knopf ?? null;

    const titel = el('h2', '', meldung.titel, dokument);
    titel.id = 'leser-titel';
    if (meldung.sprache === 'en' && !meldung.ki) titel.lang = 'en';

    inhalt.replaceChildren(
      ressort(meldung, true, dokument),
      titel,
      quellzeile(meldung, { mitMerken: false, dokument }),
      baueBloecke(meldung.volltext, meldung.sprache, dokument),
      el('p', 'leser-hinweis', LESER_HINWEIS, dokument),
    );
    if (!warOffen) {
      dokument.body.classList?.add('leser-offen');
      if (typeof dialog.showModal === 'function') dialog.showModal();
      else dialog.setAttribute('open', '');
      if (fenster?.history?.pushState) {
        lauf += 1;
        fenster.history.scrollRestoration = 'manual'; // die Seite dahinter bewegt sich nicht, der Browser soll nicht rollen
        fenster.history.pushState({ leser: lauf }, '');
        mitVerlauf = true;
      }
    }
    zu.focus?.({ preventScroll: true });
    dialog.scrollTop = 0; // erst hier: ein geschlossener Dialog nimmt keine Rollposition an
  }

  zu.addEventListener('click', schliesse);
  dialog.addEventListener('close', aufraeumen);
  dialog.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && typeof dialog.showModal !== 'function') schliesse();
  });
  fenster?.addEventListener?.('popstate', () => {
    if (!istOffen() || fenster.history?.state?.leser === lauf) return;
    mitVerlauf = false;
    schliesse();
  });

  return { dialog, zu, inhalt, oeffne, schliesse, istOffen };
}

let leser = null;

/** Öffnet den Volltext einer Meldung im Vollbild-Leser. */
export function oeffneArtikel(meldung, ausloeser) {
  if (!leser) leser = baueLeser();
  leser.oeffne(meldung, ausloeser);
}

/** Ist der Volltext-Leser gerade offen? */
export const istLeserOffen = () => Boolean(leser?.istOffen());
