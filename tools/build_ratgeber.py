#!/usr/bin/env python3
"""Baut die frei zugängliche Online-Fassung des Ratgebers „Bio trifft Bot“.

Aufruf:  python3 tools/build_ratgeber.py tools/ratgeber-bio-trifft-bot.md
Schreibt lernwirksam/bio-trifft-bot/lesen/index.html.
"""
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "lernwirksam" / "bio-trifft-bot"

TITLE = "Bio trifft Bot"
SUB = "Ein Einstieg in KI für Biologielehrkräfte"
MAIL = "mailto:kontakt@michaelberning.com?subject=Ratgeber%20%E2%80%9EBio%20trifft%20Bot%E2%80%9C"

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
<link rel="canonical" href="https://berningai.com{canonical}">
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


def main():
    text = Path(sys.argv[1]).read_text(encoding="utf-8").replace("<!--CUT-->", "")
    page = head(TITLE + " – online lesen", "Bio trifft Bot: Ein Einstieg in KI für Biologielehrkräfte. Der komplette Ratgeber kostenlos online: Grundlagen, Datenschutz, Prompts, Unterrichtsskizzen.", "/lernwirksam/bio-trifft-bot/lesen/") + f"""
<section class="hero"><div class="wrap">
<span class="tag">Ratgeber · frei zugänglich · alle 11 Kapitel</span>
<h1>{TITLE}</h1>
<p class="sub">{SUB}</p>
<p class="meta">Michael Berning · Stand: Dezember 2026</p>
<div class="toolbar noprint"><a class="btn" href="/lernwirksam/bio-trifft-bot/bio-trifft-bot-ratgeber.pdf?v=20261214" download>Gestaltete PDF herunterladen (7,5 MB)</a></div>
</div></section>
<div class="wrap">
<article>
{md(text)}
</article>
<section class="box cta noprint" aria-labelledby="h-kontakt">
<h2 id="h-kontakt">Fragen oder Fortbildung?</h2>
<p>Sie möchten den Ratgeber in Ihrer Fachgruppe nutzen oder eine Fortbildung dazu? Schreiben Sie mir.</p>
<p><a class="btn" href="{MAIL}">Per E-Mail schreiben</a></p>
</section>
</div>
</main>
{FOOTER}
</body>
</html>
"""
    out = BASE / "lesen"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    print("Online-Fassung gebaut.")


if __name__ == "__main__":
    main()
