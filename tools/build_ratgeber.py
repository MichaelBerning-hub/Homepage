#!/usr/bin/env python3
"""Baut Leseprobe und geschützte Vollansicht des Ratgebers „Bio trifft Bot“.

Der Volltext liegt NICHT im Repository (es ist öffentlich). Aufruf:

    RATGEBER_CODE='…' python3 tools/build_ratgeber.py /pfad/zu/ratgeber.md

- Alles vor der Zeile <!--CUT--> wird zur öffentlichen Leseprobe.
- Der ganze Text wird mit dem Zugangscode verschlüsselt (PBKDF2-SHA256 + AES-GCM)
  und in die Vollansicht geschrieben. Entschlüsselt wird erst im Browser.
- Neuer Zugangscode = Skript mit neuem RATGEBER_CODE erneut ausführen.
"""
import base64, json, os, sys, secrets
from pathlib import Path

import markdown
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ITER = 600_000
ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "lernwirksam" / "bio-trifft-bot"

TITLE = "Bio trifft Bot"
SUB = "Ein Einstieg in KI für Biologielehrkräfte"
MAIL = "mailto:kontakt@michaelberning.com?subject=Anfrage%20Ratgeber%20%E2%80%9EBio%20trifft%20Bot%E2%80%9C"

CSS = """:root{color-scheme:dark;--ink:#f4f4f5;--muted:#a1a1aa;--card:#18181b;--card2:#202024;--line:#2a2a2f;--accent:#ff6a13;--accent2:#ff8a3d;--display:"Bricolage Grotesque","Arial Black",Arial,sans-serif}
*{box-sizing:border-box;min-width:0}
body{margin:0;color:var(--ink);font:17px/1.7 "Atkinson Hyperlegible",system-ui,sans-serif}
h1,h2,h3{font-family:var(--display);margin:0}
.wrap{max-width:760px;margin:0 auto;padding:0 22px}
.hero{padding:clamp(30px,6vw,56px) 0 6px}
.tag{display:inline-block;color:var(--accent);font-weight:700;font-size:.78rem;letter-spacing:.16em;text-transform:uppercase;margin-bottom:10px}
h1{font-size:clamp(2rem,5vw,3rem);text-wrap:balance}
.sub{font-family:var(--display);color:#d4d4d8;font-size:clamp(1.1rem,2.6vw,1.4rem);margin:6px 0 0}
.meta{color:var(--muted);font-size:.95rem;margin:14px 0 0}
article{padding:10px 0 20px}
article h2{font-size:clamp(1.35rem,3vw,1.8rem);margin:42px 0 14px;padding-top:18px;border-top:1px solid var(--line)}
article p{margin:12px 0}
article ul,article ol{padding-left:1.6em}article li{margin:6px 0}
article strong{color:#fff}
article hr{border:0;border-top:1px solid var(--line);margin:36px 0 10px}
.box{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:clamp(18px,4vw,28px);margin:26px 0}
.box h2{font-size:clamp(1.3rem,3vw,1.7rem);margin:0 0 10px}
.locked{list-style:none;padding:0;margin:10px 0 0}
.locked li{padding:8px 0;border-bottom:1px solid var(--line);color:var(--muted)}
.locked li::before{content:"🔒 ";}
.cta{border-color:var(--accent)}
.btn{display:inline-flex;align-items:center;min-height:46px;padding:0 20px;border-radius:999px;border:0;background:var(--accent);color:#0a0a0a;font:700 1rem "Atkinson Hyperlegible",system-ui,sans-serif;cursor:pointer;text-decoration:none;margin:10px 8px 0 0}
.btn.ghost{background:transparent;border:1px solid var(--line);color:var(--ink)}
.btn:focus-visible,input:focus-visible{outline:3px solid var(--accent2);outline-offset:2px}
label{display:block;font-weight:700;margin:6px 0}
input{width:100%;max-width:360px;min-height:46px;padding:0 14px;border-radius:12px;border:1px solid var(--line);background:var(--card2);color:var(--ink);font:inherit}
.err{color:#fca5a5;min-height:1.6em;margin:8px 0 0}
.small{color:var(--muted);font-size:.9rem}
#title:focus{outline:none}
.toolbar{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0 0}
@media print{.mb-header,.mb-footer,.toolbar,.noprint{display:none!important}body{background:#fff;color:#000;font-size:11pt}article strong{color:#000}article h2{border-color:#ccc}.tag{color:#b3360a}.sub,.meta{color:#333}}"""

HEADER = """<header class="mb-header"><div class="mb-wrap"><a class="mb-logo" href="/" aria-label="Michael Berning – zur Startseite"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M4 15 20 24V39L4 30Z" fill="#ff6a13"/><path d="M36 15 20 24V39L36 30Z" fill="#b3360a"/><path class="lid" d="M20 2 36 11 20 20 4 11Z" fill="#ffb37a"/></svg><span><b>Michael Berning</b><small>Ratgeber</small></span></a><span class="mb-nav"></span><div class="mb-actions"><a class="mb-home" href="/lernwirksam/bio-trifft-bot/">← Zum Ratgeber</a><a class="mb-btn" href="/#kontakt">Kontakt</a></div></div></header>"""
FOOTER = """<footer class="mb-footer"><div class="mb-wrap"><span>© 2026 Michael Berning · Lingen (Ems)</span><nav><a href="/">Startseite</a><a href="/lernwirksam/">Lernwirksam</a><a href="/berning-ai/">Berning AI</a><a href="/quellen/">Links &amp; Quellen</a><a href="/impressum">Impressum</a><a href="/datenschutz">Datenschutz</a></nav></div></footer>"""


def head(title, desc, canonical, robots=None, extra=""):
    r = f'\n<meta name="robots" content="{robots}">' if robots else ""
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Michael Berning</title>
<meta name="description" content="{desc}">{r}
<link rel="canonical" href="https://michaelberning.com{canonical}">
<link rel="icon" href="/assets/favicon.svg">
<link rel="stylesheet" href="/fonts.css">
<link rel="stylesheet" href="/assets/css/site.css"><!-- mb-theme -->
<style>
{CSS}
</style>{extra}
</head>
<body>
{HEADER}
<main id="main">"""


def md(text):
    return markdown.markdown(text, extensions=["sane_lists"])


def chapter_titles(text):
    return [l[3:].strip() for l in text.splitlines() if l.startswith("## ")]


def encrypt(plain: str, code: str) -> dict:
    salt, iv = secrets.token_bytes(16), secrets.token_bytes(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(code.encode())
    ct = AESGCM(key).encrypt(iv, plain.encode(), None)
    b = lambda x: base64.b64encode(x).decode()
    return {"v": 1, "iter": ITER, "salt": b(salt), "iv": b(iv), "ct": b(ct)}


def main():
    src, code = Path(sys.argv[1]), os.environ.get("RATGEBER_CODE", "").strip()
    if not code:
        sys.exit("RATGEBER_CODE fehlt.")
    text = src.read_text(encoding="utf-8")
    sample, _ = text.split("<!--CUT-->", 1)
    full = text.replace("<!--CUT-->", "")
    rest = chapter_titles(text.split("<!--CUT-->", 1)[1])

    # Leseprobe (öffentlich)
    locked = "\n".join(f"<li>{t}</li>" for t in rest)
    page = head("Leseprobe: " + TITLE, "Leseprobe aus dem Ratgeber „Bio trifft Bot: Ein Einstieg in KI für Biologielehrkräfte“: Einleitung und Grundlagen.", "/lernwirksam/bio-trifft-bot/leseprobe/") + f"""
<section class="hero"><div class="wrap">
<span class="tag">Leseprobe · Kapitel 1 und 2 von 11</span>
<h1>{TITLE}</h1>
<p class="sub">{SUB}</p>
</div></section>
<div class="wrap">
<article>
{md(sample)}
</article>
<section class="box cta" aria-labelledby="h-weiter">
<h2 id="h-weiter">So geht es weiter</h2>
<p>In der Vollansicht folgen neun weitere Kapitel, jedes mit einem Praxisbeispiel:</p>
<ul class="locked">
{locked}
</ul>
<p><a class="btn" href="/lernwirksam/bio-trifft-bot/vollansicht/">Zur Vollansicht (mit Zugangscode)</a><a class="btn ghost button secondary" href="{MAIL}">Zugangscode anfragen</a></p>
</section>
</div>
</main>
{FOOTER}
</body>
</html>
"""
    (BASE / "leseprobe").mkdir(parents=True, exist_ok=True)
    (BASE / "leseprobe" / "index.html").write_text(page, encoding="utf-8")

    # Vollansicht (verschlüsselt)
    payload = json.dumps(encrypt(md(full), code))
    js = """
<script>
(function(){
var DATA=__DATA__,KEY='bio-trifft-bot-code';
var form=document.getElementById('unlock'),inp=document.getElementById('code'),err=document.getElementById('err'),gate=document.getElementById('gate'),out=document.getElementById('out'),btn=document.getElementById('go');
function b64(s){var r=atob(s),a=new Uint8Array(r.length);for(var i=0;i<r.length;i++)a[i]=r.charCodeAt(i);return a;}
async function open(code){
 var base=await crypto.subtle.importKey('raw',new TextEncoder().encode(code),'PBKDF2',false,['deriveKey']);
 var key=await crypto.subtle.deriveKey({name:'PBKDF2',salt:b64(DATA.salt),iterations:DATA.iter,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['decrypt']);
 var pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:b64(DATA.iv)},key,b64(DATA.ct));
 return new TextDecoder().decode(pt);
}
async function tryCode(code,quiet){
 btn.disabled=true;if(!quiet)err.textContent='Wird geprüft …';
 try{
  var html=await open(code);
  document.getElementById('text').innerHTML=html;gate.hidden=true;out.hidden=false;
  try{sessionStorage.setItem(KEY,code);}catch(e){}
  document.getElementById('title').focus();
 }catch(e){
  if(!quiet){err.textContent='Der Zugangscode stimmt nicht. Bitte prüfen Sie Groß- und Kleinschreibung.';inp.focus();}
  try{sessionStorage.removeItem(KEY);}catch(e2){}
 }
 btn.disabled=false;
}
form.addEventListener('submit',function(e){e.preventDefault();var c=inp.value.trim();if(c)tryCode(c,false);});
document.getElementById('print').addEventListener('click',function(){window.print();});
document.getElementById('lock').addEventListener('click',function(){try{sessionStorage.removeItem(KEY);}catch(e){}location.reload();});
if(!window.crypto||!crypto.subtle){err.textContent='Ihr Browser unterstützt die Entschlüsselung nicht. Bitte nutzen Sie einen aktuellen Browser.';btn.disabled=true;return;}
var saved=null;try{saved=sessionStorage.getItem(KEY);}catch(e){}
if(saved)tryCode(saved,true);
})();
</script>""".replace("__DATA__", payload)
    page = head("Vollansicht: " + TITLE, "Geschützte Vollansicht des Ratgebers „Bio trifft Bot“.", "/lernwirksam/bio-trifft-bot/vollansicht/", robots="noindex,nofollow") + f"""
<section class="hero"><div class="wrap">
<span class="tag">Vollansicht · alle 11 Kapitel</span>
<h1 id="title" tabindex="-1">{TITLE}</h1>
<p class="sub">{SUB}</p>
<p class="meta">Michael Berning · Stand: Dezember 2026</p>
</div></section>
<div class="wrap">
<section class="box" id="gate" aria-labelledby="h-gate">
<h2 id="h-gate">Zugangscode eingeben</h2>
<p>Die Vollansicht ist geschützt. Den Zugangscode erhalten Sie von mir auf Anfrage.</p>
<form id="unlock" autocomplete="off">
<label for="code">Zugangscode</label>
<input id="code" name="code" type="password" autocomplete="off" spellcheck="false" required>
<p class="err" id="err" role="status" aria-live="polite"></p>
<button class="btn" id="go" type="submit">Öffnen</button><a class="btn ghost button secondary" href="/lernwirksam/bio-trifft-bot/leseprobe/">Erst die Leseprobe lesen</a>
</form>
<p class="small">Noch keinen Code? <a href="{MAIL}">Per E-Mail anfragen</a>. Der Text wird erst in Ihrem Browser entschlüsselt. Ihr Code wird nicht an einen Server übertragen.</p>
</section>
<div id="out" hidden>
<div class="toolbar noprint"><button class="btn ghost" id="print" type="button">Drucken oder als PDF speichern</button><button class="btn ghost" id="lock" type="button">Wieder sperren</button></div>
<article id="text"></article>
</div>
</div>
</main>
{FOOTER}{js}
</body>
</html>
"""
    (BASE / "vollansicht").mkdir(parents=True, exist_ok=True)
    (BASE / "vollansicht" / "index.html").write_text(page, encoding="utf-8")
    print("Leseprobe und Vollansicht gebaut.")


if __name__ == "__main__":
    main()
