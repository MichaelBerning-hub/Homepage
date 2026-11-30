#!/usr/bin/env python3
"""Einmaliger Umbau der Unterseiten auf das dunkle Design der Startseite.

- erzwingt die vorhandenen Dunkel-Varianten (prefers-color-scheme, light-dark)
- rechnet alle übrigen Farben nach ihrer Rolle um (Fläche, Text, Linie, Akzent);
  Farben mit fester Bedeutung (richtig/falsch, der/die/das, Altersgruppen) behalten ihren Farbton
- ersetzt Kopf- und Fußbereich durch die gemeinsame Fassung und bindet /assets/css/site.css ein

Bereits umgebaute Dateien (Marker „mb-theme“) werden übersprungen.
Aufruf: python3 tools/theme_pages.py
"""
import colorsys, html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "mb-theme"

PAGES = [  # (Datei, Kopf/Fuß tauschen)
    ("berning-ai/index.html", True), ("ki-kompetenz/index.html", True),
    ("lernwirksam/index.html", True), ("lernwirksam/en/index.html", True), ("lernwirksam/es/index.html", True),
    ("lernwirksam/lernbegleiter-konzept.html", True), ("lernwirksam/praxisempfang/index.html", True),
    ("lernwirksam/prompt-werkstatt/index.html", True), ("oekoambulanz/index.html", True),
    ("quellen/index.html", True), ("quellen/en/index.html", True), ("quellen/es/index.html", True),
    ("zukunftsakademie/index.html", True), ("impressum.html", True), ("datenschutz.html", True),
    ("visitenkarte/index.html", False), ("apps/integrationskurs/index.html", False),
]
CSS_FILES = ["legal.css", "lernwirksam/assets/foerderkreislauf.css"]

# ---------------------------------------------------------------- Farben
SEMANTIC = {"kids", "teens", "adults", "pros", "der", "die", "das", "good", "crit", "warn", "signal",
            "signal-soft", "c", "cl", "desk", "deskd", "pollen"}
NAME_ROLES = [
    (("ink", "text", "muted", "mute", "fg"), "fg"),
    (("line", "border", "rule"), "line"),
    (("paper", "surface", "bg", "card", "wall", "floor", "soft", "tint", "deep", "shade"), "bg"),
    (("accent", "teal", "green", "leaf", "brand", "primary"), "accent"),
]

def role_for(prop):
    p = prop.lower().strip()
    if p.startswith("--"):
        name = p[2:]
        if name in SEMANTIC:
            return "semantic"
        for keys, role in NAME_ROLES:
            if any(k == name or name.startswith(k + "-") or name.endswith("-" + k) or k in name.split("-") for k in keys):
                return role
        return "auto"
    if p in ("color", "caret-color", "text-decoration-color", "-webkit-text-fill-color", "text-emphasis-color"):
        return "fg"
    if p.startswith("background"):
        return "bg"
    if p.startswith("border") or p.startswith("outline") or p.startswith("column-rule"):
        return "line"
    if "shadow" in p:
        return "shadow"
    if p in ("fill", "stop-color", "flood-color"):
        return "fill"
    if p == "stroke":
        return "stroke"
    if p == "accent-color":
        return "accent"
    return "auto"

def parse(tok):
    t = tok.strip().lower()
    if t == "white": return (1, 1, 1, 1)
    if t == "black": return (0, 0, 0, 1)
    if t.startswith("#"):
        h = t[1:]
        if len(h) in (3, 4): h = "".join(c * 2 for c in h)
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1
        return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
    m = re.match(r"rgba?\(([^)]*)\)", t)
    if m:
        parts = [x for x in re.split(r"[\s,/]+", m[1]) if x]
        vals = [float(x[:-1]) * 2.55 if x.endswith("%") else float(x) for x in parts[:3]]
        a = parts[3] if len(parts) > 3 else "1"
        a = float(a[:-1]) / 100 if a.endswith("%") else float(a)
        return (vals[0] / 255, vals[1] / 255, vals[2] / 255, a)
    return None

def fmt(r, g, b, a):
    r, g, b = (max(0, min(255, round(x * 255))) for x in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}" if a >= 0.999 else f"rgba({r},{g},{b},{a:.3g})"

def hls(h_deg, l, s, a):
    r, g, b = colorsys.hls_to_rgb((h_deg % 360) / 360, max(0, min(1, l)), max(0, min(1, s)))
    return fmt(r, g, b, a)

ORANGE, ORANGE_L, ORANGE_D = (1, .416, .075), (1, .541, .239), (.91, .353, .047)
def neutral(l, a): return hls(240, l, .05, a)

def map_color(c, role):
    r, g, b, a = c
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    hd = h * 360
    chroma = s > .2 and .1 < l < .93
    is_accent_hue = chroma and 80 <= hd <= 255

    if role == "semantic":
        return hls(hd, .16, s * .6, a) if l > .8 else fmt(r, g, b, a)
    if role == "shadow":
        return fmt(0, 0, 0, a) if l > .5 else fmt(r, g, b, a)
    if role == "auto":
        role = "accent" if chroma else ("bg" if l > .5 else "fg")
    if role == "fill":
        role = "accent" if is_accent_hue else ("bg" if l > .6 else "fg")
    if role == "stroke":
        role = "accent" if is_accent_hue else ("line" if l > .6 else "fg")

    if chroma and not is_accent_hue:          # Gelb, Rot, Lila: Farbton behalten, Helligkeit anpassen
        if role in ("bg",) and l > .8: return hls(hd, .15, s * .55, a)
        if role == "fg" and l < .55: return hls(hd, .7, min(1, s * 1.1), a)
        return fmt(r, g, b, a)

    if is_accent_hue:                          # Grün/Petrol/Blau -> Orange
        if role == "fg": return fmt(*ORANGE_L, a)
        if role == "line": return fmt(.42, .2, .08, a) if a >= .999 else fmt(*ORANGE, a)
        if l >= .7: return neutral(.07, a)                # zarte Tönung -> leicht angehobenes Dunkel
        if l < .2: return neutral(.08, a)                 # sehr dunkle Fläche -> neutral dunkel
        return fmt(*(ORANGE_D if l < .3 else ORANGE), a)

    # neutrale Töne
    if role == "fg":
        return neutral(max(.6, .97 - l * .8), a) if l < .6 else fmt(r, g, b, a)
    if role == "line":
        return neutral(.18, a) if l > .3 else neutral(max(l, .16), a)
    if role == "accent":
        return fmt(*ORANGE, a)
    # bg
    if l >= .8: return neutral(.035 + (l - .8) / .2 * .075, a)
    if l >= .5: return neutral(.13, a)
    return neutral(.05 + l * .3, a)

COLOR_RE = re.compile(r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b|rgba?\([^)]*\)|\b(?:white|black)\b")

def transform_value(prop, value):
    role = role_for(prop)
    def rep(m):
        c = parse(m.group(0))
        return map_color(c, role) if c else m.group(0)
    return COLOR_RE.sub(rep, value)

def force_dark(css):
    css = re.sub(r"light-dark\(\s*((?:[^(),]|\([^)]*\))+?)\s*,\s*((?:[^(),]|\([^)]*\))+?)\s*\)", r"\2", css)
    css = re.sub(r"\(\s*prefers-color-scheme\s*:\s*dark\s*\)", "(min-width:0px)", css)
    css = re.sub(r"\(\s*prefers-color-scheme\s*:\s*light\s*\)", "(max-width:-1px)", css)
    css = re.sub(r"color-scheme\s*:\s*light(\s+dark)?", "color-scheme:dark", css)
    return css

DECL_RE = re.compile(r"(--[\w-]+|[a-zA-Z-]+)(\s*:\s*)([^;{}]+)")
def transform_css(css):
    css = force_dark(css)
    return DECL_RE.sub(lambda m: m[1] + m[2] + transform_value(m[1], m[3]), css)

def transform_html_colors(doc):
    doc = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m[1] + transform_css(m[2]) + m[3], doc, flags=re.S)
    doc = re.sub(r'(\sstyle=")([^"]*)(")', lambda m: m[1] + transform_css(m[2]) + m[3], doc)
    doc = re.sub(r"(\sstyle=')([^']*)(')", lambda m: m[1] + transform_css(m[2]) + m[3], doc)
    doc = re.sub(r'(\s(fill|stroke|stop-color|flood-color|color)=")([^"]+)(")',
                 lambda m: m[1] + transform_value(m[2], m[3]) + m[4], doc)
    doc = re.sub(r'(<meta name="theme-color" content=")[^"]*(")', r"\1#050505\2", doc)
    return doc

# ---------------------------------------------------------------- Kopf und Fuß
LOGO = ('<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M4 15 20 24V39L4 30Z" fill="#ff6a13"/>'
        '<path d="M36 15 20 24V39L36 30Z" fill="#b3360a"/><path class="lid" d="M20 2 36 11 20 20 4 11Z" fill="#ffb37a"/></svg>')
T = {
    "de": dict(home="Startseite", contact="Kontakt", nav="Abschnitte", legal="Impressum", privacy="Datenschutz",
               sources="Links &amp; Quellen", root="/", lw="/lernwirksam/", q="/quellen/", logo="Michael Berning – zur Startseite"),
    "en": dict(home="Home", contact="Contact", nav="Sections", legal="Legal notice", privacy="Privacy",
               sources="Links &amp; sources", root="/en/", lw="/lernwirksam/en/", q="/quellen/en/", logo="Michael Berning – home"),
    "es": dict(home="Inicio", contact="Contacto", nav="Secciones", legal="Aviso legal", privacy="Privacidad",
               sources="Enlaces y fuentes", root="/es/", lw="/lernwirksam/es/", q="/quellen/es/", logo="Michael Berning – inicio"),
}

def section_label(doc, header):
    m = re.search(r'class="brand"[^>]*>([^<]*)</a>', header or "")
    if m and "/" in m[1]:
        return m[1].split("/", 1)[1].strip()
    t = re.search(r"<title>(.*?)</title>", doc, re.S)
    t = html.unescape(t[1]).strip() if t else ""
    for sep in (" – ", " | ", " - ", " · "):
        if sep in t:
            parts = [p.strip() for p in t.split(sep)]
            parts = [p for p in parts if "Michael Berning" not in p] or parts
            return parts[0]
    return t.replace("Michael Berning", "").strip(" –|") or "Michael Berning"

def build_header(lang, label, nav_links, langs):
    t = T[lang]
    nav = f'<nav class="mb-nav" aria-label="{t["nav"]}">{"".join(nav_links)}</nav>' if nav_links else '<span class="mb-nav"></span>'
    lg = f'<div class="mb-langs" aria-label="Language">{"".join(langs)}</div>' if langs else ""
    return (f'<header class="mb-header"><div class="mb-wrap">'
            f'<a class="mb-logo" href="{t["root"]}" aria-label="{t["logo"]}">{LOGO}<span><b>Michael Berning</b><small>{label}</small></span></a>'
            f'{nav}<div class="mb-actions">{lg}<a class="mb-home" href="{t["root"]}">← {t["home"]}</a>'
            f'<a class="mb-btn" href="{t["root"]}#kontakt">{t["contact"]}</a></div></div></header>')

STD = ("/", "/en/", "/es/", "/impressum", "/impressum.html", "/datenschutz", "/datenschutz.html",
       "/quellen/", "/quellen/en/", "/quellen/es/", "/lernwirksam/", "/lernwirksam/en/", "/lernwirksam/es/")

def build_footer(lang, old_footer):
    t = T[lang]
    extras = []
    for m in re.finditer(r'<a\s[^>]*href="([^"]+)"[^>]*>(.*?)</a>', old_footer or "", re.S):
        if m[1] not in STD:
            extras.append(f'<a href="{m[1]}">{m[2].strip()}</a>')
    ex = f'<p class="mb-extra">{" · ".join(extras)}</p>' if extras else ""
    return (f'<footer class="mb-footer"><div class="mb-wrap"><span>© 2026 Michael Berning · Lingen (Ems)</span>'
            f'<nav><a href="{t["root"]}">{t["home"]}</a><a href="{t["lw"]}">Lernwirksam</a><a href="/berning-ai/">Berning AI</a>'
            f'<a href="{t["q"]}">{t["sources"]}</a><a href="/impressum">{t["legal"]}</a><a href="/datenschutz">{t["privacy"]}</a></nav>'
            f'{ex}</div></footer>')

def swap_chrome(doc):
    lang = (re.search(r'<html[^>]*\slang="(\w\w)', doc) or [None, "de"])[1]
    lang = lang if lang in T else "de"
    hm = re.search(r"<header\b.*?</header>", doc, re.S)
    header = hm[0] if hm else ""
    nav_links, langs = [], []
    navm = re.search(r"<nav\b.*?</nav>", header, re.S)
    if navm:
        for a in re.finditer(r'<a\s[^>]*href="(#[^"]+)"[^>]*>(.*?)</a>', navm[0], re.S):
            nav_links.append(f'<a href="{a[1]}">{a[2].strip()}</a>')
    lm = re.search(r'<div class="langs".*?</div>', header, re.S)
    if lm:
        for a in re.finditer(r"<a\s([^>]*)>(.*?)</a>", lm[0], re.S):
            attrs = a[1]
            short = {"Deutsch": "DE", "English": "EN", "Español": "ES"}.get(a[2].strip(), a[2].strip())
            langs.append(f"<a {attrs}>{short}</a>")
    new_header = build_header(lang, section_label(doc, header), nav_links, langs)
    if hm:
        doc = doc[:hm.start()] + new_header + doc[hm.end():]
    else:
        bm = re.search(r"<body[^>]*>\s*(<a class=\"skip\"[^>]*>.*?</a>\s*)?", doc, re.S)
        doc = doc[:bm.end()] + new_header + "\n" + doc[bm.end():]
    fm = None
    for fm in re.finditer(r"<footer\b.*?</footer>", doc, re.S):
        pass
    new_footer = build_footer(lang, fm[0] if fm else "")
    if fm:
        doc = doc[:fm.start()] + new_footer + doc[fm.end():]
    else:
        i = doc.rindex("</body>")
        doc = doc[:i] + new_footer + "\n" + doc[i:]
    return doc

def add_head(doc):
    doc = doc.replace("</head>", f'<link rel="stylesheet" href="/assets/css/site.css"><!-- {MARK} -->\n</head>', 1)
    if 'rel="icon"' not in doc:
        doc = doc.replace("</head>", '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">\n</head>', 1)
    return doc

def main():
    for rel, chrome in PAGES:
        p = ROOT / rel
        doc = p.read_text(encoding="utf-8")
        if MARK in doc:
            print("übersprungen:", rel); continue
        doc = transform_html_colors(doc)
        if chrome:
            doc = swap_chrome(doc)
        doc = add_head(doc)
        p.write_text(doc, encoding="utf-8")
        print("umgebaut:", rel)
    for rel in CSS_FILES:
        p = ROOT / rel
        css = p.read_text(encoding="utf-8")
        if MARK in css:
            continue
        p.write_text(f"/* {MARK} */\n" + transform_css(css), encoding="utf-8")
        print("umgebaut:", rel)

if __name__ == "__main__":
    main()
