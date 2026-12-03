// Passwortschutz für den internen Bereich (Workshop-Material).
// Das Passwort liegt als Cloudflare-Secret MATERIAL_PASSWORD, nicht im Code.
const PROTECTED = ['/berning-ai/material', '/berning-ai/downloads/'];

const DENIED = `<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Interner Bereich | Berning AI</title>
<style>body{margin:0;background:#121214;color:#e7eee8;font-family:system-ui,sans-serif;line-height:1.6;display:grid;place-items:center;min-height:100vh}main{max-width:520px;padding:24px}a{color:#ff6a13}</style></head>
<body><main><h1>Interner Bereich</h1><p>Hier liegt das Material für Teilnehmende und Auftraggeber meiner Workshops. Bitte melden Sie sich mit dem Workshop-Passwort an. Den Benutzernamen können Sie frei wählen.</p><p>Sie haben kein Passwort? Schreiben Sie mir: <a href="mailto:kontakt@michaelberning.com?subject=Workshop-Material%20Berning%20AI">kontakt@michaelberning.com</a></p><p><a href="/berning-ai/material/">Erneut anmelden</a> · <a href="/">Zur Startseite</a></p></main></body></html>`;

function authorized(request, env) {
  const pw = env.MATERIAL_PASSWORD;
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

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (!PROTECTED.some(p => pathname.startsWith(p))) return env.ASSETS.fetch(request);
    if (!authorized(request, env)) {
      return new Response(DENIED, { status: 401, headers: {
        'WWW-Authenticate': 'Basic realm="Berning AI Workshop-Material", charset="UTF-8"',
        'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' } });
    }
    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    out.headers.set('Cache-Control', 'private, no-store');
    out.headers.set('X-Robots-Tag', 'noindex, nofollow');
    return out;
  }
};
