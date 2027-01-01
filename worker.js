import { EmailMessage } from "cloudflare:email";

// Passwortschutz für den internen Bereich (Workshop-Material).
// Das Passwort liegt als Cloudflare-Secret MATERIAL_PASSWORD, nicht im Code.
// Die Downloads kommen aus dem R2-Bucket "berning-ai-material" (Bindung MATERIAL).
// Fallkarten der KI-Detektive: nur für Workshop-Teilnehmende, gleiches Workshop-Passwort.
const PROTECTED = ['/berning-ai/material', '/berning-ai/downloads', '/education/ki-detektive/fallkarten'];
const DL = '/berning-ai/downloads/';

// Zweiter, getrennter Bereich nur für Michael (Trainermaterial: Konzepte, Lösungen, Methodenkarten).
// Eigenes Passwort (Secret TRAINER_PASSWORD) und eigener R2-Bucket "berning-ai-trainer" (Bindung TRAINER).
// Das Workshop-Passwort öffnet diesen Bereich nicht, und die Workshop-Downloads zeigen diesen Bucket nicht.
const TRAINER = '/berning-ai/trainer/';

// Feste Anzeigenamen für bekannte Ordner (Reihenfolge = Reihenfolge auf der Seite)
const FOLDERS = {
  'ki-im-arbeitsalltag': 'KI im Arbeitsalltag',
  'ki-kompetenz-fuer-mitarbeitende': 'KI-Kompetenz für Mitarbeitende',
};

const DENIED = `<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Interner Bereich | Berning AI</title>
<style>body{margin:0;background:#121214;color:#e7eee8;font-family:system-ui,sans-serif;line-height:1.6;display:grid;place-items:center;min-height:100vh}main{max-width:520px;padding:24px}a{color:#ff6a13}</style></head>
<body><main><h1>Interner Bereich</h1><p>Hier liegt das Material für Teilnehmende und Auftraggeber meiner Workshops. Bitte melden Sie sich mit dem Workshop-Passwort an. Den Benutzernamen können Sie frei wählen.</p><p>Sie haben kein Passwort? Schreiben Sie mir: <a href="mailto:kontakt@michaelberning.com?subject=Workshop-Material%20Berning%20AI">kontakt@michaelberning.com</a></p><p><a href="/berning-ai/material/">Erneut anmelden</a> · <a href="/">Zur Startseite</a></p></main></body></html>`;

function authorized(request, env, pw = env.MATERIAL_PASSWORD) {
  const h = request.headers.get('Authorization') || '';
  if (!pw || !h.startsWith('Basic ')) return false;
  let decoded;
  try { decoded = atob(h.slice(6).trim()); } catch { return false; }
  const i = decoded.indexOf(':');
  if (i < 0) return false;
  const given = decoded.slice(i + 1);
  if (given.length !== pw.length) return false;
  let diff = 0;
  for (let k = 0; k < pw.length; k++) diff |= given.charCodeAt(k) ^ pw.charCodeAt(k);
  return diff === 0;
}

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// "mein_neuer-ordner" → "Mein neuer ordner"
function readable(name) {
  const s = name.replace(/\.[a-z0-9]{1,5}$/i, '').replace(/[-_]+/g, ' ').trim();
  return s ? s[0].toUpperCase() + s.slice(1) : name;
}
const folderName = f => FOLDERS[f] || readable(f);

function size(n) {
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${Math.round(n / 1024)} KB`;
  return `${(n / 1024 / 1024).toFixed(1).replace('.', ',')} MB`;
}

async function listAll(bucket) {
  const objects = [];
  let cursor;
  do {
    const page = await bucket.list({ cursor, limit: 1000 });
    objects.push(...page.objects);
    cursor = page.truncated ? page.cursor : undefined;
  } while (cursor);
  return objects;
}

async function listing(env, bucket = env.MATERIAL, base = DL, trainer = false) {
  const groups = new Map();
  for (const o of await listAll(bucket)) {
    if (o.key.endsWith('/')) continue; // leere "Ordner"-Platzhalter
    const i = o.key.lastIndexOf('/');
    const folder = i < 0 ? '' : o.key.slice(0, i);
    if (!groups.has(folder)) groups.set(folder, []);
    groups.get(folder).push(o);
  }
  const known = Object.keys(FOLDERS);
  const order = [...groups.keys()].sort((a, b) => {
    const ia = known.indexOf(a), ib = known.indexOf(b);
    if (ia >= 0 || ib >= 0) return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
    if (!a || !b) return a ? -1 : 1; // Dateien ohne Ordner ans Ende
    return folderName(a).localeCompare(folderName(b), 'de');
  });

  const sections = order.map(folder => {
    const files = groups.get(folder).sort((a, b) => a.key.localeCompare(b.key, 'de'));
    const items = files.map(o => {
      const file = o.key.slice(o.key.lastIndexOf('/') + 1);
      const ext = (file.match(/\.([a-z0-9]{1,5})$/i) || [, 'Datei'])[1].toUpperCase();
      const href = base + o.key.split('/').map(encodeURIComponent).join('/');
      return `<li><a href="${esc(href)}" download>${esc(readable(file))}</a> <span class="meta">${esc(ext)}, ${size(o.size)}</span></li>`;
    }).join('\n');
    return `<h2>${esc(folder ? folderName(folder) : 'Weitere Dateien')}</h2>\n<ul class="mat">\n${items}\n</ul>`;
  }).join('\n\n');

  return `<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${trainer ? 'Trainerbereich' : 'Downloads: Workshop-Material'} | Berning AI</title>
<meta name="robots" content="noindex,nofollow">
<link rel="stylesheet" href="/fonts.css">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"/>
<link rel="stylesheet" href="/assets/css/site.css">
<style>
:root{--line:#303036;--muted:#9daea4;--leaf:#ff6a13}
body{margin:0;line-height:1.65}
a{color:var(--leaf)}
main{max-width:820px;margin:0 auto;padding:0 22px 40px}
h2{font-size:1.35rem;margin:38px 0 10px;padding-top:12px;border-top:1px solid var(--line)}
.kicker{margin:0;color:var(--muted);font-weight:700;letter-spacing:.08em}
.note{color:var(--muted);font-size:.92rem}
.mat{list-style:none;padding:0;margin:0 0 8px}.mat li{padding:12px 0;border-bottom:1px solid var(--line)}.mat a{font-weight:700}.mat .meta{color:var(--muted);font-size:.9rem;margin-left:6px}
</style>
</head>
<body>
<header class="mb-header"><div class="mb-wrap"><a class="mb-logo" href="/" aria-label="Michael Berning – zur Startseite"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M4 15 20 24V39L4 30Z" fill="#ff6a13"/><path d="M36 15 20 24V39L36 30Z" fill="#b3360a"/><path class="lid" d="M20 2 36 11 20 20 4 11Z" fill="#ffb37a"/></svg><span><b>Michael Berning</b><small>Berning AI (im Aufbau)</small></span></a><span class="mb-nav"></span><div class="mb-actions"><a class="mb-home" href="/">← Startseite</a><a class="mb-btn" href="/#kontakt">Kontakt</a></div></div></header>
<main>
${trainer ? `<p class="kicker" style="margin-top:22px">NUR FÜR MICHAEL</p>
<h1 style="margin-top:4px">Trainerbereich</h1>
<p>Konzepte, Lösungsblätter und Methodenkarten. Eigenes Passwort, nicht das Workshop-Passwort. Nicht weitergeben.</p>` : `<p style="margin-top:22px"><a href="/berning-ai/material/">← Workshop-Material</a></p>
<p class="kicker">INTERNER BEREICH</p>
<h1 style="margin-top:4px">Downloads</h1>
<p>Alle Dateien zu meinen Workshops, nach Thema sortiert. Bitte geben Sie die Dateien und das Passwort nicht weiter.</p>`}
${sections || '<p class="note">Zurzeit sind hier keine Dateien hinterlegt.</p>'}
<h2>Datei fehlt?</h2>
<p>Schreiben Sie mir: <a href="mailto:kontakt@michaelberning.com?subject=Workshop-Material%20Berning%20AI">kontakt@michaelberning.com</a></p>
</main>
<footer class="mb-footer"><div class="mb-wrap"><span>© 2026 Michael Berning · Lingen (Ems)</span><nav><a href="/">Startseite</a><a href="/berning-ai/">Berning AI</a><a href="/berning-ai/material/">Interner Bereich</a><a href="/impressum">Impressum</a><a href="/datenschutz">Datenschutz</a></nav></div></footer>
</body>
</html>`;
}

// Datei aus R2; gibt es sie dort nicht, null (dann greifen die statischen Dateien)
async function r2File(request, env, pathname, bucket = env.MATERIAL, base = DL) {
  let key;
  try { key = decodeURIComponent(pathname.slice(base.length)); } catch { return null; }
  if (!key) return null;
  const obj = request.method === 'HEAD' ? await bucket.head(key) : await bucket.get(key);
  if (!obj) return null;
  const headers = new Headers();
  obj.writeHttpMetadata(headers);
  headers.set('ETag', obj.httpEtag);
  headers.set('Content-Length', String(obj.size));
  const file = key.slice(key.lastIndexOf('/') + 1);
  headers.set('Content-Disposition', `attachment; filename*=UTF-8''${encodeURIComponent(file)}`);
  return new Response(request.method === 'HEAD' ? null : obj.body, { headers });
}

// Trainerbereich: eigenes Passwort, eigener Bucket. Fehlt das Secret oder die Bindung, bleibt alles zu.
async function trainerArea(request, env, pathname) {
  const nostore = { 'Cache-Control': 'private, no-store', 'X-Robots-Tag': 'noindex, nofollow' };
  if (!env.TRAINER || !authorized(request, env, env.TRAINER_PASSWORD)) {
    return new Response('Nicht berechtigt.', { status: 401, headers: { ...nostore,
      'WWW-Authenticate': 'Basic realm="Berning AI Trainerbereich", charset="UTF-8"',
      'Content-Type': 'text/plain; charset=utf-8' } });
  }
  if (pathname === '/berning-ai/trainer') return Response.redirect(new URL(TRAINER, request.url), 301);
  if (request.method !== 'GET' && request.method !== 'HEAD') return new Response(null, { status: 405, headers: nostore });
  let res;
  if (pathname === TRAINER) {
    res = new Response(request.method === 'HEAD' ? null : await listing(env, env.TRAINER, TRAINER, true), { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
  } else {
    res = await r2File(request, env, pathname, env.TRAINER, TRAINER) || new Response('Nicht gefunden.', { status: 404 });
  }
  const out = new Response(res.body, res);
  for (const [k, v] of Object.entries(nostore)) out.headers.set(k, v);
  return out;
}

// Eine Adresse (Michael, 14.12.2026): Alles liegt unter berningai.com.
// michaelberning.com, www.* und weitere Domains (z. B. berningai.de) leiten dauerhaft (301) auf denselben
// Pfad unter berningai.com. Früher leitete michaelberning.com/berning-ai/… mit 302 auf berningai.com; die
// Gegenrichtung gibt es nicht, daher keine Schleifen.
// ROOT_TO_BAI: true = berningai.com/ führt auf /berning-ai/ (302), dann ist die persönliche Startseite
// (profil/index.html) liegt unter /profil/. false = berningai.com/ zeigt /profil/ nicht automatisch, dann
// müsste profil/index.html zurück nach index.html.
// Michael entschied am 14.12.2026 (Expertenrat): true, das Angebot steht vorne, das Profil liegt unter /profil/.
// Seit 20.12.2026 false: berningai.com/ zeigt index.html, eine Weiche zu Berning AI (KMU) und Berning Education (Bildung).
const BAI_HOST = 'berningai.com';
const BAI_START = '/berning-ai/';
const ROOT_TO_BAI = false;
const isBai = p => p === '/berning-ai' || p.startsWith('/berning-ai/');

function hostRedirect(url) {
  const host = url.hostname;
  if (host.endsWith('.workers.dev') || host === 'localhost' || host === '127.0.0.1') return null;
  if (host !== BAI_HOST) {
    url.hostname = BAI_HOST; url.protocol = 'https:'; url.port = '';
    return Response.redirect(url.toString(), 301);
  }
  if (ROOT_TO_BAI && url.pathname === '/') {
    url.pathname = BAI_START;
    return Response.redirect(url.toString(), 302);
  }
  return null;
}

// ── Berning AI vorübergehend offline (Michael, 12.12.2026) ─────────────────────
// true: Alle Seiten unter /berning-ai/ zeigen einen Pausen-Hinweis, und Links auf diesen Zweig
// werden auf allen Seiten ausgeblendet. Nichts ist gelöscht: Zum Wiedereinschalten auf false setzen.
// Ausgenommen bleiben Referenzen (Michael als Person) und die passwortgeschützten Bereiche.
const BAI_OFFLINE = false;
const BAI_KEEP = ['/berning-ai/referenzen', '/berning-ai/material', '/berning-ai/downloads', '/berning-ai/trainer', '/berning-ai/assets/'];
const baiHidden = p => isBai(p) && !BAI_KEEP.some(k => p.startsWith(k));

const PAUSED = `<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Berning AI | Michael Berning</title>
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"/>
<style>body{margin:0;background:#121214;color:#e7eee8;font-family:system-ui,sans-serif;line-height:1.6;display:grid;place-items:center;min-height:100vh}main{max-width:520px;padding:24px}h1{font-size:1.6rem;margin:0 0 12px}a{color:#ff6a13;font-weight:700}</style></head>
<body><main><h1>Berning AI ist pausiert</h1><p>Dieses Angebot ist derzeit nicht verfügbar.</p><p>Mehr über mich finden Sie auf <a href="https://berningai.com/">berningai.com</a>.</p></main></body></html>`;

// Links auf den ausgeblendeten Zweig: in Menüs, Fußzeilen und Linklisten entfernen, im Fließtext nur den Link lösen.
// Auf der Startseite fallen die beiden Berning-AI-Karten ganz weg, ebenso alles mit der Klasse bai-only.
function hideBaiLinks(res, requestUrl) {
  let depth = 0;
  const container = { element(el) { depth++; el.onEndTag(() => { depth--; }); } };
  return new HTMLRewriter()
    .on('#berning-ai, #projekt-berning-ai, .bai-only', { element(el) { el.remove(); } })
    .on('nav, header, footer, .links, .buttons', container)
    .on('a[href]', { element(el) {
      let u;
      try { u = new URL(el.getAttribute('href'), requestUrl); } catch { return; }
      if (![BAI_HOST, 'www.' + BAI_HOST, 'michaelberning.com', 'www.michaelberning.com', new URL(requestUrl).hostname].includes(u.hostname)) return;
      if (!baiHidden(u.pathname)) return;
      if (depth > 0) el.remove(); else el.removeAndKeepContent();
    } })
    .transform(res);
}


// ── Anfrageformulare: Firmenpilot (/berning-ai/anfrage) und Erstgespräch (/kontakt/anfrage) ──
// Sendet die Anfrage über die Cloudflare-Bindung KONTAKT (send_email) als E-Mail.
// Empfänger steht im Secret ANFRAGE_TO (eine in Email Routing bestätigte Zieladresse),
// Absender ist formular@michaelberning.com, Antworten gehen per Reply-To an die anfragende Person.
const ANFRAGE = '/berning-ai/anfrage';
const AF_FIELDS = [
  ['name', 'Name', true, 120], ['firma', 'Unternehmen', true, 160], ['email', 'E-Mail', true, 200],
  ['telefon', 'Telefon', false, 60], ['team', 'Team oder Bereich', true, 160], ['groesse', 'Anzahl Personen', true, 10],
  ['aufgabe', 'Wiederkehrende Aufgabe', true, 2000], ['zeitraum', 'Bevorzugter Zeitraum', true, 160],
  ['format', 'Online oder vor Ort', true, 20], ['nachricht', 'Weitere Hinweise', false, 2000],
];
// Kontaktseite (seit 31.12.2026, nur Deutsch): kostenloses Erstgespräch
const KONTAKTFORM = '/kontakt/anfrage';
const KF_FIELDS = [
  ['name', 'Ihr Name', true, 120], ['firma', 'Unternehmen oder Einrichtung', false, 160], ['email', 'E-Mail', true, 200],
  ['telefon', 'Telefon', false, 60], ['thema', 'Worum geht es?', true, 60], ['aufgabe', 'Aufgabe oder Frage', true, 2000],
  ['gespraech', 'Telefon oder Video', true, 20], ['termin', 'Wann passt es Ihnen?', false, 160],
];
const KF_THEMEN = ['KI-Potenzialcheck', 'Agenten und Automatisierung', 'Schulung für ein Team', 'Angebot für eine Bildungseinrichtung', 'Etwas anderes'];
// Spam-Schutz: Cloudflare Turnstile. Ist das Secret TURNSTILE_SECRET gesetzt, muss jede Anfrage
// ein gültiges Turnstile-Token mitbringen. Den Websiteschlüssel (Secret TURNSTILE_SITEKEY) setzt der Worker
// beim Ausliefern von /berning-ai/ in die Seite ein. Ohne beide Secrets schützen nur Honeypot, Zeitprüfung und Link-Grenze.
const TS_SCRIPT = 'https://challenges.cloudflare.com/turnstile/v0/api.js';
// Turnstile greift nur, wenn beide Schlüssel wie echte Turnstile-Schlüssel aussehen (beginnen mit 0x4).
// Ein Tippfehler im Dashboard (z. B. der Text „Site Key“) schaltet Turnstile so ab, statt das Formular zu sperren.
const TS_KEY = /^0x4[A-Za-z0-9_-]{10,}$/;
const tsAktiv = env => TS_KEY.test(env.TURNSTILE_SITEKEY || '') && TS_KEY.test(env.TURNSTILE_SECRET || '');
async function turnstileOk(token, request, env) {
  if (!token) return false;
  const body = new FormData();
  body.append('secret', env.TURNSTILE_SECRET);
  body.append('response', token);
  const ip = request.headers.get('CF-Connecting-IP');
  if (ip) body.append('remoteip', ip);
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body });
    const d = await r.json();
    const codes = d['error-codes'] || [];
    // Falscher geheimer Schlüssel ist ein Einrichtungsfehler, kein Spam: nicht sperren, nur melden.
    if (codes.includes('invalid-input-secret') || codes.includes('missing-input-secret')) {
      console.error('Turnstile: geheimer Schlüssel ungültig, Prüfung übersprungen');
      return true;
    }
    return d.success === true;
  } catch (e) {
    console.error('Turnstile-Prüfung fehlgeschlagen', e && e.message);
    return false;
  }
}
// Zeitprüfung (ohne Cookies, ohne Dritte): Beim Ausliefern von /berning-ai/ schreibt der Worker den Zeitpunkt
// des Seitenaufrufs in das versteckte Feld „t“. Wer schneller als AF_MIN_MS absendet, ist sehr wahrscheinlich ein Bot.
const AF_MIN_MS = 4000;
const withFormGuards = (res, env) => {
  const rw = new HTMLRewriter()
    .on('#af-t', { element(el) { el.setAttribute('value', String(Date.now())); } });
  if (tsAktiv(env)) rw
    .on('#af-turnstile', { element(el) { el.setAttribute('class', 'cf-turnstile'); el.setAttribute('data-sitekey', env.TURNSTILE_SITEKEY); } })
    .on('head', { element(el) { el.append(`<script src="${TS_SCRIPT}" async defer></script>`, { html: true }); } });
  const out = rw.transform(res);
  const h = new Headers(out.headers);
  h.set('Cache-Control', 'no-store');
  return new Response(out.body, { status: out.status, statusText: out.statusText, headers: h });
};
// Sprachfassungen der Seite (/berning-ai/en/, /berning-ai/es/): Das versteckte Feld „sprache“ steuert die
// Rückmeldungen an die anfragende Person. Die E-Mail an Michael bleibt deutsch und nennt die Sprache.
const AF_SEITEN = ['/kontakt/', '/kontakt/index.html', '/berning-ai/', '/berning-ai/index.html', '/berning-ai/en/', '/berning-ai/en/index.html', '/berning-ai/es/', '/berning-ai/es/index.html'];
const AF_SPRACHE = { de: 'Deutsch', en: 'Englisch', es: 'Spanisch' };
const AF_LABEL = {
  en: { name: 'Your name', firma: 'Company', email: 'Email', telefon: 'Phone', team: 'Team or department', groesse: 'Number of people', aufgabe: 'Recurring task', zeitraum: 'Preferred period', format: 'Online or on site', nachricht: 'Anything else' },
  es: { name: 'Su nombre', firma: 'Empresa', email: 'Correo electrónico', telefon: 'Teléfono', team: 'Equipo o departamento', groesse: 'Número de personas', aufgabe: 'Tarea recurrente', zeitraum: 'Periodo preferido', format: 'Online o presencial', nachricht: 'Otras indicaciones' },
};
const AF_TEXT = {
  de: { titel: 'Anfrage', zurueck: 'Zurück zum Formular', lesen: 'Die Anfrage konnte nicht gelesen werden.', neu: 'Bitte laden Sie die Seite neu und senden Sie die Anfrage dann noch einmal.',
    fehlt: f => `Bitte füllen Sie das Feld „${f}“ aus.`, lang: f => `Das Feld „${f}“ ist zu lang.`, email: 'Bitte prüfen Sie die E-Mail-Adresse.', zahl: 'Bitte geben Sie die ungefähre Anzahl Personen als Zahl an.',
    format: 'Bitte wählen Sie online, vor Ort oder noch offen.', aufgabe: 'Bitte beschreiben Sie die Aufgabe in einem Satz.', ds: 'Bitte stimmen Sie der Verarbeitung Ihrer Angaben zu.', links: 'Bitte senden Sie Ihre Anfrage ohne Links.',
    check: 'Die Sicherheitsprüfung hat nicht geklappt. Bitte warten Sie, bis das Häkchen erscheint, und senden Sie erneut.', aus: 'Das Formular ist gerade nicht erreichbar. Bitte schreiben Sie mir an kontakt@michaelberning.com.', fehler: 'Das hat leider nicht geklappt. Bitte schreiben Sie mir an kontakt@michaelberning.com.' },
  en: { titel: 'Enquiry', zurueck: 'Back to the form', lesen: 'The enquiry could not be read.', neu: 'Please reload the page and then send the enquiry again.',
    fehlt: f => `Please fill in the field “${f}”.`, lang: f => `The field “${f}” is too long.`, email: 'Please check the email address.', zahl: 'Please enter the approximate number of people as a number.',
    format: 'Please choose online, on site or not decided yet.', aufgabe: 'Please describe the task in one sentence.', ds: 'Please agree to the processing of your details.', links: 'Please send your enquiry without links.',
    check: 'The security check did not work. Please wait until the tick appears and send again.', aus: 'The form is currently unavailable. Please write to me at kontakt@michaelberning.com.', fehler: 'Unfortunately, that did not work. Please write to me at kontakt@michaelberning.com.' },
  es: { titel: 'Solicitud', zurueck: 'Volver al formulario', lesen: 'No se ha podido leer la solicitud.', neu: 'Vuelva a cargar la página y envíe la solicitud de nuevo.',
    fehlt: f => `Rellene el campo «${f}».`, lang: f => `El campo «${f}» es demasiado largo.`, email: 'Compruebe la dirección de correo electrónico.', zahl: 'Indique con un número la cantidad aproximada de personas.',
    format: 'Elija online, presencial o aún por decidir.', aufgabe: 'Describa la tarea en una frase.', ds: 'Acepte el tratamiento de sus datos.', links: 'Envíe su solicitud sin enlaces.',
    check: 'La comprobación de seguridad no ha funcionado. Espere a que aparezca la marca y envíe de nuevo.', aus: 'El formulario no está disponible en este momento. Escríbame a kontakt@michaelberning.com.', fehler: 'Lamentablemente no ha funcionado. Escríbame a kontakt@michaelberning.com.' },
};
const urlCount = s => (String(s).match(/https?:\/\/|www\./gi) || []).length;

const b64 = s => { const b = new TextEncoder().encode(s); let t = ''; for (const c of b) t += String.fromCharCode(c); return btoa(t); };
const oneLine = s => String(s).replace(/[\r\n]+/g, ' ').trim();

async function anfrage(request, env, kontakt = false) {
  const wantsJson = (request.headers.get('Accept') || '').includes('application/json');
  let sp = 'de';
  const seite = () => kontakt ? '/kontakt/' : `/berning-ai/${sp === 'de' ? '' : sp + '/'}`;
  const reply = (ok, fehler, status) => wantsJson
    ? new Response(JSON.stringify(ok ? { ok: true } : { ok: false, fehler }), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' } })
    : (ok ? Response.redirect(new URL(`${seite()}?anfrage=ok#anfrage`, request.url), 303)
          : new Response(`<!doctype html><html lang="${sp}"><meta charset="utf-8"><title>${AF_TEXT[sp].titel} | Berning AI</title><p>${esc(fehler)}</p><p><a href="${seite()}#anfrage">${AF_TEXT[sp].zurueck}</a></p>`, { status, headers: { 'Content-Type': 'text/html; charset=utf-8' } }));
  if (request.method !== 'POST') return new Response('Nur POST', { status: 405, headers: { Allow: 'POST' } });
  let form;
  try { form = await request.formData(); } catch { return reply(false, AF_TEXT.de.lesen, 400); }
  const gewaehlt = (form.get('sprache') || '').toString();
  if (!kontakt && Object.hasOwn(AF_SPRACHE, gewaehlt)) sp = gewaehlt;
  const T = AF_TEXT[sp];
  if ((form.get('website') || '').toString().trim()) return reply(true, null, 200); // Honeypot: Bots bekommen „ok“, es wird nichts gesendet
  const t = Number((form.get('t') || '').toString());
  if (!t) return reply(false, T.neu, 400);
  if (Date.now() - t < AF_MIN_MS) return reply(true, null, 200); // zu schnell für einen Menschen: „ok“, es wird nichts gesendet
  const v = {};
  const felder = kontakt ? KF_FIELDS : AF_FIELDS;
  for (const [key, label, required, max] of felder) {
    const val = (form.get(key) || '').toString().trim();
    const feld = AF_LABEL[sp]?.[key] || label;
    if (required && !val) return reply(false, T.fehlt(feld), 400);
    if (val.length > max) return reply(false, T.lang(feld), 400);
    v[key] = val;
  }
  if (!/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]{2,}$/.test(v.email)) return reply(false, T.email, 400);
  if (kontakt) {
    if (!KF_THEMEN.includes(v.thema)) return reply(false, 'Bitte wählen Sie ein Thema aus.', 400);
    if (!['Telefon', 'Video', 'Egal'].includes(v.gespraech)) return reply(false, 'Bitte wählen Sie Telefon, Video oder beides.', 400);
    if (v.gespraech === 'Telefon' && !v.telefon) return reply(false, 'Bitte geben Sie für ein Telefonat Ihre Telefonnummer an.', 400);
  } else {
    if (!/^\d{1,4}$/.test(v.groesse) || +v.groesse < 1) return reply(false, T.zahl, 400);
    if (!['Online', 'Vor Ort', 'Noch offen'].includes(v.format)) return reply(false, T.format, 400);
  }
  if (v.aufgabe.length < 10) return reply(false, T.aufgabe, 400);
  if (form.get('datenschutz') !== 'ja') return reply(false, T.ds, 400);
  if (urlCount(v.aufgabe) + urlCount(v.nachricht || v.termin || '') > 2) return reply(false, T.links, 400);
  if (tsAktiv(env) && !(await turnstileOk((form.get('cf-turnstile-response') || '').toString(), request, env))) {
    return reply(false, T.check, 400);
  }
  if (!env.KONTAKT || !env.ANFRAGE_TO) return reply(false, T.aus, 503);

  const from = 'formular@michaelberning.com';
  const subject = kontakt
    ? `Anfrage Erstgespräch: ${oneLine(v.thema)} (${oneLine(v.name)})`
    : `Anfrage Firmenpilot: ${oneLine(v.firma)} (${oneLine(v.name)})`;
  const text = 'Neue Anfrage über das Formular auf berningai.com\n\n' +
    felder.map(([k, label]) => `${label}: ${v[k] || '–'}`).join('\n') +
    `\nSprache der Seite: ${AF_SPRACHE[sp]}\n\nEingegangen: ${new Date().toLocaleString('de-DE', { timeZone: 'Europe/Berlin' })}\nAntworten Sie direkt auf diese E-Mail, die Antwort geht an ${oneLine(v.email)}.\n`;
  const raw = [
    `From: "Berning AI Formular" <${from}>`, `To: <${env.ANFRAGE_TO}>`, `Reply-To: ${oneLine(v.email)}`,
    `Subject: =?UTF-8?B?${b64(subject)}?=`, `Date: ${new Date().toUTCString()}`,
    `Message-ID: <${crypto.randomUUID()}@michaelberning.com>`, 'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=utf-8', 'Content-Transfer-Encoding: base64', '',
    b64(text).replace(/.{1,76}/g, '$&\r\n'),
  ].join('\r\n');
  try {
    await env.KONTAKT.send(new EmailMessage(from, env.ANFRAGE_TO, raw));
  } catch (e) {
    console.error('Anfrage nicht gesendet', e && e.message);
    return reply(false, T.fehler, 502);
  }
  return reply(true, null, 200);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const moved = hostRedirect(new URL(url));
    if (moved) return moved;
    const { pathname } = url;
    if (pathname === ANFRAGE) return anfrage(request, env);
    if (pathname === KONTAKTFORM) return anfrage(request, env, true);
    if (pathname === '/berning-ai/trainer' || pathname.startsWith(TRAINER)) return trainerArea(request, env, pathname);
    if (BAI_OFFLINE && baiHidden(pathname)) {
      return new Response(request.method === 'HEAD' ? null : PAUSED, { status: 200, headers: {
        'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' } });
    }
    if (!PROTECTED.some(p => pathname.startsWith(p))) {
      const res = await env.ASSETS.fetch(request);
      if (AF_SEITEN.includes(pathname)
          && (res.headers.get('Content-Type') || '').includes('text/html')) return withFormGuards(res, env);
      if (BAI_OFFLINE && (res.headers.get('Content-Type') || '').includes('text/html')) return hideBaiLinks(res, request.url);
      return res;
    }
    if (!authorized(request, env)) {
      return new Response(DENIED, { status: 401, headers: {
        'WWW-Authenticate': 'Basic realm="Berning AI Workshop-Material", charset="UTF-8"',
        'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' } });
    }
    let res;
    if (pathname === '/berning-ai/downloads') {
      res = Response.redirect(new URL(DL, request.url), 301);
    } else if (pathname === DL) {
      res = new Response(request.method === 'HEAD' ? null : await listing(env), { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
    } else if (pathname.startsWith(DL) && (request.method === 'GET' || request.method === 'HEAD')) {
      res = await r2File(request, env, pathname) || await env.ASSETS.fetch(request);
    } else {
      res = await env.ASSETS.fetch(request);
    }
    const out = new Response(res.body, res);
    out.headers.set('Cache-Control', 'private, no-store');
    out.headers.set('X-Robots-Tag', 'noindex, nofollow');
    return out;
  }
};
