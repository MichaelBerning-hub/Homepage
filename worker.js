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
<body><main><h1>Berning AI ist pausiert</h1><p>Dieses Angebot ist derzeit nicht verfügbar.</p><p>Mehr über mich finden Sie auf <a href="https://michaelberning.com/">michaelberning.com</a>.</p></main></body></html>`;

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
      if (![BAI_HOST, 'www.' + BAI_HOST, PERSON_HOST, 'www.' + PERSON_HOST, new URL(requestUrl).hostname].includes(u.hostname)) return;
      if (!baiHidden(u.pathname)) return;
      if (depth > 0) el.remove(); else el.removeAndKeepContent();
    } })
    .transform(res);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const moved = hostRedirect(new URL(url));
    if (moved) return moved;
    const { pathname } = url;
    if (pathname === '/berning-ai/trainer' || pathname.startsWith(TRAINER)) return trainerArea(request, env, pathname);
    if (BAI_OFFLINE && baiHidden(pathname)) {
      return new Response(request.method === 'HEAD' ? null : PAUSED, { status: 200, headers: {
        'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' } });
    }
    if (!PROTECTED.some(p => pathname.startsWith(p))) {
      const res = await env.ASSETS.fetch(request);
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
