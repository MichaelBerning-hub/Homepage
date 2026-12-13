# Homepage (michaelberning.com, berningai.com)

## Zweck
Persönliche Website von Michael Berning: Profil, Lebenslauf, Lernwirksam, Berning AI (Workshops), Ratgeber, kleine Apps (Integrationskurs, RefKompass-Vorschau), Visitenkarte. Mehrsprachig: Deutsch (Wurzel), `en/`, `es/`.

## Live-Adressen
- https://michaelberning.com (auch www): Michael als Person (Startseite, Lebenslauf, Lernwirksam, Ratgeber, Apps). canonical aller Seiten außerhalb von `/berning-ai/`
- https://berningai.com (auch www): Berning AI. `berningai.com/` führt auf `/berning-ai/` (302), `michaelberning.com/berning-ai/…` auf berningai.com (302). Logik in `worker.js` (`hostRedirect`)
- Profilseiten bleiben auch unter berningai.com erreichbar (keine Rückleitung, weil Browser die frühere 301 michaelberning.com → berningai.com gespeichert haben; sonst Schleifen)
- Links von Berning AI zur Startseite und zwischen den Bereichen absolut setzen (`https://michaelberning.com/`, `https://berningai.com/berning-ai/`)
- Sitemaps: `sitemap.xml` (michaelberning.com) und `berning-ai/sitemap.xml` (berningai.com)

## Hosting
Cloudflare Worker `homepage` (`wrangler.jsonc`, `worker.js`). Der Worker liefert den ganzen Repo-Ordner als statische Dateien aus (`assets.directory = "."`).
- R2-Bucket `berning-ai-material` (Bindung `MATERIAL`): Workshop-Downloads, nur lesen
- Secret `MATERIAL_PASSWORD`: Passwortschutz für `/berning-ai/material` und `/berning-ai/downloads`
- R2-Bucket `berning-ai-trainer` (Bindung `TRAINER`) und Secret `TRAINER_PASSWORD`: getrennter Trainerbereich `/berning-ai/trainer/` nur für Michael (Konzepte, Lösungen). Das Workshop-Passwort öffnet ihn nicht. Ohne Secret bleibt der Bereich zu
- `netlify.toml` stammt aus der Netlify-Zeit und wird nicht mehr genutzt
- **Berning AI wieder online (seit 13.12.2026, vom 12. bis 13.12.2026 pausiert):** Schalter `BAI_OFFLINE` in `worker.js`. `true` zeigt unter `/berning-ai/` eine Pausenseite und blendet Links auf den Zweig auf allen Seiten aus (Startseiten-Karten `#berning-ai`, `#projekt-berning-ai` und Elemente mit Klasse `bai-only` fallen weg). Referenzen, Material- und Trainerbereich bleiben erreichbar. Erneut pausieren: `true` setzen, nichts sonst nötig

## Befehle
| Befehl | Zweck |
|---|---|
| `npx wrangler dev` | lokal testen |
| `npx wrangler deploy` | veröffentlichen |
| `node fetch-fonts.mjs` | Schriften neu laden |
| `python3 tools/build_translations.py` | Übersetzungen `en/`, `es/` erzeugen |
| `python3 tools/build_ratgeber.py` | Ratgeber-Seiten aus Markdown bauen |

## Regeln
- **Alles im Repo ist öffentlich**, außer was in `.assetsignore` steht. Neue interne Dateien (Notizen, Skripte, Konfiguration) dort eintragen.
- Keine Passwörter oder Schlüssel ins Repo; Secrets mit `npx wrangler secret put`.
- Impressum (`impressum.html`) und Datenschutz (`datenschutz.html`) bei neuen Diensten prüfen.
- Weiterleitungen in `_redirects`, Sicherheitsheader in `_headers`.
- Texte auf Deutsch; Übersetzungen nach Änderungen neu erzeugen.
- **Skills ansprechen:** Vor einer Aufgabe darauf hinweisen, wenn ein verfügbarer Skill helfen kann (z. B. `humanizer` für Texte, `website-launch-check` vor dem Veröffentlichen, `frontend-design`/`impeccable` für Gestaltung, `pdf`/`pptx`/`docx` für Dokumente), und Michael entscheiden lassen, ob er genutzt wird.
