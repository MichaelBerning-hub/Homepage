#!/usr/bin/env python3
"""Erzeugt die englischen Fassungen der Lernmodule aus den deutschen Seiten.

    python3 tools/build_lernmodule_en.py

Die deutsche Seite ist die Quelle. Übersetzungen stehen in tools/lernmodule-en/<name>.txt:
eine Zeile Deutsch, darunter eine Zeile mit "=> " und dem Englischen. Jeder deutsche Text muss auf der
Seite vorkommen, sonst bricht das Skript ab. Bleibt deutscher Text übrig, nennt es ihn und bricht ab.
In den englischen Texten nur typografische Anführungszeichen und Apostrophe verwenden (“ ” ’), die Texte stehen in JavaScript.
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TXT = ROOT / "tools" / "lernmodule-en"
BASE = "https://berningai.com"
PAGES = {"oekoambulanz": "oekoambulanz/selbstlernmodul", "ki-schulung-szenario": "education/ki-schulung-szenario", "ki-sicher-nutzen": "education/ki-sicher-nutzen"}
# Eigennamen und Bezeichner im Code, die deutsch bleiben
OK = r"st\.zu|d\.zu|data-zu|\bzu:|,zu=|Öko-Ambulanz|Ländliche|rolle|kontext|aufgabe|grenze|format:|oeko-wbt|konzept|t-modul|#modul"
GERMAN = re.compile(r"[äöüßÄÖÜ„]|\b(und|oder|nicht|eine?[nrms]?|der|das|dem|den|Sie|Ihre?[nrms]?|ist|sind|wird|werden|mit|für|von|zur?|zum|Weiter|Zurück|Kapitel|Frage|Richtig|Beantwortet|Kopiert|Neu|Rot|Gelb|Kontakt|Startseite|Variante|Entscheidung)\b")

def pairs(name):
    out, de = [], None
    for z in (TXT / f"{name}.txt").read_text(encoding="utf-8").splitlines():
        if z.startswith("=> "):
            out.append((de, z[3:])); de = None
        elif z.strip() and not z.startswith("# "):
            if de is not None: sys.exit(f"{name}: Übersetzung fehlt für: {de}")
            de = z
    return out

def build(name, path):
    src = (ROOT / path / "index.html").read_text(encoding="utf-8")
    s = src
    # Sprachwahl und hreflang der deutschen Seite gegen die englische tauschen
    s = s.replace(f'<link rel="canonical" href="{BASE}/{path}/">', f'<link rel="canonical" href="{BASE}/{path}/en/">')
    s = s.replace(f'<meta property="og:url" content="{BASE}/{path}/">', f'<meta property="og:url" content="{BASE}/{path}/en/">')
    s = s.replace(f'<a href="/{path}/" lang="de" hreflang="de" aria-current="page">DE</a><a href="/{path}/en/" lang="en" hreflang="en">EN</a>',
                  f'<a href="/{path}/" lang="de" hreflang="de">DE</a><a href="/{path}/en/" lang="en" hreflang="en" aria-current="page">EN</a>')
    assert s.count(f"{BASE}/{path}/en/") >= 2 and 'hreflang="en" aria-current="page"' in s, path
    # erst Platzhalter, dann Text: so wird nichts doppelt übersetzt
    tab = sorted(pairs("gemeinsam") + pairs(name), key=lambda p: -len(p[0]))
    for i, (de, en) in enumerate(tab):
        if de not in s and (de, en) not in pairs("gemeinsam"): sys.exit(f"{name}: nicht gefunden: {de}")
        s = s.replace(de, f"\x00{i}\x01")
    rest = re.sub(r"<style>.*?</style>|<!--.*?-->|/\*.*?\*/|\x00\d+\x01", " ", s, flags=re.S)
    rest = re.sub(OK, " ", rest)
    rest = re.sub(r'(href|src|class|id|content|hreflang|lang)="[^"]*"', " ", rest)
    left = [rest[max(0, m.start() - 50):m.end() + 60].replace("\n", " ") for m in GERMAN.finditer(rest)]
    if left: sys.exit(f"{name}: noch deutsch ({len(left)}):\n  " + "\n  ".join(left[:25]))
    s = re.sub(r"\x00(\d+)\x01", lambda m: tab[int(m[1])][1], s)
    ziel = ROOT / path / "en" / "index.html"
    ziel.parent.mkdir(exist_ok=True)
    ziel.write_text(s, encoding="utf-8")
    print("geschrieben:", ziel.relative_to(ROOT))

for n, p in PAGES.items():
    build(n, p)
