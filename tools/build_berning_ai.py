#!/usr/bin/env python3
"""Erzeugt berning-ai/en/index.html und berning-ai/es/index.html aus berning-ai/index.html.

Die deutsche Seite ist die Quelle. Nach jeder Änderung an berning-ai/index.html:
    python3 tools/build_berning_ai.py
Die Übersetzungen stehen in tools/berning-ai-texte.json: je Textbaustein (Inhalt eines Absatzes,
einer Überschrift usw., samt Links) der deutsche Wortlaut -> [Spanisch, Englisch].
Fehlt ein Baustein, bricht das Skript ab und nennt ihn.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "berning-ai" / "index.html").read_text(encoding="utf-8")
DATA = json.loads((ROOT / "tools" / "berning-ai-texte.json").read_text(encoding="utf-8"))
URL = "https://berningai.com/berning-ai/"
TAGS = "header|main|div|p|h[1-6]|ul|ol|li|figure|figcaption|blockquote|details|summary|form|fieldset|legend|dialog|footer|nav|section|video|source|img|button|input|textarea|label|body|html"
SPLIT = re.compile(rf"(<!--.*?-->|<script.*?</script>|<svg.*?</svg>|</?(?:{TAGS})\b[^>]*>)", re.S)

DESC = "Firmenpilot von Berning AI: In zwei Stunden erprobt Ihr Büro-, Verwaltungs- oder kaufmännisches Team KI an einer wiederkehrenden Aufgabe, entwickelt eine Vorlage mit Prüfhinweisen und zieht nach vier Wochen Bilanz. Auf Anfrage, online oder in Lingen (Ems) und Umgebung."

# Feste Ersetzungen: (Deutsch, Spanisch, Englisch). {l} = Sprachkürzel
RAW = [
    ('<html lang="de">', '<html lang="{l}">'),
    (f'<link rel="canonical" href="{URL}">', f'<link rel="canonical" href="{URL}{{l}}/">'),
    (f'<meta property="og:url" content="{URL}">', f'<meta property="og:url" content="{URL}{{l}}/">'),
    ('content="de_DE"', 'content="es_ES"', 'content="en_GB"'),
    ('<title>KI-Pilotworkshop für Teams in kleinen und mittleren Unternehmen | Berning AI</title>',
     '<title>Taller piloto de IA para equipos de pequeñas y medianas empresas | Berning AI</title>',
     '<title>AI pilot workshop for teams in small and medium-sized companies | Berning AI</title>'),
    (DESC,
     'Piloto para empresas de Berning AI: en dos horas, su equipo de oficina, administración o gestión comercial prueba la IA con una tarea recurrente, desarrolla una plantilla con indicaciones de revisión y hace balance a las cuatro semanas. Bajo petición, online o en Lingen (Ems) y alrededores.',
     'Company pilot by Berning AI: in two hours, your office, administrative or commercial team tries out AI on a recurring task, develops a template with checking instructions and takes stock after four weeks. On request, online or in and around Lingen (Ems), Germany.'),
    ('content="KI für eine konkrete Aufgabe in Ihrem Team | Berning AI"', 'content="IA para una tarea concreta de su equipo | Berning AI"', 'content="AI for one specific task in your team | Berning AI"'),
    ('/assets/berning-ai-og.jpg', '/assets/berning-ai-og-{l}.jpg'),
    (f'"url":"{URL}"', f'"url":"{URL}{{l}}/"'),
    ('KI-Pilotworkshops und Begleitung für Teams in kleinen und mittleren Unternehmen.', 'Talleres piloto de IA y acompañamiento para equipos de pequeñas y medianas empresas.', 'AI pilot workshops and support for teams in small and medium-sized companies.'),
    ('https://berningai.com/profil/', 'https://berningai.com/es/perfil/', 'https://berningai.com/en/profile/'),
    ('"Osnabrück","Deutschland"]', '"Osnabrück","Alemania"]', '"Osnabrück","Germany"]'),
    ('<a href="/berning-ai/" lang="de" hreflang="de" aria-current="page">DE</a><a href="/berning-ai/en/" lang="en" hreflang="en">EN</a><a href="/berning-ai/es/" lang="es" hreflang="es">ES</a>',
     '<a href="/berning-ai/#DE" lang="de" hreflang="de">DE</a><a href="/berning-ai/en/" lang="en" hreflang="en">EN</a><a href="/berning-ai/es/" lang="es" hreflang="es" aria-current="page">ES</a>',
     '<a href="/berning-ai/#DE" lang="de" hreflang="de">DE</a><a href="/berning-ai/en/" lang="en" hreflang="en" aria-current="page">EN</a><a href="/berning-ai/es/" lang="es" hreflang="es">ES</a>'),
    ('aria-label="Sprache"', 'aria-label="Idioma"', 'aria-label="Language"'),
    ('href="https://berningai.com/"', 'href="/{l}/"'),
    ('href="/berning-ai/"', 'href="/berning-ai/{l}/"'),
    ('/berning-ai/#DE', '/berning-ai/'),
    ('href="/profil/"', 'href="/es/perfil/"', 'href="/en/profile/"'),
    ('href="/education/"', 'href="/education/{l}/"'),
    ('href="/quellen/"', 'href="/quellen/{l}/"'),
    ('https://berningai.com/education/#arbeitsproben', 'https://berningai.com/education/{l}/#arbeitsproben'),
    ('https://berningai.com/education/#formate-bildung', 'https://berningai.com/education/{l}/#angebote'),
    ('subject=Anfrage%20Impulsvortrag%20KI%20im%20B%C3%BCro', 'subject=Solicitud%3A%20charla%20IA%20en%20la%20oficina', 'subject=Enquiry%3A%20keynote%20talk%20AI%20in%20the%20office'),
    ('subject=Anfrage%20KI-Quartalspaket%20oder%20Workshop%20Berning%20AI', 'subject=Solicitud%3A%20paquete%20trimestral%20o%20taller%20Berning%20AI', 'subject=Enquiry%3A%20quarterly%20package%20or%20workshop%20Berning%20AI'),
    ('subject=Frage%20zu%20Berning%20AI', 'subject=Pregunta%20sobre%20Berning%20AI', 'subject=Question%20about%20Berning%20AI'),
    ('/assets/berning-ai-promo-poster.jpg', '/assets/berning-ai-promo-{l}-poster.jpg'),
    ('/assets/berning-ai-promo.mp4', '/assets/berning-ai-promo-{l}.mp4'),
    ('name="sprache" value="de"', 'name="sprache" value="{l}"'),
    ('data-language="de"', 'data-language="{l}"'),
    ('"Animation abspielen":"Animation anhalten"', '"Reproducir la animación":"Pausar la animación"', '"Play animation":"Pause animation"'),
    ('Vielen Dank, Ihre Anfrage ist angekommen. Ich melde mich innerhalb von zwei Werktagen.', 'Muchas gracias, su solicitud ha llegado. Le respondo en un plazo de dos días laborables.', 'Thank you, your enquiry has arrived. I will get back to you within two working days.'),
    ('Bitte füllen Sie alle Pflichtfelder aus und prüfen Sie die E-Mail-Adresse.', 'Rellene todos los campos obligatorios y compruebe la dirección de correo electrónico.', 'Please fill in all required fields and check the email address.'),
    ('Wird gesendet …', 'Enviando…', 'Sending …'),
    ('Das hat leider nicht geklappt. Bitte schreiben Sie mir an kontakt@michaelberning.com.', 'Lamentablemente no ha funcionado. Escríbame a kontakt@michaelberning.com.', 'Unfortunately, that did not work. Please write to me at kontakt@michaelberning.com.'),
]


def build(idx: int, lang: str) -> None:
    head, body = SRC.split("<body", 1)
    used, missing = set(), []

    def attr(m):
        table = DATA["attribute"]
        if m.group(2) in table:
            used.add(m.group(2))
            return f'{m.group(1)}="{table[m.group(2)][idx]}"'
        return m.group(0)

    parts = SPLIT.split("<body" + body)
    for i, part in enumerate(parts):
        if i % 2:  # Tag, Skript, SVG oder Kommentar
            if part.startswith("<!--"):
                parts[i] = ""  # interne Notizen nur in der Quelle
            elif not part.startswith("<script"):
                parts[i] = re.sub(r'\b(alt|aria-label|placeholder|title)="([^"]+)"', attr, part)
            continue
        part = parts[i] = re.sub(r'\b(alt|aria-label|title)="([^"]+)"', attr, part) if "mb-logo" in part else part
        key = part.strip()
        if "hreflang=" in key:  # Sprachauswahl, siehe RAW
            continue
        if not re.search("[A-Za-z]{2}", re.sub("<[^>]*>", "", key)):
            continue
        if key in DATA["text"]:
            used.add(key)
            parts[i] = part.replace(key, DATA["text"][key][idx])
        else:
            missing.append(key)
    unused = [k for t in DATA.values() for k in t if k not in used]
    if missing or unused:
        raise SystemExit(f"[{lang}] ohne Übersetzung: {missing}\n[{lang}] nicht mehr verwendet: {unused}")
    out = head + "".join(parts)
    for row in RAW:
        if row[0] not in out:
            raise SystemExit(f"[{lang}] nicht gefunden: {row[0][:90]!r}")
        out = out.replace(row[0], (row[1] if len(row) == 2 else row[1 + idx]).replace("{l}", lang))
    path = ROOT / "berning-ai" / lang / "index.html"
    path.parent.mkdir(exist_ok=True)
    path.write_text(out, encoding="utf-8")
    print("geschrieben:", path.relative_to(ROOT))


if __name__ == "__main__":
    build(0, "es")
    build(1, "en")
