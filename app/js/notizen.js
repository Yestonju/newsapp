// Notizen: ein Textfeld, das bei jeder Eingabe auf dem Gerät speichert. Nichts davon wird je gesendet.

export const NOTIZEN_SCHLUESSEL = 'newsapp-notizen';
export const TEXT_START = 'Wird auf diesem Gerät gespeichert';
export const TEXT_GESPEICHERT = 'Gespeichert';
export const TEXT_FEHLER = 'Speichern ist hier nicht möglich';
export const TEXT_KOPIERT = 'Kopiert';
export const TEXT_MARKIERT = 'Text ist markiert, bitte selbst kopieren';
export const TEXT_ZUSAMMEN = 'Änderung von einem anderen Fenster wurde unten angehängt';

/** Kapselt `localStorage` (oder etwas Gleiches). Fehlt der Speicher oder wirft er, gibt es keinen Absturz. */
export function notizenSpeicher(storage, schluessel = NOTIZEN_SCHLUESSEL) {
  return {
    schluessel,
    lies() {
      try {
        const wert = storage.getItem(schluessel);
        return typeof wert === 'string' ? wert : '';
      } catch {
        return '';
      }
    },
    schreibe(text) {
      try {
        storage.setItem(schluessel, text);
        return true;
      } catch {
        return false;
      }
    },
    /** Prüft, ob Speichern überhaupt geht, ohne die Notiz anzufassen. */
    pruefe() {
      try {
        const probe = schluessel + '-probe';
        storage.setItem(probe, '1');
        storage.removeItem(probe);
        return true;
      } catch {
        return false;
      }
    },
  };
}

/**
 * Entscheidet, was ins Feld kommt, wenn ein anderes Fenster gespeichert hat.
 * `feld`: aktueller Text im Feld, `letzter`: zuletzt gespeicherter oder geladener Text, `neu`: Text aus dem Speicher.
 * Ist das Feld seit dem letzten Speichern unverändert, gewinnt `neu`. Sonst bleiben beide Texte (angehängt).
 */
export function verschmelze({ feld, letzter, neu }) {
  if (neu === feld) return { text: feld, zusammengefuehrt: false, geaendert: false };
  if (feld === letzter) return { text: neu, zusammengefuehrt: false, geaendert: true };
  if (neu === letzter || neu === '') return { text: feld, zusammengefuehrt: false, geaendert: false };
  return { text: feld + '\n\n' + neu, zusammengefuehrt: true, geaendert: true };
}

/**
 * Fläche, die das Seitenfenster einnehmen soll, wenn die Bildschirmtastatur einen Teil der Seite verdeckt.
 * `sicht`: Maße des sichtbaren Bereichs (visualViewport), `fensterHoehe`: window.innerHeight.
 * Null heißt: nichts ändern (keine Tastatur, Zoom mit zwei Fingern oder unbrauchbare Werte).
 */
export function sichtFlaeche(sicht, fensterHoehe) {
  if (!sicht || !Number.isFinite(sicht.height) || !Number.isFinite(sicht.offsetTop)) return null;
  if (!(sicht.height > 0) || (sicht.scale ?? 1) > 1.01 || sicht.height >= fensterHoehe - 1) return null;
  return { oben: Math.max(0, sicht.offsetTop), hoehe: sicht.height };
}

const SVG = 'http://www.w3.org/2000/svg';

function symbol(dokument, pfad) {
  const svg = dokument.createElementNS(SVG, 'svg');
  svg.setAttribute('class', 'notizen-symbol');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  const p = dokument.createElementNS(SVG, 'path');
  p.setAttribute('d', pfad);
  svg.appendChild(p);
  return svg;
}

/** Baut Reiter am Rand und Seitenfenster. Gibt die wichtigen Elemente zurück (für Tests und den Einbau). */
export function baueNotizen({ speicher, dokument }) {
  const fenster = dokument.defaultView;

  const lasche = dokument.createElement('button');
  lasche.setAttribute('type', 'button');
  lasche.className = 'notizen-lasche';
  lasche.appendChild(symbol(dokument, 'M4 20l1-5L16 4l4 4L9 19zM13 7l4 4'));
  lasche.appendChild(dokument.createTextNode('Notizen'));

  const tafel = dokument.createElement('dialog');
  tafel.className = 'notizen-tafel';
  tafel.setAttribute('aria-labelledby', 'notizen-titel');

  const kopf = dokument.createElement('div');
  kopf.className = 'notizen-kopf';
  const titel = dokument.createElement('h2');
  titel.id = 'notizen-titel';
  titel.textContent = 'Notizen';
  const zu = dokument.createElement('button');
  zu.setAttribute('type', 'button');
  zu.className = 'notizen-zu';
  zu.setAttribute('aria-label', 'Notizen schließen');
  zu.appendChild(symbol(dokument, 'M5 5l14 14M19 5L5 19'));
  kopf.appendChild(titel);
  kopf.appendChild(zu);

  const feld = dokument.createElement('textarea');
  feld.className = 'notizen-feld';
  feld.setAttribute('aria-label', 'Notizen');
  feld.setAttribute('placeholder', 'Was fehlt, was stört, was gefällt?');

  const fuss = dokument.createElement('div');
  fuss.className = 'notizen-fuss';
  const status = dokument.createElement('span');
  status.className = 'notizen-status';
  status.setAttribute('role', 'status');
  const kopieren = dokument.createElement('button');
  kopieren.setAttribute('type', 'button');
  kopieren.className = 'notizen-kopieren';
  kopieren.textContent = 'Alles kopieren';
  fuss.appendChild(status);
  fuss.appendChild(kopieren);

  tafel.appendChild(kopf);
  tafel.appendChild(feld);
  tafel.appendChild(fuss);

  let letzter = speicher.lies();
  feld.value = letzter;
  status.textContent = speicher.pruefe() ? TEXT_START : TEXT_FEHLER;

  function speichere() {
    if (speicher.schreibe(feld.value)) {
      letzter = feld.value;
      status.textContent = TEXT_GESPEICHERT;
    } else {
      status.textContent = TEXT_FEHLER; // Der Text bleibt im Feld stehen.
    }
  }
  feld.addEventListener('input', speichere);

  // Auf dem iPhone verdeckt die Tastatur den unteren Teil, ohne dass sich die Seite verkleinert. Das Fenster
  // passt sich dem sichtbaren Bereich an, solange es offen ist. Ohne visualViewport bleibt alles wie es ist.
  const sicht = fenster.visualViewport;
  function passeAn(aktiv) {
    const f = aktiv ? sichtFlaeche(sicht, fenster.innerHeight) : null;
    tafel.style.top = f ? `${f.oben}px` : '';
    tafel.style.height = f ? `${f.hoehe}px` : '';
    tafel.style.paddingBottom = f ? '20px' : ''; // über der Tastatur braucht es den Rand der Home-Leiste nicht
  }
  const beiAenderung = () => passeAn(true);
  function beobachteSicht(an) {
    if (!sicht?.addEventListener) return;
    for (const art of ['resize', 'scroll']) sicht[an ? 'addEventListener' : 'removeEventListener'](art, beiAenderung);
    passeAn(an);
  }

  function oeffne() {
    if (typeof tafel.showModal === 'function') tafel.showModal();
    else tafel.setAttribute('open', '');
    beobachteSicht(true);
    feld.focus();
  }
  function schliesse() {
    if (typeof tafel.close === 'function') tafel.close();
    else tafel.removeAttribute('open');
    beobachteSicht(false);
    lasche.focus();
  }
  lasche.addEventListener('click', oeffne);
  zu.addEventListener('click', schliesse);
  // Escape schließt ein <dialog> von selbst; hier nur der Fokus zurück an den Reiter und der Ersatz ohne showModal.
  tafel.addEventListener('close', () => {
    beobachteSicht(false);
    lasche.focus();
  });
  tafel.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && typeof tafel.showModal !== 'function') schliesse();
  });

  kopieren.addEventListener('click', async () => {
    try {
      await fenster.navigator.clipboard.writeText(feld.value);
      status.textContent = TEXT_KOPIERT;
    } catch {
      feld.select();
      let ok = false;
      try {
        ok = dokument.execCommand('copy') === true;
      } catch {
        ok = false;
      }
      status.textContent = ok ? TEXT_KOPIERT : TEXT_MARKIERT;
    }
  });

  // Zwei offene Fenster: Änderung des anderen übernehmen, ohne eigene Eingaben zu überschreiben.
  fenster.addEventListener('storage', (e) => {
    if (e.key !== null && e.key !== speicher.schluessel) return;
    const r = verschmelze({ feld: feld.value, letzter, neu: speicher.lies() });
    if (!r.geaendert) {
      letzter = feld.value === speicher.lies() ? feld.value : letzter;
      return;
    }
    feld.value = r.text;
    if (r.zusammengefuehrt) {
      speichere();
      status.textContent = TEXT_ZUSAMMEN;
    } else {
      letzter = r.text;
    }
  });

  dokument.body.appendChild(lasche);
  dokument.body.appendChild(tafel);
  return { lasche, tafel, feld, status, kopieren, zu, oeffne, schliesse };
}
