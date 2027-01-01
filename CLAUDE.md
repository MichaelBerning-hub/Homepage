# Homepage (berningai.com, früher michaelberning.com)

## Zweck
Persönliche Website von Michael Berning: Profil, Lebenslauf, Berning Education, Berning AI (Workshops), Ratgeber, kleine Apps (Integrationskurs, RefKompass-Vorschau), Visitenkarte. Mehrsprachig: Deutsch (Wurzel), `en/`, `es/`.

## Live-Adressen
- **Eine Domain (seit Entwurf 14.12.2026):** https://berningai.com (auch www). Alle Seiten liegen dort, alle internen Links und canonical-Angaben zeigen auf berningai.com.
- michaelberning.com (auch www) leitet dauerhaft (301) auf denselben Pfad unter berningai.com. Logik in `worker.js` (`hostRedirect`). Die Domain bleibt in `wrangler.jsonc` eingetragen, damit die Weiterleitung greift.
- **Zwei Bereiche (seit 20.12.2026):** Berning AI (`/berning-ai/`) für KMU und Büroteams, Berning Education (`/education/`, früher „Lernwirksam“ unter `/lernwirksam/`) für Lehrkräfte, Schulen und Bildungsträger. `ROOT_TO_BAI` in `worker.js` ist false: `berningai.com/` zeigt `index.html` (bis 31.12.2026 eine Weiche mit zwei Türen, siehe Neuausrichtung). Bildungsangebote liegen unter `/education/angebote/` (früher `/berning-ai/lernwirksam/`). Alte Adressen leiten per 301 in `_redirects` weiter. Markenname: „Berning Education – KI & Didaktik“. „Lernwirksam“ bleibt nur als Name der Methode (Lernwirksam-Zyklus, Lernwirksam-Ansatz) und im Workshoptitel „Lernwirksam unterrichten mit KI“. Wortmarke: `education/assets/logo-berning-education-wortmarke.jpg`. Ältere PDFs zeigen noch den alten Namen. Das Video `education/assets/lernwirksam-promo.mp4` heißt nur noch als Datei so, der Inhalt ist seit 23.12.2026 das 40-Sekunden-Video zu Berning Education (3D-Stil). Das persönliche Profil liegt unter `profil/index.html` (`/profil/`). **Sprachen (seit 23.12.2026):** `/en/` und `/es/` sind die übersetzten Startseiten (Quelle `index.html`), die übersetzten Profile liegen unter `/en/profile/` und `/es/perfil/` (Quelle `profil/index.html`). Beides erzeugt `python3 tools/build_translations.py`, übersetzte Seiten nie von Hand ändern. Berning AI gibt es auch unter `/berning-ai/en/` und `/berning-ai/es/` (Quelle `berning-ai/index.html`, Texte `tools/berning-ai-texte.json`, erzeugt von `python3 tools/build_berning_ai.py`). Wer dort einen deutschen Text oder Preis ändert, muss den Eintrag in der JSON-Datei mit ändern, sonst bricht das Skript ab. Methode, Referenzen, Use-Case-Werkstatt, PDFs, Impressum und Datenschutz gibt es nur auf Deutsch.
- Subdomains (app., lernbegleiter., refmanager., karrierekompass.michaelberning.com) und die E-Mail kontakt@michaelberning.com bleiben unverändert.
- Sitemaps: `sitemap.xml` und `berning-ai/sitemap.xml`, beide mit berningai.com-Adressen

- **Videos (seit 23.12.2026, seit 30.12.2026 als 720p komprimiert):** pro Seite ein Video im Kopfbereich, gemeinsamer 3D-Stil (Würfel-Motiv, dunkel mit Orange). Startseite: `assets/video/imagevideo.mp4` (60 s, Thema: KI als Werkzeug für den Vorsprung, „Ich helfe Ihnen, KI richtig einzusetzen“). Berning AI: Intro-Schleife `berning-ai/assets/berning-ai-intro.mp4` (6 s, ohne Ton) und Firmenpilot-Video `berning-ai/assets/berning-ai-promo.mp4` (40 s, im Dialog `#video`, Thema: mit KI Arbeitsabläufe optimieren, Vorsprung im Arbeitsalltag). Berning Education: Thema „Lernen effektiver gestalten mit KI“ und der KI-Pilot für Bildungsträger (Video zeigt noch 7 Wochen; seit 24.12.2026 gilt der Kompaktpilot mit 4 Wochen, deshalb steht ein Hinweis unter dem Video, bis es neu gerendert ist). Ändern sich die Eckdaten des Piloten, müssen Video und Textfassung mit angepasst werden. Die Schwerpunkt-Clips (je 20 s) sind entfernt. Jedes Video hat Vorschaubild, `preload="none"`, Textfassung und den Hinweis „Mit Musik, auch ohne Ton verständlich. Animation und Musik mit KI-Unterstützung erstellt.“ Englische und spanische Fassungen mit übersetzter Schrift: `assets/video/imagevideo-en.mp4`/`-es.mp4` auf `/en/` und `/es/` (erzeugt von `tools/build_translations.py`), `education/assets/education-video-en.mp4`/`-es.mp4` auf `/education/en/` und `/education/es/`. `berning-ai/assets/berning-ai-promo-en.mp4`/`-es.mp4` auf `/berning-ai/en/` und `/berning-ai/es/`. Keine Preise in Videos. Quellen und Render-Skripte liegen außerhalb des Repos.

## Neuausrichtung (seit 31.12.2026)
Berning AI steht für KI-Prozessoptimierung bei kleinen und mittleren Unternehmen, Bildung ist das Unterscheidungsmerkmal. Leitsatz: „KI, die Arbeit einfacher macht.“ Überschrift der Startseite: „Weniger Routine. Mehr Zeit für das Wesentliche.“
- Seiten: `/` (keine Weiche mehr), `/ki-prozessoptimierung/` (mit KI-Potenzialcheck `#potenzialcheck`), `/ki-agenten-automatisierung/`, `/ki-schulungen-bildung/`, `/ueber-mich/` (für Kunden; `/profil/` bleibt das Bewerbungsprofil), `/kontakt/`. Gemeinsames CSS: `assets/css/start.css`, zusätzlich zu `site.css`. Kopf und Fuß stehen in jeder Datei, Änderungen am Menü also in allen sechs Dateien machen.
- Die fünf Unterseiten gibt es nur auf Deutsch. `/en/` und `/es/` werden aus `index.html` erzeugt, ihr Menü führt zu Abschnitten der Startseite, der Kontakt läuft dort per E-Mail.
- Formular Erstgespräch: `/kontakt/anfrage` (Worker, `KF_FIELDS`), gleicher Spam-Schutz und gleicher E-Mail-Weg wie das Firmenpilot-Formular.
- Startseite: direkt unter dem Einstieg zwei Türen (`#bereiche`): Berning AI (springt zu `#potenziale`) und Berning Education (`/education/`). Entscheidung Migo 31.12.2026, keine eigene Weiche davor.
- Menü der sechs Seiten führt auch zu Berning Education (seit 31.12.2026). Ab 1230 px zeigt es alle Punkte, darunter den Menü-Knopf (`start.css`).
- Offen für Anfragen: Erstgespräch (kostenlos) und Potenzialcheck (Pilotangebot für Unternehmen und Bildungsträger, auf der Startseite direkt unter dem Einstieg, 290 € pro Arbeitsablauf, online; Erstgespräch 30 Minuten, Antwort in drei Werktagen). Firmenpilot, Workshops und Quartalspakete bleiben „im Aufbau“.
- Keine Referenzen, Ersparnisse oder Agenten-Erfolge behaupten, solange nichts belegt ist.
- Das Imagevideo steht jetzt auf `/ueber-mich/`, auf `/en/` und `/es/` nicht mehr.

## Marke (seit 23.12.2026)
Frühere Markenzeile (noch im Imagevideo): „KI-Transformation für Bildung und Unternehmen“. Workshopsprachen: Deutsch, Englisch, Spanisch.

## Hosting
Cloudflare Worker `homepage` (`wrangler.jsonc`, `worker.js`). Der Worker liefert den ganzen Repo-Ordner als statische Dateien aus (`assets.directory = "."`).
- R2-Bucket `berning-ai-material` (Bindung `MATERIAL`): Workshop-Downloads, nur lesen
- Secret `MATERIAL_PASSWORD`: Passwortschutz für `/berning-ai/material` und `/berning-ai/downloads`
- R2-Bucket `berning-ai-trainer` (Bindung `TRAINER`) und Secret `TRAINER_PASSWORD`: getrennter Trainerbereich `/berning-ai/trainer/` nur für Michael (Konzepte, Lösungen). Das Workshop-Passwort öffnet ihn nicht. Ohne Secret bleibt der Bereich zu
- Anfrageformular `/berning-ai/anfrage`: Spam-Schutz per Honeypot, Zeitprüfung (verstecktes Feld `t` mit dem Aufrufzeitpunkt, den der Worker beim Ausliefern von `/berning-ai/` einsetzt; schneller als 4 s = verworfen, fehlt `t` = Hinweis „Seite neu laden“), Link-Grenze und Cloudflare Turnstile. Die Sprachfassungen senden das versteckte Feld `sprache` (de, en, es), danach richten sich die Rückmeldungen (`AF_TEXT` in `worker.js`). Turnstile greift erst, wenn die Secrets `TURNSTILE_SITEKEY` und `TURNSTILE_SECRET` gesetzt sind und beide wie echte Schlüssel aussehen (`0x4…`, sonst bleibt Turnstile aus; ein ungültiger geheimer Schlüssel sperrt das Formular nicht, sondern wird nur protokolliert) (als Secret, nicht als Klartext-Variable, sonst löscht der nächste Deploy sie)
- `netlify.toml` stammt aus der Netlify-Zeit und wird nicht mehr genutzt
- **Berning AI wieder online (seit 13.12.2026, vom 12. bis 13.12.2026 pausiert):** Schalter `BAI_OFFLINE` in `worker.js`. `true` zeigt unter `/berning-ai/` eine Pausenseite und blendet Links auf den Zweig auf allen Seiten aus (Startseiten-Karten `#berning-ai`, `#projekt-berning-ai` und Elemente mit Klasse `bai-only` fallen weg). Referenzen, Material- und Trainerbereich bleiben erreichbar. Erneut pausieren: `true` setzen, nichts sonst nötig
- **Berning AI noch nicht buchbar (seit 24.12.2026):** Hinweise mit Klasse `aufbau` auf `/berning-ai/`, Schild `.stand` auf `/ki-schulungen-bildung/`, Preise als „geplant“, Anfrageformular in `<div hidden>` (Kommentar IM AUFBAU). Wieder buchbar machen: diese Änderung zurücknehmen, danach beide Übersetzungsskripte ausführen. Berning Education ist davon nicht betroffen

## Befehle
| Befehl | Zweck |
|---|---|
| `npx wrangler dev` | lokal testen |
| `npx wrangler deploy` | veröffentlichen |
| `node fetch-fonts.mjs` | Schriften neu laden |
| `python3 tools/build_translations.py` | Startseiten `en/`, `es/` und Profile `en/profile/`, `es/perfil/` erzeugen |
| `python3 tools/build_berning_ai.py` | Berning AI auf Englisch und Spanisch erzeugen |
| `python3 tools/build_lernmodule_en.py` | drei Lernmodule auf Englisch erzeugen (`…/en/`, Texte in `tools/lernmodule-en/`) |
| `python3 tools/build_cv.py` | Lebensläufe (PDF) auf Deutsch, Englisch und Spanisch aus einer Quelle erzeugen |
| `python3 tools/build_ratgeber.py` | Ratgeber-Seiten aus Markdown bauen |

## Regeln
- **Alles im Repo ist öffentlich**, außer was in `.assetsignore` steht. Neue interne Dateien (Notizen, Skripte, Konfiguration) dort eintragen.
- Keine Passwörter oder Schlüssel ins Repo; Secrets mit `npx wrangler secret put`.
- Impressum (`impressum.html`) und Datenschutz (`datenschutz.html`) bei neuen Diensten prüfen.
- Weiterleitungen in `_redirects`, Sicherheitsheader in `_headers`.
- Texte auf Deutsch; Übersetzungen nach Änderungen neu erzeugen.
- **Skills ansprechen:** Vor einer Aufgabe darauf hinweisen, wenn ein verfügbarer Skill helfen kann (z. B. `humanizer` für Texte, `website-launch-check` vor dem Veröffentlichen, `frontend-design`/`impeccable` für Gestaltung, `pdf`/`pptx`/`docx` für Dokumente), und Michael entscheiden lassen, ob er genutzt wird.

## Persönlicher Stil (seit 01.01.2027)
Die Startseite (DE/EN/ES) und die fünf Unterseiten nutzen zusätzlich `assets/css/home.css` (`<main class="home">`): freigestelltes Porträt, zweifarbige Überschriften (`<span class="z">` = grauer Teil), Themenauswahl ohne JavaScript, Zeitleiste, Arbeitsproben, Fragen, Fuß mit Spalten. Der Fuß steht in jeder Datei. Ändert sich ein Text der deutschen Startseite, den Eintrag in `tools/build_translations.py` mit ändern und das Skript ausführen. Der Würfel aus dem Logo gehört groß in jeden Einstieg (Wunsch Migo, 01.01.2027): `assets/img/wuerfel.svg`, eingebunden über `home.css`.

**Angleichung der älteren Seiten (seit 01.01.2027):** `site.css` setzt Überschriften nicht mehr in Großbuchstaben (gilt für alle Seiten mit `site.css`), `.z` in h1/h2 = grauer Teil, Klasse `.wuerfel` für den Würfel. Den Würfel tragen auch `/education/` (DE/EN/ES, statt des alten Lernwirksam-Logos) und `/berning-ai/` (vor „Berning AI“). Das Profil hat eigene Regeln im `<style>`-Block, dort ebenfalls ohne Großbuchstaben.

**KI-Selbstcheck (seit 01.01.2027):** `/ki-check/`, nur Deutsch. Sechs Fragen, Auswertung per JavaScript im Browser, es wird nichts gespeichert oder verschickt (Entscheidung Migo 01.01.2027: Selbstcheck ohne Absenden). Verlinkt vom Potenzialcheck auf der Startseite (EN/ES mit Hinweis „auf Deutsch“) und auf `/ki-prozessoptimierung/`. Keine Ersparnis versprechen, das Ergebnis bleibt eine grobe Einschätzung.

**Fuß mit Spalten überall (seit 01.01.2027):** `/education/` (DE/EN/ES), `/berning-ai/` (+ EN/ES über `tools/berning-ai-texte.json`) und `/profil/` (+ EN/ES über einen RAW-Eintrag in `tools/build_translations.py`) tragen denselben Fuß wie die sechs neuen Seiten (`<footer class="mb-footer fuss">`, CSS `assets/css/fuss.css`). Auf Firmenpilot und Profil steht zusätzlich „Interner Bereich“. Logo dort: „Berning Education“/„Berning AI“ groß, „Michael Berning“ klein. Der Selbstcheck ist auch unter „Womit kann ich helfen?“ und an der KI-Pilot-Karte von `/education/` verlinkt.
