// Passwortschutz für den internen Bereich (Workshop-Material).
// Das Passwort liegt als Cloudflare-Secret MATERIAL_PASSWORD, nicht im Code.
// Die Downloads kommen aus dem R2-Bucket "berning-ai-material" (Bindung MATERIAL).
const PROTECTED = ['/berning-ai/material', '/berning-ai/downloads'];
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
    if (o.key.startsWith('_')) continue; // interne Inhalte (Lernmodul, Lernstand-Übersicht), nicht als Download zeigen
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


// ---------- Lernmodul und Lernstand ----------
// Das Lernmodul liegt im R2-Bucket MATERIAL unter "_lernmodul/" (nicht im öffentlichen Repo)
// und wird unter /berning-ai/material/lernmodul/ angezeigt (Workshop-Passwort).
// Lernergebnisse speichert die D1-Datenbank LERNSTAND (Bindung optional: ohne sie antwortet die API mit 503,
// das Modul speichert dann nur im Browser). Gespeichert werden nur Kurscode, selbst gewählter Spitzname,
// Übung, Punkte und Zeitpunkt; keine Klarnamen, keine E-Mail-Adressen.
const MODUL = '/berning-ai/material/lernmodul/';
const API_TN = '/berning-ai/material/api/lernstand';
const API_TRAINER = '/berning-ai/trainer/api/lernstand';
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', json: 'application/json; charset=utf-8', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', pdf: 'application/pdf' };
const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json; charset=utf-8' } });
const clean = (v, max) => String(v ?? '').normalize('NFC').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, max);

// Datei aus R2 zum Anzeigen (nicht als Download)
async function r2Inline(request, bucket, key) {
  if (key.endsWith('/') || !key.includes('.')) key = key.replace(/\/?$/, '/') + 'index.html';
  const obj = request.method === 'HEAD' ? await bucket.head(key) : await bucket.get(key);
  if (!obj) return new Response('Nicht gefunden.', { status: 404, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
  const headers = new Headers();
  obj.writeHttpMetadata(headers);
  const ext = (key.match(/\.([a-z0-9]+)$/i) || [, ''])[1].toLowerCase();
  if (!headers.get('Content-Type') || headers.get('Content-Type') === 'application/octet-stream') headers.set('Content-Type', TYPES[ext] || 'application/octet-stream');
  headers.set('ETag', obj.httpEtag);
  return new Response(request.method === 'HEAD' ? null : obj.body, { headers });
}

async function apiTeilnehmende(request, env) {
  if (!env.LERNSTAND) return json({ error: 'Speicher nicht eingerichtet' }, 503);
  const url = new URL(request.url);
  if (request.method === 'GET') {
    const kurs = clean(url.searchParams.get('kurs'), 40), nick = clean(url.searchParams.get('nick'), 40);
    if (!kurs || !nick) return json({ error: 'kurs und nick fehlen' }, 400);
    const { results } = await env.LERNSTAND.prepare(
      'SELECT kapitel, uebung, punkte, max, MAX(zeit) AS zeit FROM ergebnisse WHERE kurs = ?1 AND nick = ?2 GROUP BY kapitel, uebung ORDER BY kapitel, uebung'
    ).bind(kurs, nick).all();
    return json({ kurs, nick, ergebnisse: results });
  }
  if (request.method === 'POST') {
    let b;
    try { b = await request.json(); } catch { return json({ error: 'ungültige Daten' }, 400); }
    const kurs = clean(b.kurs, 40), nick = clean(b.nick, 40), kapitel = clean(b.kapitel, 20), uebung = clean(b.uebung, 60);
    const punkte = Math.max(0, Math.min(100, Number(b.punkte) | 0)), max = Math.max(1, Math.min(100, Number(b.max) | 0));
    const fehler = clean(Array.isArray(b.fehler) ? b.fehler.join('|') : '', 400);
    if (!kurs || !nick || !kapitel || !uebung) return json({ error: 'Angaben fehlen' }, 400);
    // Ergebnis ersetzen: pro Person und Übung zählt der letzte Versuch, Versuche werden mitgezählt
    await env.LERNSTAND.prepare(
      `INSERT INTO ergebnisse (kurs, nick, kapitel, uebung, punkte, max, fehler, versuche, zeit) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, 1, ?8)
       ON CONFLICT (kurs, nick, uebung) DO UPDATE SET punkte = excluded.punkte, max = excluded.max, fehler = excluded.fehler, versuche = versuche + 1, zeit = excluded.zeit`
    ).bind(kurs, nick, kapitel, uebung, punkte, max, fehler, new Date().toISOString()).run();
    return json({ ok: true });
  }
  return json({ error: 'Methode nicht erlaubt' }, 405);
}

async function apiTrainer(request, env) {
  if (!env.LERNSTAND) return json({ error: 'Speicher nicht eingerichtet' }, 503);
  const url = new URL(request.url);
  if (request.method === 'GET') {
    const kurs = clean(url.searchParams.get('kurs'), 40);
    if (!kurs) {
      const { results } = await env.LERNSTAND.prepare('SELECT kurs, COUNT(DISTINCT nick) AS personen, MAX(zeit) AS zuletzt FROM ergebnisse GROUP BY kurs ORDER BY zuletzt DESC').all();
      return json({ kurse: results });
    }
    const { results } = await env.LERNSTAND.prepare('SELECT nick, kapitel, uebung, punkte, max, fehler, versuche, zeit FROM ergebnisse WHERE kurs = ?1 ORDER BY nick, kapitel, uebung').bind(kurs).all();
    return json({ kurs, ergebnisse: results });
  }
  if (request.method === 'DELETE') {
    const kurs = clean(url.searchParams.get('kurs'), 40);
    if (!kurs) return json({ error: 'kurs fehlt' }, 400);
    await env.LERNSTAND.prepare('DELETE FROM ergebnisse WHERE kurs = ?1').bind(kurs).run();
    return json({ ok: true });
  }
  return json({ error: 'Methode nicht erlaubt' }, 405);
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
  if (pathname === API_TRAINER) {
    const r = await apiTrainer(request, env);
    for (const [k, v] of Object.entries(nostore)) r.headers.set(k, v);
    return r;
  }
  if (request.method !== 'GET' && request.method !== 'HEAD') return new Response(null, { status: 405, headers: nostore });
  if (pathname === TRAINER + 'lernstand') return Response.redirect(new URL(TRAINER + 'lernstand/', request.url), 301);
  if (pathname.startsWith(TRAINER + 'lernstand/')) {
    const r = await r2Inline(request, env.TRAINER, '_lernstand/' + pathname.slice((TRAINER + 'lernstand/').length));
    const out = new Response(r.body, r);
    for (const [k, v] of Object.entries(nostore)) out.headers.set(k, v);
    return out;
  }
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

// Zwei Adressen, zwei Rollen:
//   michaelberning.com  Michael als Person (Startseite, Lebenslauf, Lernwirksam, Ratgeber, Apps)
//   berningai.com       Berning AI (alles unter /berning-ai/)
// www.* und weitere Domains (z. B. berningai.de) leiten dauerhaft (301) auf die passende Hauptadresse.
// berningai.com/ führt auf /berning-ai/, michaelberning.com/berning-ai/… auf berningai.com.
// Bewusst KEINE Weiterleitung von berningai.com auf michaelberning.com: Bis 08.12.2026 leitete
// michaelberning.com dauerhaft auf berningai.com, Browser haben das gespeichert; ein Rückweg gäbe
// Endlosschleifen. Profilseiten bleiben deshalb auch unter berningai.com erreichbar, die
// canonical-Angaben in den Seiten zeigen auf michaelberning.com.
// Die beiden neuen Weiterleitungen sind vorerst vorübergehend (302); nach der Probezeit auf 301 stellen.
const PERSON_HOST = 'michaelberning.com';
const BAI_HOST = 'berningai.com';
const BAI_START = '/berning-ai/';
const isBai = p => p === '/berning-ai' || p.startsWith('/berning-ai/');

function hostRedirect(url) {
  const host = url.hostname;
  if (host.endsWith('.workers.dev') || host === 'localhost' || host === '127.0.0.1') return null;
  const target = host.includes('berningai') ? BAI_HOST : PERSON_HOST;
  if (host !== target) {
    url.hostname = target; url.protocol = 'https:'; url.port = '';
    return Response.redirect(url.toString(), 301);
  }
  if (host === BAI_HOST && url.pathname === '/') {
    url.pathname = BAI_START;
    return Response.redirect(url.toString(), 302);
  }
  if (host === PERSON_HOST && isBai(url.pathname)) {
    url.hostname = BAI_HOST;
    return Response.redirect(url.toString(), 302);
  }
  return null;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const moved = hostRedirect(new URL(url));
    if (moved) return moved;
    const { pathname } = url;
    if (pathname === '/berning-ai/trainer' || pathname.startsWith(TRAINER)) return trainerArea(request, env, pathname);
    if (!PROTECTED.some(p => pathname.startsWith(p))) return env.ASSETS.fetch(request);
    if (!authorized(request, env)) {
      return new Response(DENIED, { status: 401, headers: {
        'WWW-Authenticate': 'Basic realm="Berning AI Workshop-Material", charset="UTF-8"',
        'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' } });
    }
    let res;
    if (pathname === API_TN) {
      res = await apiTeilnehmende(request, env);
    } else if (pathname === '/berning-ai/material/lernmodul') {
      res = Response.redirect(new URL(MODUL, request.url), 301);
    } else if (pathname.startsWith(MODUL) && (request.method === 'GET' || request.method === 'HEAD')) {
      let key;
      try { key = '_lernmodul/' + decodeURIComponent(pathname.slice(MODUL.length)); } catch { key = '_lernmodul/'; }
      res = await r2Inline(request, env.MATERIAL, key);
    } else if (pathname === '/berning-ai/downloads') {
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
