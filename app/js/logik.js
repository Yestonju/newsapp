// Reine Logik der App ohne Browser-Schnittstellen, damit sie sich mit Node testen lässt.

const STUNDE = 60 * 60_000;
const VERALTET_NACH = 14 * STUNDE;
const DATUM_NACH = 24 * STUNDE;
const AUFBEWAHREN_TAGE = 7; // wie in fetcher/ausgabe.py
const MAX_ALLE = 60;
const ZEITZONE = 'Europe/Vienna';

/** Alle Bereiche in der Reihenfolge der Filter. `id` ist zugleich der Name des Icons. */
export const BEREICHE = [
  { id: 'medizin', name: 'Medizin' },
  { id: 'psychologie', name: 'Psychologie' },
  { id: 'wissenschaft', name: 'Wissenschaft' },
  { id: 'weltpolitik', name: 'Weltpolitik' },
  { id: 'inland', name: 'Inland' },
  { id: 'europa', name: 'Europa' },
  { id: 'wirtschaft', name: 'Wirtschaft' },
  { id: 'technik', name: 'Technik' },
  { id: 'ki', name: 'KI' },
  { id: 'weltraum', name: 'Weltraum' },
  { id: 'umwelt', name: 'Umwelt und Klima' },
  { id: 'gesellschaft', name: 'Gesellschaft' },
  { id: 'ernaehrung', name: 'Ernährung' },
  { id: 'recht', name: 'Recht' },
  { id: 'bildung', name: 'Bildung' },
  { id: 'kultur', name: 'Kultur' },
  { id: 'geschichte', name: 'Geschichte' },
  { id: 'sport', name: 'Sport' },
];
/** Die vier Spalten der Titelseite. */
export const HAUPTBEREICHE = ['medizin', 'psychologie', 'wissenschaft', 'weltpolitik'];
/** Kennung des Filters, der alle Bereiche zeigt. */
export const ALLE = 'alle';

const NAMEN = new Map(BEREICHE.map((b) => [b.id, b.name]));

/** Seiten, die nicht eingelesen werden dürfen (docs/QUELLEN.md). Die App verlinkt sie nur. */
export const DIREKTLINKS = [
  { name: 'ZEIT', url: 'https://www.zeit.de/index', sprache: 'de',
    bereiche: ['weltpolitik', 'europa', 'wirtschaft', 'gesellschaft', 'kultur'] },
  { name: 'ZEIT Campus', url: 'https://www.zeit.de/campus/index', sprache: 'de', bereiche: ['bildung'] },
  { name: 'Guardian World', url: 'https://www.theguardian.com/world', sprache: 'en',
    bereiche: ['weltpolitik', 'europa'] },
  { name: 'Guardian Education', url: 'https://www.theguardian.com/education', sprache: 'en', bereiche: ['bildung'] },
  { name: 'BBC World', url: 'https://www.bbc.com/news/world', sprache: 'en', bereiche: ['weltpolitik'] },
  { name: 'ScienceDaily', url: 'https://www.sciencedaily.com/', sprache: 'en',
    bereiche: ['medizin', 'psychologie', 'wissenschaft', 'weltraum', 'umwelt', 'ernaehrung', 'geschichte'] },
  { name: 'The Decoder', url: 'https://the-decoder.de/', sprache: 'de', bereiche: ['ki', 'technik'] },
  { name: 'MIT Technology Review', url: 'https://www.technologyreview.com/', sprache: 'en',
    bereiche: ['technik', 'ki'] },
  { name: 'ProPublica', url: 'https://www.propublica.org/', sprache: 'en', bereiche: ['gesellschaft', 'recht'] },
  { name: 'bpb', url: 'https://www.bpb.de/', sprache: 'de',
    bereiche: ['weltpolitik', 'europa', 'gesellschaft', 'bildung', 'geschichte'] },
];

export const bereichName = (id) => NAMEN.get(id) ?? '';

/** Seiten zum gewählten Bereich, bei "Alle" sämtliche. */
export function direktlinks(bereich) {
  return bereich === ALLE ? DIREKTLINKS : DIREKTLINKS.filter((l) => l.bereiche.includes(bereich));
}

/** Nur vollständige https-Adressen ohne Zugangsdaten, sonst null. */
export function sichereUrl(url) {
  if (typeof url !== 'string' || !/^https:\/\//i.test(url)) return null;
  try {
    const u = new URL(url);
    return u.protocol === 'https:' && !u.username && !u.password ? u.href : null;
  } catch {
    return null;
  }
}

/** Älter als 14 Stunden. Ohne lesbares Datum gilt die Ausgabe als veraltet. */
export function istVeraltet(erstellt, jetzt) {
  const zeit = Date.parse(erstellt);
  return Number.isNaN(zeit) || new Date(jetzt).getTime() - zeit > VERALTET_NACH;
}

/** Tag und Stunde einer Kennung wie "2026-12-16-08", oder null. */
function zerlegeKennung(id) {
  const m = typeof id === 'string' && /^(\d{4}-\d{2}-\d{2})-(08|14|20)$/.exec(id);
  if (!m) return null;
  const tag = new Date(`${m[1]}T00:00:00Z`);
  if (Number.isNaN(tag.getTime()) || !tag.toISOString().startsWith(m[1])) return null;
  return { tag, stunde: Number(m[2]) };
}

/** "2026-12-16-08" ergibt "Mittwoch, 16. Dezember, 8 Uhr". Unbekanntes ergibt einen leeren Text. */
export function ausgabeName(id) {
  const teile = zerlegeKennung(id);
  if (!teile) return '';
  const tag = new Intl.DateTimeFormat('de-DE', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' })
    .format(teile.tag);
  return `${tag}, ${teile.stunde} Uhr`;
}

/** "2026-12-21-20" ergibt "21. Dezember, 20 Uhr" (ohne Wochentag). */
function ausgabeKurz(id) {
  const teile = zerlegeKennung(id);
  if (!teile) return '';
  const tag = new Intl.DateTimeFormat('de-DE', { day: 'numeric', month: 'long', timeZone: 'UTC' }).format(teile.tag);
  return `${tag}, ${teile.stunde} Uhr`;
}

/** Ruhige Statuszeile für den Fuß, oder leer ohne Service Worker oder ohne gespeicherte Ausgaben. */
export function offlineStandText({ ids = [], laedt = false, moeglich = true } = {}) {
  if (!moeglich) return '';
  if (laedt) return 'Ausgaben werden für offline gespeichert';
  const gueltig = [...new Set((Array.isArray(ids) ? ids : []).filter(zerlegeKennung))].sort().reverse();
  if (!gueltig.length) return '';
  const zahl = gueltig.length === 1 ? '1 Ausgabe' : `${gueltig.length} Ausgaben`;
  return `Offline gespeichert: ${zahl}, zuletzt ${ausgabeKurz(gueltig[0])}`;
}

/** Wählbare Ausgaben aus index.json: neueste zuerst, höchstens 7 Tage vor der neuesten. Null bei falscher Form. */
export function ausgabenAus(index) {
  if (!Array.isArray(index?.ausgaben)) return null;
  const ids = [...new Set(index.ausgaben.filter(zerlegeKennung))].sort().reverse();
  if (!ids.length) return [];
  const grenze = zerlegeKennung(ids[0]).tag.getTime() - AUFBEWAHREN_TAGE * 24 * STUNDE;
  return ids.filter((id) => zerlegeKennung(id).tag.getTime() >= grenze);
}

/** Datum wie "15. Dezember", wenn die Meldung älter als 24 Stunden ist, sonst ein leerer Text. */
export function datumText(zeit, jetzt) {
  const t = Date.parse(zeit);
  if (Number.isNaN(t) || new Date(jetzt).getTime() - t <= DATUM_NACH) return '';
  return new Intl.DateTimeFormat('de-DE', { day: 'numeric', month: 'long', timeZone: ZEITZONE }).format(t);
}

/** Name der Quelle. Der Verlag von derstandard.at verlangt diese Schreibweise. */
export function quellenName(meldung) {
  const url = sichereUrl(meldung.url);
  const host = url ? new URL(url).hostname : '';
  return host === 'derstandard.at' || host.endsWith('.derstandard.at') ? 'derStandard.at' : meldung.quelle;
}

/** Teile der Quellenzeile in der Reihenfolge Autor, Quelle, Datum, Hinweise, Lizenz, Original. Ein Teil hat `text`
 *  und `url` (null, wenn es kein Link ist). Das Original ist der letzte Teil und hat `original: true`. */
export function quellenteile(meldung, jetzt) {
  const teile = [];
  const dazu = (text, url = null) => { if (text) teile.push({ text, url }); };
  dazu(meldung.autor ? `Von ${meldung.autor}` : '');
  dazu(quellenName(meldung));
  dazu(datumText(meldung.zeit, jetzt).replace(' ', '\u00a0')); // Tag und Monat bleiben in einer Zeile
  if (meldung.sprache === 'en') dazu('Original auf Englisch');
  if (meldung.ki) dazu('Überschrift von KI geändert');
  // Kurze Lizenzen bleiben in einer Zeile, lange dürfen umbrechen
  const roh = meldung.lizenz ?? '';
  const lizenz = roh.length <= 24 ? roh.replaceAll(' ', '\u00a0') : roh;
  dazu(lizenz ? `Lizenz\u00a0${lizenz}` : '', sichereUrl(meldung.lizenzUrl));
  const original = sichereUrl(meldung.url);
  if (original) teile.push({ text: 'Original\u00a0lesen', url: original, original: true });
  return teile;
}

/** Läuft die Seite auf iPhone oder iPad im Browser statt als App vom Home-Bildschirm? Dort sind Speicher und
 *  Zugangswort getrennt. iPadOS meldet sich als Mac, erkennbar an der Touch-Bedienung. */
export function istIosImBrowser({ userAgent = '', platform = '', beruehrungen = 0, alsApp = false } = {}) {
  return istIos({ userAgent, platform, beruehrungen }) && !alsApp;
}

/** iPhone oder iPad. iPadOS meldet sich als Mac mit Berührungsbildschirm. */
export function istIos({ userAgent = '', platform = '', beruehrungen = 0 } = {}) {
  return /iPhone|iPad|iPod/.test(userAgent) || (platform === 'MacIntel' && beruehrungen > 1);
}

/** Was tun mit der neuesten Ausgabe? 'nichts' (wird schon gezeigt oder wartet), 'laden', dann nach dem Laden
 *  'wechseln' (Leserin hat noch nichts angerührt) oder 'knopf'. */
export function neuesteAktion({ gezeigtId, neuesteId, wartendeId = null, geladen = false, unberuehrt = false }) {
  if (!neuesteId || gezeigtId === neuesteId || wartendeId === neuesteId) return 'nichts';
  if (!geladen) return 'laden';
  return unberuehrt ? 'wechseln' : 'knopf';
}

const text = (wert) => (typeof wert === 'string' ? wert.trim() : '');
const istObjekt = (wert) => wert !== null && typeof wert === 'object' && !Array.isArray(wert);
const VOLLTEXT_ARTEN = new Set(['h', 'p', 'l', 'z']);

function liesVolltext(roh) {
  if (!Array.isArray(roh)) return [];
  const bloecke = [];
  for (const eintrag of roh) {
    if (!Array.isArray(eintrag) || eintrag.length !== 2) continue;
    const [art, inhalt] = eintrag;
    if (!VOLLTEXT_ARTEN.has(art)) continue;
    const sauber = text(inhalt);
    if (sauber) bloecke.push([art, sauber]);
  }
  return bloecke;
}

/** Geschätzte Lesezeit in Minuten (200 Wörter pro Minute, mindestens 1). */
export function leseminuten(volltext) {
  if (!Array.isArray(volltext)) return 1;
  let woerter = 0;
  for (const eintrag of volltext) {
    const inhalt = Array.isArray(eintrag) ? text(eintrag[1]) : '';
    if (inhalt) woerter += inhalt.split(/\s+/).length;
  }
  return Math.max(1, Math.round(woerter / 200));
}

function liesMeldung(id, roh) {
  if (!istObjekt(roh) || !text(roh.titel) || !NAMEN.has(roh.bereich)) return null;
  return {
    id, bereich: roh.bereich, titel: text(roh.titel), text: text(roh.text), quelle: text(roh.quelle),
    autor: text(roh.autor), lizenz: text(roh.lizenz), lizenzUrl: text(roh.lizenz_url),
    url: roh.url, zeit: roh.zeit, sprache: roh.sprache === 'en' ? 'en' : 'de', ki: roh.ki === true,
    wichtig: Number.isFinite(roh.wichtig) ? roh.wichtig : 0,
    volltext: liesVolltext(roh.volltext),
  };
}

/** Bringt eine entschlüsselte Ausgabe in eine feste Form mit Meldungen statt Kennungen.
 *  Verweise ins Leere und unbrauchbare Meldungen entfallen. Null, wenn es nicht die erwartete Ausgabe ist. */
export function ordneAusgabe(roh, id) {
  if (!istObjekt(roh) || roh.id !== id || !istObjekt(roh.meldungen) || !istObjekt(roh.themen)
    || !istObjekt(roh.titelseite)) return null;
  const meldungen = new Map();
  for (const [kennung, inhalt] of Object.entries(roh.meldungen)) {
    const m = liesMeldung(kennung, inhalt);
    if (m) meldungen.set(kennung, m);
  }
  const hole = (ids) => [...new Set(Array.isArray(ids) ? ids : [])].map((i) => meldungen.get(i)).filter(Boolean);
  const { oben, ausserdem, spalten } = roh.titelseite;
  return {
    id,
    erstellt: roh.erstellt,
    oben: hole(oben),
    ausserdem: hole(ausserdem),
    spalten: HAUPTBEREICHE.map((b) => ({ bereich: b, meldungen: hole(spalten?.[b]) })).filter((s) => s.meldungen.length),
    themen: new Map(BEREICHE.map((b) => [b.id, hole(roh.themen[b.id])])),
  };
}

const zeitwert = (m) => Date.parse(m.zeit) || 0;

/** Meldungen eines Bereichs, oder bei "Alle" die aller Bereiche nach Wichtigkeit, dann Zeit, höchstens 60. */
export function meldungenZu(ausgabe, bereich) {
  if (bereich !== ALLE) return ausgabe.themen.get(bereich) ?? [];
  const alle = [...new Set([...ausgabe.themen.values()].flat())];
  return alle.sort((a, b) => b.wichtig - a.wichtig || zeitwert(b) - zeitwert(a)).slice(0, MAX_ALLE);
}
