#!/usr/bin/env python3
"""Erzeugt die Startseiten en/, es/ aus index.html und die Profile en/profile/, es/perfil/ aus profil/index.html.

Die deutschen Seiten sind die Quelle. Nach jeder Änderung an index.html oder profil/index.html:
    python3 tools/build_translations.py
Übersetzt werden ganze Textknoten (Text zwischen zwei Tags) und Attribute.
Bleibt danach ein deutscher Textknoten übrig, bricht das Skript ab und nennt
ihn; dann die Tabelle TEXT unten ergänzen.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "profil" / "index.html").read_text(encoding="utf-8")
BASE = "https://berningai.com"

# Feste Ersetzungen im Quelltext: (Deutsch, Spanisch, Englisch)
RAW = [
    ('<html lang="de">', '<html lang="es">', '<html lang="en">'),
    ('<div class="lang" aria-label="Sprache"><a href="./" aria-current="true">DE</a><a href="/es/perfil/" lang="es" hreflang="es">ES</a><a href="/en/profile/" lang="en" hreflang="en">EN</a></div>',
     '<div class="lang" aria-label="Idioma"><a href="https://berningai.com/profil/" lang="de" hreflang="de">DE</a><a href="./" aria-current="true">ES</a><a href="/en/profile/" lang="en" hreflang="en">EN</a></div>',
     '<div class="lang" aria-label="Language"><a href="https://berningai.com/profil/" lang="de" hreflang="de">DE</a><a href="/es/perfil/" lang="es" hreflang="es">ES</a><a href="./" aria-current="true">EN</a></div>'),
    (f'<link rel="canonical" href="{BASE}/profil/">', f'<link rel="canonical" href="{BASE}/es/perfil/">', f'<link rel="canonical" href="{BASE}/en/profile/">'),
    (f'<meta property="og:url" content="{BASE}/profil/">', f'<meta property="og:url" content="{BASE}/es/perfil/">', f'<meta property="og:url" content="{BASE}/en/profile/">'),
    ('<meta property="og:locale" content="de_DE">', '<meta property="og:locale" content="es_ES">', '<meta property="og:locale" content="en_GB">'),
    ('href="/"', 'href="/es/"', 'href="/en/"'),
    ('href="https://berningai.com/berning-ai/"', 'href="https://berningai.com/berning-ai/es/"', 'href="https://berningai.com/berning-ai/en/"'),
    ('href="/quellen/"', 'href="/quellen/es/"', 'href="/quellen/en/"'),
    ('href="/education/ki-sicher-nutzen/"', 'href="/education/ki-sicher-nutzen/"', 'href="/education/ki-sicher-nutzen/en/"'),
    ('href="/education/"', 'href="/education/es/"', 'href="/education/en/"'),
    ('href="/education/#arbeitsproben"', 'href="/education/es/#arbeitsproben"', 'href="/education/en/#arbeitsproben"'),
    ('/lebenslauf_michael_berning.pdf?v=20261226b', '/curriculum_michael_berning_es.pdf?v=20261226b', '/cv_michael_berning_en.pdf?v=20261226b'),
    ('Michael Berning: KI-Trainer und Learning Designer für Bildung und Weiterbildung. Digitale Lernangebote, KI-Workshops und Bildungsprojekte. Lingen (Ems), remote und hybrid.',
     'Michael Berning: formador en IA y learning designer para la educación y la formación continua. Ofertas de aprendizaje digitales, talleres de IA y proyectos educativos. Lingen (Ems), remoto e híbrido.',
     'Michael Berning: AI trainer and learning designer for education and further training. Digital learning, AI workshops and education projects. Lingen (Ems), remote and hybrid.'),
    ('Michael Berning – KI-Trainer &amp; Learning Designer für Bildung und Weiterbildung',
     'Michael Berning – Formador en IA y learning designer para la educación y la formación continua',
     'Michael Berning – AI Trainer &amp; Learning Designer for Education and Further Training'),
    ('Lernangebote digital und mit KI gestalten, Bildungsprojekte koordinieren, KI-Workshops konzipieren.',
     'Diseñar ofertas de aprendizaje digitales y con IA, coordinar proyectos educativos, diseñar talleres de IA.',
     'Digital and AI-supported learning design, education project coordination, AI workshop design.'),
]

# Ganze Textknoten und Attributwerte: Deutsch -> (Spanisch, Englisch)
TEXT = {
    'Eigenes Angebot · Konzept · 2026': ('Oferta propia · concepto · 2026', 'Own offer · concept · 2026'),
    'Fortbildungen, KI-Begleitung und ein KI-Pilot für Schulen und Bildungsträger, dazu kostenlose Materialien für Lehrende und Lernende. Jedes Angebot endet mit einem Einzelcheck ohne KI.': ('Formación docente, acompañamiento en IA y un piloto de IA para escuelas y entidades de formación, además de materiales gratuitos para docentes y estudiantes. Cada oferta termina con una comprobación individual sin IA.', 'Teacher training, AI support and an AI pilot for schools and education providers, plus free materials for teachers and learners. Every offer ends with an individual check without AI.'),
    'Konzept, Fortbildungsabläufe, Materialien, Website in drei Sprachen': ('Concepto, secuencias de formación, materiales, web en tres idiomas', 'Concept, training sequences, materials, website in three languages'),
    'Materialien': ('Materiales (en alemán)', 'Materials (in German)'),
    'KI-Pilot für Bildungsträger': ('Piloto de IA para entidades de formación (en alemán)', 'AI pilot for education providers (in German)'),
    'Mein Masterzeugnis und mein Arbeitszeugnis der Ländlichen Erwachsenenbildung (LEB) sende ich Ihnen gern auf Anfrage.': ('Si lo desea, le envío mi certificado de máster y mi certificado de trabajo de la LEB, una entidad de educación de adultos en Baja Sajonia.', 'I am happy to send my Master’s certificate and my employer’s reference from LEB, an adult education provider in Lower Saxony, on request.'),
    '„Ob KI beim Lernen hilft, zeigt sich erst, wenn man es ohne sie kann.“': ('«Si la IA ayuda a aprender solo se ve cuando uno sabe hacerlo sin ella.»', '“Whether AI helps you learn only shows once you can do it without it.”'),
    'Porträt Michael Berning': ('Retrato de Michael Berning', 'Portrait of Michael Berning'),
    'Ich suche eine Stelle, in der ich Teams, Lehrende und Ausbildende dabei begleite, KI sinnvoll einzusetzen: um Abläufe zu verbessern, Ergebnisse selbst zu prüfen und sich einen Wettbewerbsvorteil zu erarbeiten. Mich treibt die Frage an, wie KI Menschen stärkt, statt ihnen das eigene Denken abzunehmen.': ('Busco un puesto en el que acompañe a equipos, docentes y formadores en el uso sensato de la IA: para mejorar procesos, revisar ellos mismos los resultados y ganar una ventaja competitiva. Me mueve la pregunta de cómo la IA puede fortalecer a las personas en lugar de quitarles el propio pensamiento.', 'I am looking for a role in which I help teams, teachers and trainers use AI sensibly: to improve workflows, check results themselves and build a competitive edge. What drives me is the question of how AI can strengthen people instead of doing their thinking for them.'),
    'Zum Inhalt springen': ('Ir al contenido', 'Skip to content'),
    'Verfügbar ab Januar 2027, Vollzeit oder Teilzeit': ('Disponible desde enero de 2027, a jornada completa o parcial', 'Available from January 2027, full-time or part-time'),
    '· Lingen (Ems), remote &amp; hybrid': ('· Lingen (Ems), remoto e híbrido', '· Lingen (Ems), remote &amp; hybrid'),
    'Digitales Lernen · KI · Bildung': ('Aprendizaje digital · IA · Educación', 'Digital Learning · AI · Education'),
    'Über mich': ('Sobre mí', 'About me'),
    'Schwerpunkte': ('Áreas', 'Focus areas'),
    'Projekte': ('Proyectos', 'Projects'),
    'Lebenslauf': ('CV', 'CV'),
    'Kontakt': ('Contacto', 'Contact'),
    'KI-Trainer &amp; Learning Designer für Bildung und Weiterbildung': ('Formador en IA y learning designer para la educación y la formación continua', 'AI Trainer &amp; Learning Designer for Education and Further Training'),
    'Lernen gestalten.': ('Diseñar el aprendizaje.', 'Designing learning.'),
    'Mit': ('Con', 'With'),
    'KI': ('IA', 'AI'),
    'Für Menschen.': ('Para personas.', 'For people.'),
    'Ich helfe Teams und Lehrkräften, KI so zu nutzen, dass sie mehr lernen statt weniger.': ('Ayudo a equipos y docentes a usar la IA de forma que aprendan más, no menos.', 'I help teams and teachers use AI so that they learn more, not less.'),
    'Ich entwickle': ('Desarrollo', 'I develop'),
    'digitale Lernangebote': ('ofertas de aprendizaje digitales', 'digital learning'),
    ', koordiniere': (', coordino', ', coordinate'),
    'Bildungsprojekte': ('proyectos educativos', 'education projects'),
    'und konzipiere': ('y diseño', 'and design'),
    'KI-Workshops': ('talleres de IA', 'AI workshops'),
    '– mit Erfahrung aus Schule, Hochschule und Erwachsenenbildung.': ('– con experiencia en la escuela, la universidad y la educación de adultos.', '– drawing on experience in schools, higher education and adult education.'),
    'KI-Lernmodul ausprobieren': ('Probar el módulo de IA (en alemán)', 'Try the AI learning module'),
    'Projekte ansehen': ('Ver proyectos', 'View projects'),
    '&amp; Lern-Apps': ('y apps de aprendizaje', '&amp; learning apps'),
    'DaF · DaZ': ('ALE · ASL', 'GFL · GSL'),
    'Redaktion': ('Redacción', 'Editing'),
    'Schulmaterial': ('material escolar', 'school material'),
    'Workshops': ('Talleres', 'Workshops'),
    'Ich bin Master of Education in Biologie und Spanisch und arbeite seit 2016 in der Bildung: an Schulen, in der Biologiedidaktik an den Universitäten Halle und Bremen und in der Erwachsenenbildung. Den IHK-Lehrgang KI-Manager habe ich im November 2026 bei der IHK-Akademie Koblenz besucht, der Abschluss ist für Januar 2027 geplant.':
        ('Tengo un Master of Education en Biología y Español y trabajo en educación desde 2016: en escuelas, en didáctica de la biología en las universidades de Halle y Bremen y en la educación de adultos. En noviembre de 2026 asistí al curso IHK de AI Manager en la IHK-Akademie Koblenz; la finalización está prevista para enero de 2027.',
         'I hold a Master of Education in Biology and Spanish and have worked in education since 2016: in schools, in biology education at the universities of Halle and Bremen, and in adult education. I attended the IHK course AI Manager at IHK-Akademie Koblenz in November 2026; completion is planned for January 2027.'),
    'KI nutze ich jeden Tag. Mit ChatGPT, Claude und Claude Code entwickle ich Lernmaterial und eigene Lern-Apps.':
        ('Uso la IA a diario. Con ChatGPT, Claude y Claude Code desarrollo material didáctico y mis propias apps de aprendizaje.',
         'I use AI every day. With ChatGPT, Claude and Claude Code I develop learning material and my own learning apps.'),
    'Auf einen Blick': ('De un vistazo', 'At a glance'),
    'Zielrollen': ('Puestos objetivo', 'Target roles'),
    'Schwerpunkt:': ('Enfoque:', 'Focus:'),
    'KI-Training &amp; Learning Design für Bildung und Weiterbildung ·': ('formación en IA y learning design para la educación y la formación continua ·', 'AI training &amp; learning design for education and further training ·'),
    'auch:': ('también:', 'also:'),
    'Digitales Bildungsmanagement, Bildungsprojektkoordination': ('gestión educativa digital, coordinación de proyectos educativos', 'digital education management, education project coordination'),
    'Verfügbarkeit': ('Disponibilidad', 'Availability'),
    'Vollzeit oder Teilzeit, ab Januar 2027': ('Jornada completa o parcial, desde enero de 2027', 'Full-time or part-time, from January 2027'),
    'Arbeitsort': ('Lugar de trabajo', 'Location'),
    'Lingen (Ems) und Umgebung, remote deutschlandweit, hybrid oder an anderen Orten nach Absprache':
        ('Lingen (Ems) y alrededores, remoto en toda Alemania, híbrido u otros lugares previo acuerdo',
         'Lingen (Ems) and surrounding area, remote across Germany, hybrid or other locations by arrangement'),
    'Abschlüsse': ('Titulaciones', 'Qualifications'),
    'M.Ed. Biologie &amp; Spanisch · BAMF-zugelassener Dozent DaF/DaZ · IHK-Lehrgang KI-Manager (Abschluss geplant für Januar 2027)':
        ('M.Ed. Biología y Español · Profesor de alemán acreditado por la BAMF · Curso IHK de AI Manager (finalización prevista para enero de 2027)',
         'M.Ed. Biology &amp; Spanish · BAMF-approved teacher of German as a second language · IHK course AI Manager (completion planned for January 2027)'),
    'Sprachen': ('Idiomas', 'Languages'),
    'Deutsch (Muttersprache), Spanisch C1, Englisch B2/C1': ('Alemán (lengua materna), español C1, inglés B2/C1', 'German (native), Spanish C1, English B2/C1'),
    'Lebenslauf (PDF)': ('CV (PDF)', 'CV (PDF)'),
    'Kontakt aufnehmen': ('Contactar', 'Get in touch'),
    'Bildung trifft KI': ('Educación e IA', 'Education meets AI'),
    'KI ist Werkzeug, kein Ersatz.': ('La IA es una herramienta, no un sustituto.', 'AI is a tool, not a replacement.'),
    'Jeder KI-Inhalt wird fachlich und didaktisch geprüft, bevor Lernende ihn sehen.':
        ('Todo contenido generado con IA se revisa en lo técnico y lo didáctico antes de que lo vean los alumnos.',
         'Every piece of AI content is checked for subject accuracy and teaching quality before learners see it.'),
    'KI-Training &amp; Workshops': ('Formación y talleres de IA', 'AI Training &amp; Workshops'),
    'KI-Kompetenz für Teams in Unternehmen und Bildungseinrichtungen: erst absichern, dann einsetzen – Kompetenz statt bloßer Teilnahme. Nebenberuflich als Berning AI (im Aufbau), vereinbar mit einer Festanstellung.':
        ('Competencia en IA para equipos de empresas e instituciones educativas: primero asegurar, después aplicar; competencia en lugar de mera asistencia. Como actividad secundaria bajo el nombre Berning AI (en construcción), compatible con un puesto fijo.',
         'AI competence for teams in companies and education providers: secure first, then use – competence rather than mere attendance. As a side business, Berning AI (in development), compatible with a permanent position.'),
    'KI-Kompetenz': ('Competencia en IA', 'AI competence'),
    'Learning Design &amp; digitale Lernangebote': ('Learning design y aprendizaje digital', 'Learning Design &amp; Digital Learning'),
    'Lernmodule, Lern-Apps und Unterrichtsmaterial – vom Lernproblem aus gedacht, KI-gestützt erstellt und fachlich geprüft.':
        ('Módulos, apps de aprendizaje y material didáctico: pensados desde el problema de aprendizaje, creados con apoyo de IA y revisados.',
         'Learning modules, learning apps and teaching material – designed from the learning problem, built with AI support and checked.'),
    'Meine Learnings': ('Mis aprendizajes', 'My learnings'),
    'Referenzen': ('Referencias', 'References'),
    'Home': ('Inicio', 'Home'),
    'Zertifikate und Abschlüsse': ('Certificados y titulaciones', 'Certificates and qualifications'),
    'Welche Weiterbildungen und Abschlüsse hinter meiner Arbeit stehen.': ('La formación continua y las titulaciones que respaldan mi trabajo.', 'The training and qualifications behind my work.'),
    'KI &amp; digitale Bildung': ('IA y educación digital', 'AI &amp; digital education'),
    'Zertifikatslehrgang KI-Manager/-in (IHK-Akademie Koblenz), Abschluss geplant für Januar 2027 · AI Foundations, OpenAI Academy': ('Curso certificado IHK de AI Manager (IHK-Akademie Koblenz), finalización prevista para enero de 2027 · AI Foundations, OpenAI Academy', 'IHK certificate course AI Manager (IHK-Akademie Koblenz), completion planned for January 2027 · AI Foundations, OpenAI Academy'),
    'Erwachsenenbildung &amp; Pädagogik': ('Educación de adultos y pedagogía', 'Adult education &amp; pedagogy'),
    'Zugelassene Lehrkraft für Integrationskurse (BAMF) · Ausbildung zum Mediator (2014)': ('Profesor acreditado para cursos de integración (BAMF) · Formación como mediador (2014)', 'Approved teacher for integration courses (BAMF) · Mediator training (2014)'),
    'Studium': ('Estudios', 'Studies'),
    'Master of Education (2015) und Bachelor of Arts (2013) in Biologie und Spanisch, Universität Osnabrück': ('Master of Education (2015) y Bachelor of Arts (2013) en Biología y Español, Universidad de Osnabrück', 'Master of Education (2015) and Bachelor of Arts (2013) in Biology and Spanish, Osnabrück University'),
    'Alle Referenzen': ('Todas las referencias', 'All references'),
    'Bildungsmanagement &amp; DaF/DaZ': ('Gestión educativa y alemán como lengua extranjera', 'Education Management &amp; German as a Second Language'),
    'Sprach- und Qualifizierungskurse nach BAMF-Vorgaben koordiniert und als BAMF-zugelassener Dozent unterrichtet, in Kursen von A1 bis B2.':
        ('He coordinado cursos de idiomas y de cualificación según las normas de la BAMF y he dado clase como profesor acreditado por la BAMF, en cursos de A1 a B2.',
         'Coordinated language and qualification courses to BAMF rules and taught as a BAMF-approved teacher, in courses from A1 to B2.'),
    'Eine Auswahl. Bei jedem Eintrag steht, was': ('Una selección. En cada entrada se indica', 'A selection. Each entry states what'),
    'meine Rolle': ('mi papel', 'my role'),
    'war.': ('en el proyecto.', 'was.'),
    'Eigenes Angebot · im Aufbau · 2026': ('Oferta propia · en construcción · 2026', 'Own business · in development · 2026'),
    'KI-Workshops für Unternehmen, Bildungsträger und Organisationen, vom Einstieg bis zur KI-Kompetenz nach Art. 4 der EU-KI-Verordnung. Gearbeitet wird mit Aufgaben aus dem eigenen Arbeitsalltag.':
        ('Talleres de IA para empresas, centros de formación y organizaciones, desde la iniciación hasta la competencia en IA según el art. 4 del Reglamento europeo de IA. Se trabaja con tareas del propio día a día laboral.',
         'AI workshops for companies, education providers and organisations, from first steps to AI literacy under Art. 4 of the EU AI Act. Participants work on tasks from their own daily work.'),
    'Meine Rolle:': ('Mi papel:', 'My role:'),
    'Konzept, Workshop-Formate, Folien und Arbeitsblätter': ('concepto, formatos de taller, diapositivas y fichas', 'concept, workshop formats, slides and worksheets'),
    'Zur Seite': ('Ir a la página', 'Go to page'),
    'Workshop-Formate': ('Formatos de taller', 'Workshop formats'),
    'Konzept': ('Concepto', 'Concept'),
    'Kurzpräsentation': ('Presentación breve (DE)', 'Short presentation (DE)'),
    'Titelfolie der Kurzpräsentation Berning AI': ('Diapositiva de portada de la presentación breve de Berning AI', 'Title slide of the Berning AI short presentation'),
    'Eigene Apps · online &amp; Prototyp': ('Apps propias · en línea y prototipo', 'Own apps · online &amp; prototype'),
    'Lern-Apps für BAMF-Sprachkurse': ('Apps de aprendizaje para cursos de idiomas de la BAMF', 'Learning Apps for BAMF Language Courses'),
    'Berufssprachkurs-App mit Fachwortschatz, Redemitteln, DTB-Training und KI-Rollenspielen; Integrationskurs-App (A1–B1, DTZ, „Leben in Deutschland“). Lehrkräfte sehen den Lernstand.':
        ('App para cursos de alemán profesional con vocabulario técnico, expresiones útiles, preparación del examen DTB y juegos de rol con IA; app para cursos de integración (A1–B1, DTZ, «Vivir en Alemania»). El profesorado ve el progreso.',
         'Job-related German course app with technical vocabulary, useful phrases, DTB exam practice and AI role-plays; integration course app (A1–B1, DTZ, “Life in Germany”). Teachers see learners’ progress.'),
    'Idee, Konzept, Umsetzung mit KI-Coding-Werkzeugen': ('idea, concepto, desarrollo con herramientas de programación con IA', 'idea, concept, built with AI coding tools'),
    'Integrationskurs': ('Curso de integración', 'Integration course'),
    'Präsentation': ('Presentación', 'Presentation'),
    'Ratgeber · kostenlos · 2026': ('Guía · gratuita · 2026', 'Guide · free · 2026'),
    'KI-fit in 10 Schritten': ('KI-fit in 10 Schritten (en alemán)', 'KI-fit in 10 Schritten (in German)'),
    'Lernpfad für Lehrkräfte, Dozierende und Kursleitende ohne Vorwissen: von den Grundlagen über Prompts, Prüfen und Datenschutz bis zum Einsatz im Unterricht. Jeder Schritt mit Beispiel und Praxisaufgabe.':
        ('Itinerario para docentes y formadores sin conocimientos previos: de los fundamentos a los prompts, la verificación y la protección de datos, hasta el uso en clase. Cada paso con ejemplo y tarea práctica.',
         'Learning path for teachers and course leaders with no prior knowledge: from the basics to prompts, checking and data protection through to classroom use. Each step with an example and a practical task.'),
    'Konzept und Text': ('concepto y texto', 'concept and text'),
    'PDF öffnen (4 MB)': ('Abrir PDF (4 MB)', 'Open PDF (4 MB)'),
    'Alle Projekte und Lernangebote': ('Todos los proyectos y ofertas', 'All projects and learning offers'),
    'KI als Werkzeug. Nicht als Ersatz.': ('La IA como herramienta. No como sustituto.', 'AI as a tool. Not a replacement.'),
    'Lassen Sie uns sprechen.': ('Hablemos.', 'Let’s talk.'),
    'Offen für Stellen in und um Lingen (Ems), Remote-Stellen deutschlandweit und – nach Absprache – hybride Stellen oder andere Orte. Ebenso für Gespräche über digitales Lernen und KI in der Bildung.':
        ('Abierto a puestos en Lingen (Ems) y alrededores, puestos remotos en toda Alemania y, previo acuerdo, puestos híbridos u otros lugares. También a conversaciones sobre aprendizaje digital e IA en la educación.',
         'Open to positions in and around Lingen (Ems), remote positions across Germany and – by arrangement – hybrid positions or other locations. Also happy to talk about digital learning and AI in education.'),
    'E-Mail schreiben': ('Escribir un correo', 'Send an email'),
    'Links &amp; Quellen': ('Enlaces y fuentes', 'Links &amp; sources'),
    'Interner Bereich': ('Área interna', 'Internal area'),
    'Impressum': ('Aviso legal', 'Legal notice'),
    'Datenschutz': ('Privacidad', 'Privacy'),
    # Attribute
    'Michael Berning – zur Startseite': ('Michael Berning – a la página de inicio', 'Michael Berning – to the home page'),
    'Hauptmenü': ('Menú principal', 'Main menu'),
    'Menü öffnen': ('Abrir menú', 'Open menu'),
    'Weitere Seiten': ('Más páginas', 'More pages'),
    'Rechtliches': ('Información legal', 'Legal'),
    'Nach oben': ('Volver arriba', 'Back to top'),
}

GERMAN = re.compile(r'[äöüßÄÖÜ]|\b(und|der|die|das|für|mit|ich|nicht|auf|eine?|zur|bei)\b')


# ---------- Startseiten /en/ und /es/ (Quelle: index.html) ----------
OUT = {"es": "es/perfil", "en": "en/profile"}  # Ablage der übersetzten Profile

# Feste Ersetzungen im Quelltext der Startseite: (Deutsch, Spanisch, Englisch)
START_RAW = [
    ('<html lang="de">', '<html lang="es">', '<html lang="en">'),
    (f'<link rel="canonical" href="{BASE}/">', f'<link rel="canonical" href="{BASE}/es/">', f'<link rel="canonical" href="{BASE}/en/">'),
    (f'<meta property="og:url" content="{BASE}/">', f'<meta property="og:url" content="{BASE}/es/">', f'<meta property="og:url" content="{BASE}/en/">'),
    ('content="de_DE"', 'content="es_ES"', 'content="en_GB"'),
    ('<title>Michael Berning · KI richtig einsetzen in Bildung und Unternehmen | Berning AI und Berning Education</title>',
     '<title>Michael Berning · Usar bien la IA en educación y empresas | Berning AI y Berning Education</title>',
     '<title>Michael Berning · Using AI Well in Education and Business | Berning AI and Berning Education</title>'),
    ('Michael Berning aus Lingen (Ems): KI-Pilotworkshops für Büroteams in kleinen und mittleren Unternehmen (Berning AI) und KI-Fortbildungen für Lehrkräfte, Schulen und Bildungsträger (Berning Education).',
     'Michael Berning, de Lingen (Ems), Alemania: talleres piloto de IA para equipos de oficina en pequeñas y medianas empresas (Berning AI) y formación en IA para docentes, escuelas y entidades de formación (Berning Education).',
     'Michael Berning from Lingen (Ems), Germany: AI pilot workshops for office teams in small and medium-sized companies (Berning AI) and AI training for teachers, schools and education providers (Berning Education).'),
    ('content="Michael Berning · Berning AI und Berning Education"', 'content="Michael Berning · Berning AI y Berning Education"', 'content="Michael Berning · Berning AI and Berning Education"'),
    ('content="KI-Pilotworkshops für Büroteams in KMU und KI-Fortbildungen für Lehrkräfte, Schulen und Bildungsträger."',
     'content="Talleres piloto de IA para equipos de oficina en pymes y formación en IA para docentes, escuelas y entidades de formación."',
     'content="AI pilot workshops for office teams in SMEs and AI training for teachers, schools and education providers."'),
    ('<a href="/" lang="de" hreflang="de" aria-current="page">DE</a><a href="/en/" lang="en" hreflang="en">EN</a><a href="/es/" lang="es" hreflang="es">ES</a>',
     '<a href="/" lang="de" hreflang="de">DE</a><a href="/en/" lang="en" hreflang="en">EN</a><a href="/es/" lang="es" hreflang="es" aria-current="page">ES</a>',
     '<a href="/" lang="de" hreflang="de">DE</a><a href="/en/" lang="en" hreflang="en" aria-current="page">EN</a><a href="/es/" lang="es" hreflang="es">ES</a>'),
    ('<a class="mb-logo" href="/"', '<a class="mb-logo" href="/es/"', '<a class="mb-logo" href="/en/"'),
    ('href="/profil/"', 'href="/es/perfil/"', 'href="/en/profile/"'),
    ('href="/berning-ai/"', 'href="/berning-ai/es/"', 'href="/berning-ai/en/"'),
    ('href="/education/"', 'href="/education/es/"', 'href="/education/en/"'),
    ('href="/quellen/"', 'href="/quellen/es/"', 'href="/quellen/en/"'),
    ('/assets/video/imagevideo-poster.jpg', '/assets/video/imagevideo-es-poster.jpg', '/assets/video/imagevideo-en-poster.jpg'),
    ('/assets/video/imagevideo.mp4', '/assets/video/imagevideo-es.mp4', '/assets/video/imagevideo-en.mp4'),
]

# Textknoten und Attribute der Startseite: Deutsch -> (Spanisch, Englisch)
START = {
    'KI richtig einsetzen in Bildung und Unternehmen': ('Usar bien la IA en educación y empresas', 'Using AI well in education and business'),
    'Michael Berning – zur Startseite': ('Michael Berning – inicio', 'Michael Berning – home'),
    'Sprache': ('Idioma', 'Language'),
    'Über mich': ('Sobre mí', 'About me'),
    'Kontakt': ('Contacto', 'Contact'),
    'KI als Werkzeug für Ihren Vorsprung': ('La IA como herramienta para su ventaja', 'AI as a tool to give you the edge'),
    'Ich bin Master of Education und arbeite seit 2016 in der Bildung: an Schulen, in der Erwachsenenbildung und als BAMF-Dozent. Mein Schwerpunkt ist heute KI im Arbeitsalltag und im Lernen. Wählen Sie Ihren Bereich:':
        ('Tengo un Master of Education y trabajo en educación desde 2016: en escuelas, en la educación de adultos y como profesor de alemán acreditado por la BAMF. Hoy me centro en la IA en el trabajo diario y en el aprendizaje. Elija su área:',
         'I hold a Master of Education and have worked in education since 2016: in schools, in adult education and as a BAMF-approved teacher of German as a second language. My focus today is AI in everyday work and in learning. Choose your area:'),
    'Für Schulen und Bildung': ('Para escuelas y educación', 'For schools and education'),
    'KI so einsetzen, dass Lernende mehr lernen statt weniger. Für Lehrkräfte, Schulen und Bildungsträger.':
        ('Usar la IA de forma que se aprenda más, no menos. Para docentes, escuelas y entidades de formación.', 'Using AI so that learners learn more, not less. For teachers, schools and education providers.'),
    'Fortbildung fürs Kollegium': ('Formación para el claustro', 'Training for teaching staff'),
    'Materialien zur Förderung der KI-Kompetenz in Lehre und Lernen': ('Materiales para fomentar la competencia en IA en la enseñanza y el aprendizaje', 'Materials for developing AI competence in teaching and learning'),
    'Fortbildung für Kursleitende': ('Formación para docentes de cursos', 'Training for course instructors'),
    'KI-Begleitung für Schulen und Träger (Pilot)': ('Acompañamiento en IA para escuelas y entidades (piloto)', 'AI support for schools and providers (pilot)'),
    'Zu Berning Education →': ('Ir a Berning Education →', 'Go to Berning Education →'),
    'Für Unternehmen': ('Para empresas', 'For businesses'),
    'KI für eine konkrete Aufgabe in Ihrem Team. Für Büro-, Verwaltungs- und kaufmännische Teams in kleinen und mittleren Unternehmen.':
        ('IA para una tarea concreta de su equipo. Para equipos de oficina, administración y gestión comercial en pequeñas y medianas empresas.', 'AI for one specific task in your team. For office, administrative and commercial teams in small and medium-sized companies.'),
    'Firmenpilot: ein Team, ein Arbeitsablauf': ('Piloto para empresas: un equipo, un proceso', 'Company pilot: one team, one workflow'),
    'KI-Einführung im Team': ('Introducción de la IA en el equipo', 'Introducing AI in the team'),
    'Im Aufbau, noch nicht buchbar': ('En preparación, todavía no reservable', 'In development, not bookable yet'),
    'Zu Berning AI →': ('Ir a Berning AI →', 'Go to Berning AI →'),
    'Der Film: 60 Sekunden': ('El vídeo: 60 segundos', 'The film: 60 seconds'),
    'Imagevideo von Michael Berning, 60 Sekunden, mit Musik und ohne Sprache': ('Vídeo de presentación de Michael Berning, 60 segundos, con música y sin voz', 'Introductory video by Michael Berning, 60 seconds, with music and without speech'),
    'Mit Musik, auch ohne Ton verständlich. Animation und Musik mit KI-Unterstützung erstellt.': ('Con música, se entiende también sin sonido. Animación y música creadas con apoyo de IA.', 'With music, works without sound too. Animation and music created with AI support.'),
    'Inhalt als Text': ('Contenido en texto', 'Content as text'),
    'KI nutzen viele. Wer nutzt sie richtig? KI als Werkzeug für Ihren Vorsprung.': ('Muchos usan la IA. ¿Quién la usa bien? La IA como herramienta para su ventaja.', 'Many use AI. Who uses it well? AI as a tool to give you the edge.'),
    'Berning AI, für Unternehmen: Vier leuchtende Säulen wachsen über alle anderen hinaus. Zeit: Routine schneller erledigen. Qualität: Ergebnisse gezielt verbessern. Ideen: Mehr Möglichkeiten sehen. Entscheidungen: Besser vorbereitet sein. Ihr Vorsprung. In jeder Hinsicht.':
        ('Berning AI, para empresas: Cuatro columnas luminosas crecen por encima de las demás. Tiempo: resolver antes la rutina. Calidad: mejorar los resultados. Ideas: ver más posibilidades. Decisiones: con mejor preparación. Su ventaja. En cada aspecto.',
         'Berning AI, for businesses: Four glowing pillars grow taller than all the others. Time: get routine work done faster. Quality: improve results where it counts. Ideas: see more options. Decisions: be better prepared. Your edge. In every respect.'),
    'Berning Education, für Schulen und Bildung: Ein Würfel springt sechs Stufen hinauf: verstehen, ausprobieren, prüfen, reflektieren, anwenden, transferieren. Mit KI lernen. Mehr können.':
        ('Berning Education, para escuelas y educación: Un cubo sube seis escalones a saltos: comprender, probar, comprobar, reflexionar, aplicar, transferir. Aprender con IA. Llegar más lejos.',
         'Berning Education, for schools and education: A cube jumps up six steps: understand, try out, check, reflect, apply, transfer. Learn with AI. Achieve more.'),
    'Werkzeug nutzen. Ergebnis prüfen. Vorsprung gewinnen. Mehrere Würfel fahren ein Rennen, alle haben dasselbe Werkzeug. Der orange Würfel macht mehr daraus und zieht davon. Ich helfe Ihnen, KI richtig einzusetzen. Michael Berning: KI-Transformation für Bildung und Unternehmen.':
        ('Usar la herramienta. Revisar resultados. Ganar ventaja. Varios cubos compiten en una carrera y todos tienen la misma herramienta. El cubo naranja le saca más provecho y se adelanta. Le ayudo a usar bien la IA. Michael Berning: transformación con IA para educación y empresas.',
         'Use the tool. Check results. Gain the edge. Several cubes race, and all of them have the same tool. The orange cube makes more of it and pulls ahead. I help you use AI the right way. Michael Berning: AI transformation for education and business.'),
    'In beiden Bereichen gilt:': ('En ambas áreas:', 'In both areas:'),
    'KI nutzen, das Ergebnis prüfen, selbst kompetent bleiben. Die Verantwortung für das Ergebnis bleibt beim Menschen.': ('usar la IA, revisar el resultado y seguir siendo capaz por uno mismo. La responsabilidad del resultado sigue siendo humana.', 'use AI, check the result, stay competent yourself. Responsibility for the result stays with people.'),
    'E-Mail:': ('Correo electrónico:', 'Email:'),
    'Telefon:': ('Teléfono:', 'Phone:'),
    '0152 53335603': ('+49 152 53335603', '+49 152 53335603'),
    'Im Emsland, in der Grafschaft Bentheim, im Raum Osnabrück und bundesweit online.': ('En Emsland, Grafschaft Bentheim y la zona de Osnabrück, y online en toda Alemania.', 'In Emsland, Grafschaft Bentheim and the Osnabrück area, and online across Germany.'),
    'Referenzen': ('Referencias (en alemán)', 'References (in German)'),
    'Links &amp; Quellen': ('Enlaces y fuentes', 'Links &amp; sources'),
    'Impressum': ('Aviso legal', 'Legal notice'),
    'Datenschutz': ('Privacidad', 'Privacy'),
}


def build_start(idx: int, folder: str) -> None:
    out = (ROOT / "index.html").read_text(encoding="utf-8")
    for row in START_RAW:
        if row[0] not in out:
            raise SystemExit(f"[{folder}/ Startseite] nicht gefunden: {row[0][:80]!r}")
        out = out.replace(row[0], row[idx])
    head, body = out.split("<body", 1)
    used = set()

    def node(m):
        key = m.group(1).strip()
        if key in START:
            used.add(key)
            return ">" + m.group(1).replace(key, START[key][idx - 1]) + "<"
        return m.group(0)

    def attr(m):
        if m.group(2) in START:
            used.add(m.group(2))
            return f'{m.group(1)}="{START[m.group(2)][idx - 1]}"'
        return m.group(0)

    body = re.sub(r">([^<>]+)<", node, body)
    body = re.sub(r'\b(aria-label|alt|title)="([^"]+)"', attr, body)
    done = {v[idx - 1] for v in START.values()}
    left = [t.strip() for t in re.findall(r">([^<>]+)<", body) if t.strip() and GERMAN.search(t) and t.strip() not in done]
    missing = sorted(set(START) - used)
    if left or missing:
        raise SystemExit(f"[{folder}/ Startseite] noch deutsch: {left} · nicht verwendet: {missing}")
    path = ROOT / folder / "index.html"
    path.write_text(head + "<body" + body, encoding="utf-8")
    print("geschrieben:", path.relative_to(ROOT))


def build(idx: int, folder: str) -> None:
    out = SRC
    # Abschnitte „Was ich digital umsetze“ und „Sieben Dimensionen“: fertige
    # Übersetzung aus tools/profil-methode.<sprache>.html einsetzen
    lang = "es" if idx == 1 else "en"
    a, b = out.index("<!-- METHODE -->"), out.index("<!-- /METHODE -->")
    frag = (ROOT / "tools" / f"profil-methode.{lang}.html").read_text(encoding="utf-8")
    out = out[:a] + frag + out[b + len("<!-- /METHODE -->"):]
    for row in RAW:
        if row[0] not in out:
            raise SystemExit(f"[{folder}] nicht gefunden: {row[0][:80]!r}")
        out = out.replace(row[0], row[idx])
    head, body = out.split("<body", 1)

    def node(m):
        raw = m.group(1)
        key = raw.strip()
        if key in TEXT:
            return ">" + raw.replace(key, TEXT[key][idx - 1]) + "<"
        return m.group(0)

    def attr(m):
        v = m.group(2)
        return f'{m.group(1)}="{TEXT[v][idx - 1]}"' if v in TEXT else m.group(0)

    parts = re.split(r"(<script.*?</script>|<style.*?</style>)", body, flags=re.S)
    for i in range(0, len(parts), 2):
        p = re.sub(r">([^<>]+)<", node, parts[i])
        parts[i] = re.sub(r'\b(aria-label|alt|title)="([^"]+)"', attr, p)
    body = "".join(parts)
    # Prüfung: kein deutscher Textknoten mehr übrig
    left = [t.strip() for t in re.findall(r">([^<>]+)<", re.sub(r"<script.*?</script>|<style.*?</style>", "", body, flags=re.S))
            if t.strip() and GERMAN.search(t) and t.strip() not in ("KI-fit in 10 Schritten (en alemán)",
                "Master of Education (2015) y Bachelor of Arts (2013) en Biología y Español, Universidad de Osnabrück",
                "Master of Education (2015) and Bachelor of Arts (2013) in Biology and Spanish, Osnabrück University")]
    if left:
        raise SystemExit(f"[{folder}] noch deutsch: {left}")
    path = ROOT / OUT[folder] / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head + "<body" + body, encoding="utf-8")
    print("geschrieben:", path.relative_to(ROOT))


if __name__ == "__main__":
    for i, f in ((1, "es"), (2, "en")):
        build(i, f)
        build_start(i, f)
