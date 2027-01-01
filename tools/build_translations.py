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
    # Fuß mit Spalten (seit 01.01.2027), als Ganzes ersetzt
    ('<footer class="mb-footer fuss"><div class="mb-wrap">\n<nav aria-label="Angebot"><b>Angebot</b><a href="/ki-prozessoptimierung/">Prozessoptimierung</a><a href="/ki-agenten-automatisierung/">Agenten &amp; Automatisierung</a><a href="/ki-schulungen-bildung/">Schulungen &amp; Bildung</a><a href="/berning-ai/">Firmenpilot</a><a href="/education/">Berning Education</a></nav>\n<nav aria-label="Michael Berning"><b>Michael Berning</b><a href="/ueber-mich/">Über mich</a><a href="/profil/">Für Arbeitgeber: Profil und Lebenslauf</a><a href="/berning-ai/referenzen/">Zertifikate</a><a href="/quellen/">Links &amp; Quellen</a><a href="/berning-ai/material/">Interner Bereich</a></nav>\n<nav aria-label="Kontakt"><b>Kontakt</b><a href="/kontakt/">Erstgespräch</a><a href="https://www.linkedin.com/in/michael-berning-01328186/">LinkedIn</a><a href="https://www.instagram.com/berningai/">Instagram</a></nav>\n<p class="unten"><span>© Michael Berning · Berning AI · Lingen (Ems)</span><a href="/impressum">Impressum</a><a href="/datenschutz">Datenschutz</a></p>\n</div></footer>',
     '<footer class="mb-footer fuss"><div class="mb-wrap">\n<nav aria-label="Oferta"><b>Oferta</b><a href="/ki-prozessoptimierung/">Optimización de procesos (en alemán)</a><a href="/ki-agenten-automatisierung/">Agentes y automatización (en alemán)</a><a href="/ki-schulungen-bildung/">Formación y educación (en alemán)</a><a href="/berning-ai/es/">Piloto para empresas</a><a href="/education/es/">Berning Education</a></nav>\n<nav aria-label="Michael Berning"><b>Michael Berning</b><a href="/es/perfil/">Sobre mí</a><a href="/es/perfil/">Para empleadores: perfil y currículum</a><a href="/berning-ai/referenzen/">Certificados (en alemán)</a><a href="/quellen/es/">Enlaces y fuentes</a><a href="/berning-ai/material/">Área interna</a></nav>\n<nav aria-label="Contacto"><b>Contacto</b><a href="mailto:kontakt@michaelberning.com">Contacto</a><a href="https://www.linkedin.com/in/michael-berning-01328186/">LinkedIn</a><a href="https://www.instagram.com/berningai/">Instagram</a></nav>\n<p class="unten"><span>© Michael Berning · Berning AI · Lingen (Ems)</span><a href="/impressum">Aviso legal</a><a href="/datenschutz">Privacidad</a></p>\n</div></footer>',
     '<footer class="mb-footer fuss"><div class="mb-wrap">\n<nav aria-label="Services"><b>Services</b><a href="/ki-prozessoptimierung/">Process optimisation (in German)</a><a href="/ki-agenten-automatisierung/">Agents and automation (in German)</a><a href="/ki-schulungen-bildung/">Training and education (in German)</a><a href="/berning-ai/en/">Company pilot</a><a href="/education/en/">Berning Education</a></nav>\n<nav aria-label="Michael Berning"><b>Michael Berning</b><a href="/en/profile/">About me</a><a href="/en/profile/">For employers: profile and CV</a><a href="/berning-ai/referenzen/">Certificates (in German)</a><a href="/quellen/en/">Links &amp; sources</a><a href="/berning-ai/material/">Internal area</a></nav>\n<nav aria-label="Contact"><b>Contact</b><a href="mailto:kontakt@michaelberning.com">Contact</a><a href="https://www.linkedin.com/in/michael-berning-01328186/">LinkedIn</a><a href="https://www.instagram.com/berningai/">Instagram</a></nav>\n<p class="unten"><span>© Michael Berning · Berning AI · Lingen (Ems)</span><a href="/impressum">Legal notice</a><a href="/datenschutz">Privacy</a></p>\n</div></footer>'),
    ('<html lang="de">', '<html lang="es">', '<html lang="en">'),
    ('<div class="lang" aria-label="Sprache"><a href="./" aria-current="true">DE</a><a href="/es/perfil/" lang="es" hreflang="es">ES</a><a href="/en/profile/" lang="en" hreflang="en">EN</a></div>',
     '<div class="lang" aria-label="Idioma"><a href="https://berningai.com/profil/" lang="de" hreflang="de">DE</a><a href="./" aria-current="true">ES</a><a href="/en/profile/" lang="en" hreflang="en">EN</a></div>',
     '<div class="lang" aria-label="Language"><a href="https://berningai.com/profil/" lang="de" hreflang="de">DE</a><a href="/es/perfil/" lang="es" hreflang="es">ES</a><a href="./" aria-current="true">EN</a></div>'),
    (f'<link rel="canonical" href="{BASE}/profil/">', f'<link rel="canonical" href="{BASE}/es/perfil/">', f'<link rel="canonical" href="{BASE}/en/profile/">'),
    (f'<meta property="og:url" content="{BASE}/profil/">', f'<meta property="og:url" content="{BASE}/es/perfil/">', f'<meta property="og:url" content="{BASE}/en/profile/">'),
    ('<meta property="og:locale" content="de_DE">', '<meta property="og:locale" content="es_ES">', '<meta property="og:locale" content="en_GB">'),
    ('href="/"', 'href="/es/"', 'href="/en/"'),
    ('<a class="more" href="https://berningai.com/">', '<a class="more" href="https://berningai.com/es/">', '<a class="more" href="https://berningai.com/en/">'),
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
    '„KI soll uns das Denken nicht abnehmen, sondern uns besser darin machen.“': ('«La IA no debe pensar por nosotros, sino ayudarnos a pensar mejor.»', '“AI should not do our thinking for us. It should make us better at it.”'),
    'Porträt Michael Berning': ('Retrato de Michael Berning', 'Portrait of Michael Berning'),
    'Ich suche eine Stelle, in der ich Teams, Lehrende und Ausbildende dabei begleite, KI sinnvoll einzusetzen: um Abläufe zu verbessern, Ergebnisse selbst zu prüfen und sich einen Wettbewerbsvorteil zu erarbeiten.': ('Busco un puesto en el que acompañe a equipos, docentes y formadores en el uso sensato de la IA: para mejorar procesos, revisar ellos mismos los resultados y ganar una ventaja competitiva.', 'I am looking for a role in which I help teams, teachers and trainers use AI sensibly: to improve workflows, check results themselves and build a competitive edge.'),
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
    'KI-Prozessoptimierung für kleine und mittlere Unternehmen: Arbeitsabläufe analysieren, KI-Potenziale prüfen und Teams schulen, bis zur KI-Kompetenz nach Art. 4 der EU-KI-Verordnung. Gearbeitet wird mit Aufgaben aus dem eigenen Arbeitsalltag.':
        ('Optimización de procesos con IA para pequeñas y medianas empresas: analizar procesos de trabajo, evaluar el potencial de la IA y formar a los equipos, hasta la competencia en IA según el art. 4 del Reglamento europeo de IA. Se trabaja con tareas del propio día a día laboral.',
         'AI process optimisation for small and medium-sized companies: analysing workflows, assessing where AI can help and training teams, up to AI literacy under Art. 4 of the EU AI Act. Participants work on tasks from their own daily work.'),
    'Meine Rolle:': ('Mi papel:', 'My role:'),
    'Konzept, KI-Potenzialcheck, Workshop-Formate, Folien und Arbeitsblätter': ('concepto, análisis de potencial de IA, formatos de taller, diapositivas y fichas', 'concept, AI potential check, workshop formats, slides and worksheets'),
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
    ('KI-Prozessoptimierung für Unternehmen und Bildungsträger | Berning AI',
     'Optimización de procesos con IA para empresas y centros de formación | Berning AI',
     'AI process optimisation for companies and education providers | Berning AI'),
    ('<a class="card tuer" href="/ki-prozessoptimierung/">', '<a class="card tuer" href="#potenziale">', '<a class="card tuer" href="#potenziale">'),
    ('Berning AI aus Lingen (Ems) prüft Arbeitsabläufe, findet sinnvolle KI-Anwendungen, automatisiert Routine und schult Teams. Für kleine und mittlere Unternehmen und Bildungseinrichtungen.',
     'Berning AI, de Lingen (Ems), Alemania: analiza procesos de trabajo, encuentra usos razonables de la IA, automatiza la rutina y forma equipos. Para pequeñas y medianas empresas y centros educativos.',
     'Berning AI from Lingen (Ems), Germany: reviews workflows, finds sensible uses of AI, automates routine work and trains teams. For small and medium-sized companies and education providers.'),
    ('KI-Prozessoptimierung, Automatisierung und KI-Schulungen für kleine und mittlere Unternehmen sowie Bildungseinrichtungen.',
     'Optimización de procesos con IA, automatización y formación en IA para pequeñas y medianas empresas y centros educativos.',
     'AI process optimisation, automation and AI training for small and medium-sized companies and education providers.'),
    ('"url":"https://berningai.com/","description"', '"url":"https://berningai.com/es/","description"', '"url":"https://berningai.com/en/","description"'),
    ('https://berningai.com/ueber-mich/', 'https://berningai.com/es/perfil/', 'https://berningai.com/en/profile/'),
    ('"Osnabrück","Deutschland"]', '"Osnabrück","Alemania"]', '"Osnabrück","Germany"]'),
    ('berning-ai-start-og.jpg', 'berning-ai-start-og-es.jpg', 'berning-ai-start-og-en.jpg'),
    # Die Leistungsseiten gibt es nur auf Deutsch, das Menü führt deshalb zu den Abschnitten der Startseite.
    ('<a href="/ki-prozessoptimierung/">Prozessoptimierung</a><a href="/ki-agenten-automatisierung/">Agenten &amp; Automatisierung</a><a href="/ki-schulungen-bildung/">Schulungen &amp; Bildung</a><a href="/ueber-mich/">Über mich</a>',
     '<a href="#potenziale">Aplicaciones</a><a href="#vorhaben">Servicios</a><a href="#potenzialcheck">Análisis de potencial</a><a href="#ueber-mich">Sobre mí</a>',
     '<a href="#potenziale">Use cases</a><a href="#vorhaben">Services</a><a href="#potenzialcheck">AI potential check</a><a href="#ueber-mich">About me</a>'),
    ('<a href="/" lang="de" hreflang="de" aria-current="page">DE</a><a href="/en/" lang="en" hreflang="en">EN</a><a href="/es/" lang="es" hreflang="es">ES</a>',
     '<a href="/#DE" lang="de" hreflang="de">DE</a><a href="/en/" lang="en" hreflang="en">EN</a><a href="/es/" lang="es" hreflang="es" aria-current="page">ES</a>',
     '<a href="/#DE" lang="de" hreflang="de">DE</a><a href="/en/" lang="en" hreflang="en" aria-current="page">EN</a><a href="/es/" lang="es" hreflang="es">ES</a>'),
    ('<a class="mb-logo" href="/"', '<a class="mb-logo" href="/es/"', '<a class="mb-logo" href="/en/"'),
    ('/#DE', '/'),
    ('<a class="mb-btn" href="/kontakt/">', '<a class="mb-btn" href="#kontakt">'),
    ('<a href="/kontakt/">Kontakt</a>', '<a href="#kontakt">Kontakt</a>'),
    ('class="b1" href="/kontakt/"', 'class="b1" href="mailto:kontakt@michaelberning.com?subject=Primera%20conversaci%C3%B3n%20gratuita"', 'class="b1" href="mailto:kontakt@michaelberning.com?subject=Free%20initial%20call"'),
    ('href="/kontakt/"', 'href="mailto:kontakt@michaelberning.com"', 'href="mailto:kontakt@michaelberning.com"'),
    ('href="/ueber-mich/"', 'href="/es/perfil/"', 'href="/en/profile/"'),
    ('href="/profil/"', 'href="/es/perfil/"', 'href="/en/profile/"'),
    ('href="/berning-ai/"', 'href="/berning-ai/es/"', 'href="/berning-ai/en/"'),
    ('href="/education/"', 'href="/education/es/"', 'href="/education/en/"'),
    ('href="/quellen/"', 'href="/quellen/es/"', 'href="/quellen/en/"'),
]

# Textknoten und Attribute der Startseite: Deutsch -> (Spanisch, Englisch)
START = {
    'Noch unsicher, ob KI bei Ihnen hilft?': ('¿Aún no sabe si la IA le ayuda?', 'Not sure yet whether AI can help you?'),
    'KI-Selbstcheck in 2 Minuten': ('Autoevaluación de IA en 2 minutos (en alemán)', '2-minute AI self-check (in German)'),
    'Für Arbeitgeber: Profil und Lebenslauf': ('Para empleadores: perfil y currículum', 'For employers: profile and CV'),
    'Zum Inhalt springen': ('Ir al contenido', 'Skip to content'),
    'Berning AI, zur Startseite': ('Berning AI, inicio', 'Berning AI, home'),
    'Hauptmenü': ('Menú principal', 'Main menu'),
    'Sprache': ('Idioma', 'Language'),
    'Menü': ('Menú', 'Menu'),
    'Erstgespräch': ('Contacto', 'Contact'),
    'Kontakt': ('Contacto', 'Contact'),
    'KI-Prozessoptimierung für Unternehmen und Bildungsträger': ('Optimización de procesos con IA para empresas y entidades de formación', 'AI process optimisation for companies and education providers'),
    'Kostenloses Erstgespräch vereinbaren': ('Concertar una primera conversación gratuita', 'Arrange a free initial call'),
    'Beispiel: Kundenanfragen per E-Mail': ('Ejemplo: consultas de clientes por correo', 'Example: customer enquiries by email'),
    'KI': ('IA', 'AI'),
    'Mensch': ('Persona', 'Person'),
    'liest die Anfrage und ordnet sie einem Thema zu': ('lee la consulta y le asigna un tema', 'reads the enquiry and assigns it to a topic'),
    'sucht passende Angaben in Ihren Unterlagen': ('busca datos adecuados en su documentación', 'looks up matching information in your documents'),
    'schreibt einen Antwortentwurf': ('redacta un borrador de respuesta', 'drafts a reply'),
    'prüft, ändert und sendet': ('revisa, corrige y envía', 'checks, edits and sends'),
    'Möglicher Ablauf zur Veranschaulichung, kein Kundenprojekt.': ('Proceso posible a modo de ilustración, no es un proyecto de cliente.', 'Possible workflow for illustration, not a client project.'),
    'Kommt Ihnen eine dieser Aufgaben bekannt vor? Dann lohnt sich ein genauer Blick auf den Ablauf. Ob KI dort wirklich etwas verbessert, zeigt erst die Prüfung.': ('¿Le resulta familiar alguna de estas tareas? Entonces vale la pena observar el proceso de cerca. Solo el análisis muestra si la IA realmente mejora algo.', 'Does one of these tasks sound familiar? Then the workflow deserves a closer look. Only a review shows whether AI really improves anything.'),
    'Aufgabe': ('Tarea', 'Task'),
    'Das kann KI vorbereiten': ('Lo que la IA puede preparar', 'What AI can prepare'),
    'Das bleibt beim Menschen': ('Lo que queda en manos de las personas', 'What stays with people'),
    'E-Mails beantworten': ('Responder correos', 'Answering emails'),
    'Anfragen sortieren, Antworten entwerfen': ('Clasificar consultas, redactar borradores', 'Sorting enquiries, drafting replies'),
    'Inhalt prüfen und absenden': ('Revisar el contenido y enviar', 'Checking the content and sending'),
    'Besprechungen nachbereiten': ('Hacer seguimiento de reuniones', 'Following up on meetings'),
    'Aus Notizen eine Aufgabenliste machen': ('Convertir notas en una lista de tareas', 'Turning notes into a task list'),
    'Zuständigkeiten und Termine bestätigen': ('Confirmar responsables y plazos', 'Confirming responsibilities and dates'),
    'Dokumente auswerten': ('Analizar documentos', 'Working through documents'),
    'Angaben aus Formularen, Angeboten oder Berichten herausziehen': ('Extraer datos de formularios, ofertas o informes', 'Extracting details from forms, quotes or reports'),
    'Werte mit dem Original abgleichen': ('Comparar los valores con el original', 'Comparing values with the original'),
    'Informationen suchen': ('Buscar información', 'Finding information'),
    'In eigenen Unterlagen suchen und die Fundstelle nennen': ('Buscar en la propia documentación e indicar la fuente', 'Searching your own documents and naming the source'),
    'Fundstelle lesen und bewerten': ('Leer y valorar la fuente', 'Reading and judging the source'),
    'Zur Prozessoptimierung': ('Optimización de procesos (en alemán)', 'Process optimisation (in German)'),
    'Zu Agenten und Automatisierung': ('Agentes y automatización (en alemán)', 'Agents and automation (in German)'),
    'Befähigen': ('Capacitar', 'Enable'),
    'Zu Schulungen und Bildung': ('Formación y educación (en alemán)', 'Training and education (in German)'),
    'Berning AI verkauft keine KI-Tools. Ich schaue mir zuerst an, wie Sie arbeiten. Erst danach prüfe ich, ob KI den Ablauf wirklich verbessert. Manchmal reicht eine bessere Vorlage oder ein Schritt weniger. Auch das sage ich Ihnen.': ('Berning AI no vende herramientas de IA. Primero observo cómo trabajan ustedes. Solo después analizo si la IA mejora realmente el proceso. A veces basta con una plantilla mejor o un paso menos. También eso se lo digo.', 'Berning AI does not sell AI tools. First I look at how you work. Only then do I check whether AI really improves the workflow. Sometimes a better template or one step less is enough. I will tell you that too.'),
    'Verstehen': ('Entender', 'Understand'),
    'Wir gehen einen Ablauf Schritt für Schritt durch.': ('Recorremos un proceso paso a paso.', 'We go through one workflow step by step.'),
    'Prüfen': ('Evaluar', 'Assess'),
    'Ich schätze Nutzen, Aufwand und Risiken ein, auch beim Datenschutz.': ('Valoro la utilidad, el esfuerzo y los riesgos, también en protección de datos.', 'I assess benefit, effort and risks, including data protection.'),
    'Erproben': ('Probar', 'Try out'),
    'Wir testen im Kleinen und vergleichen mit dem bisherigen Ablauf.': ('Hacemos una prueba pequeña y la comparamos con el proceso actual.', 'We test on a small scale and compare with the current workflow.'),
    'Ihr Team lernt, die Lösung zu bedienen und Fehler zu erkennen.': ('Su equipo aprende a usar la solución y a detectar errores.', 'Your team learns to use the solution and to spot errors.'),
    'Das gilt für Unternehmen, zum Beispiel bei Kundenanfragen per E-Mail, und für Bildungsträger, zum Beispiel bei der Kursanmeldung.': ('Sirve para empresas, por ejemplo con consultas de clientes por correo electrónico, y para entidades de formación, por ejemplo con la inscripción a cursos.', 'This works for companies, for example with customer enquiries by email, and for education providers, for example with course registration.'),
    'Pilotangebot für Unternehmen und Bildungsträger': ('Oferta piloto para empresas y entidades de formación', 'Pilot offer for companies and education providers'),
    'Ein Arbeitsablauf, eine ehrliche Einschätzung. Nach dem kostenlosen Erstgespräch von 30 Minuten analysiere ich einen Ablauf, den Sie auswählen. Sie erhalten mögliche KI-Anwendungen, eine Einschätzung von Aufwand und Nutzen und eine konkrete Empfehlung.': ('Un proceso, una valoración honesta. Tras la primera conversación gratuita de 30 minutos, analizo un proceso que usted elige. Recibirá posibles usos de la IA, una estimación de esfuerzo y utilidad y una recomendación concreta.', 'One workflow, one honest assessment. After the free 30-minute initial call, I analyse a workflow of your choice. You receive possible AI applications, an assessment of effort and benefit, and a specific recommendation.'),
    'Das Angebot ist neu und wird gerade erprobt. Es kostet 290 € für einen Arbeitsablauf, online durchgeführt, gemäß § 19 UStG ohne Umsatzsteuer.': ('La oferta es nueva y está en fase de prueba. Cuesta 290 € por un proceso, realizada en línea, sin IVA conforme al § 19 de la ley alemana del IVA (UStG).', 'The offer is new and currently being piloted. It costs €290 for one workflow, carried out online, with no VAT charged under section 19 of the German VAT Act (UStG).'),
    'Ablauf des Potenzialchecks': ('Cómo funciona (en alemán)', 'How the check works (in German)'),
    'Selbstcheck in 2 Minuten': ('Autoevaluación en 2 minutos (en alemán)', '2-minute self-check (in German)'),
    'Porträt von Michael Berning': ('Retrato de Michael Berning', 'Portrait of Michael Berning'),
    'Mehr über mich': ('Más sobre mí', 'More about me'),
    'Bereich wählen': ('Elegir área', 'Choose an area'),
    'Für Unternehmen': ('Para empresas', 'For companies'),
    'KI-Prozessoptimierung für kleine und mittlere Unternehmen: Arbeitsabläufe prüfen, Routine abgeben, Teams schulen.': ('Optimización de procesos con IA para pequeñas y medianas empresas: revisar procesos, delegar la rutina, formar equipos.', 'AI process optimisation for small and medium-sized companies: review workflows, hand off routine work, train teams.'),
    'Weiter zu Berning AI': ('Ir a Berning AI', 'Continue to Berning AI'),
    'Für Schulen, Lehrkräfte und Bildungsträger': ('Para escuelas, docentes y entidades de formación', 'For schools, teachers and education providers'),
    'Fortbildungen, KI-Begleitung und kostenlose Materialien, damit Lernende mit KI mehr lernen statt weniger.': ('Formación, acompañamiento en IA y materiales gratuitos, para que el alumnado aprenda más con la IA, no menos.', 'Training, AI support and free materials, so that learners learn more with AI, not less.'),
    'Zu Berning Education': ('Ir a Berning Education', 'Go to Berning Education'),
    'E-Mail:': ('Correo electrónico:', 'Email:'),
    'Telefon:': ('Teléfono:', 'Phone:'),
    '0152 53335603': ('+49 152 53335603', '+49 152 53335603'),
    'Firmenpilot': ('Piloto para empresas', 'Company pilot'),
    'Zertifikate': ('Certificados (en alemán)', 'Certificates (in German)'),
    'Links &amp; Quellen': ('Enlaces y fuentes', 'Links &amp; sources'),
    'Impressum': ('Aviso legal', 'Legal notice'),
    'Datenschutz': ('Privacidad', 'Privacy'),
    # Persönlicher Aufbau der Startseite (seit 01.01.2027)
    'Weniger Routine.': ('Menos rutina.', 'Less routine.'),
    'Mehr Zeit für das Wesentliche.': ('Más tiempo para lo esencial.', 'More time for what matters.'),
    'Ich bin Michael Berning, Master of Education aus Lingen. Ich schaue mir an, wie Sie arbeiten, und zeige Ihnen, wo KI im Alltag wirklich hilft.': ('Soy Michael Berning, Master of Education, de Lingen (Alemania). Observo cómo trabaja usted y le muestro dónde ayuda de verdad la IA en el día a día.', 'I am Michael Berning, Master of Education, from Lingen in Germany. I look at how you work and show you where AI really helps in everyday work.'),
    'KI-Potenzialcheck ansehen': ('Ver el análisis de potencial', 'See the AI potential check'),
    'in der Bildung tätig': ('en la educación', 'working in education'),
    'Seit 2016': ('Desde 2016', 'Since 2016'),
    'Deutsch, Spanisch, Englisch': ('alemán, español, inglés', 'German, Spanish, English'),
    '3 Sprachen': ('3 idiomas', '3 languages'),
    'kostenloses Erstgespräch': ('primera conversación gratuita', 'free initial call'),
    '30 Minuten': ('30 minutos', '30 minutes'),
    'KI-Potenzialcheck.': ('Análisis de potencial de IA.', 'AI potential check.'),
    '290 € für einen Arbeitsablauf.': ('290 € por un proceso de trabajo.', '€290 for one workflow.'),
    'Womit kann ich helfen?': ('¿En qué puedo ayudarle?', 'How can I help?'),
    'Wählen Sie ein Thema.': ('Elija un tema.', 'Choose a topic.'),
    'Thema wählen': ('Elegir tema', 'Choose a topic'),
    'Einen Arbeitsablauf vereinfachen': ('Simplificar un proceso', 'Simplify a workflow'),
    'Wiederkehrende Aufgaben abgeben': ('Delegar tareas recurrentes', 'Hand over recurring tasks'),
    'Mein Team schulen': ('Formar a mi equipo', 'Train my team'),
    'KI in Schule oder Kurs einsetzen': ('Usar la IA en la escuela o en un curso', 'Use AI in school or in a course'),
    'Dann schauen wir uns diesen Ablauf gemeinsam an. Danach wissen Sie, wo Zeit verloren geht und wo KI etwas bringt.': ('Entonces analizamos juntos ese proceso. Después sabrá dónde se pierde tiempo y dónde aporta algo la IA.', 'Then we look at this workflow together. Afterwards you know where time is lost and where AI is useful.'),
    'Dann bereitet die KI E-Mails, Dokumente oder Recherche vor. Ein Mensch prüft und gibt frei.': ('Entonces la IA prepara correos, documentos o búsquedas. Una persona revisa y da el visto bueno.', 'Then AI prepares emails, documents or research. A person checks and approves.'),
    'Dann übt Ihr Team an echten Aufgaben und lernt, die Ergebnisse selbst zu prüfen.': ('Entonces su equipo practica con tareas reales y aprende a revisar los resultados por sí mismo.', 'Then your team practises with real tasks and learns to check the results itself.'),
    'Dann sind Sie bei Berning Education richtig: Fortbildungen, KI-Begleitung und kostenlose Materialien.': ('Entonces Berning Education es su lugar: formación, acompañamiento en IA y materiales gratuitos.', 'Then Berning Education is the right place: training, AI support and free materials.'),
    'KI bereitet vor.': ('La IA prepara.', 'AI prepares.'),
    'Der Mensch entscheidet.': ('Las personas deciden.', 'People decide.'),
    'Mein Weg.': ('Mi camino.', 'My path.'),
    'Vom Klassenzimmer zur KI.': ('Del aula a la IA.', 'From the classroom to AI.'),
    'Studium der Biologie und des Spanischen an der Universität Osnabrück.': ('Estudios de Biología y Español en la Universidad de Osnabrück.', 'Studied biology and Spanish at Osnabrück University.'),
    'Schule, Hochschule, Erwachsenenbildung': ('Escuela, universidad, educación de adultos', 'School, university, adult education'),
    'Unterricht an Schulen, Biologiedidaktik an den Universitäten Halle und Bremen, Sprach- und Integrationskurse als vom BAMF zugelassener Dozent.': ('Docencia en escuelas, didáctica de la Biología en las universidades de Halle y Bremen, cursos de idiomas y de integración como docente autorizado por el BAMF (Oficina Federal de Migración y Refugiados).', 'Teaching at schools, biology education at the universities of Halle and Bremen, language and integration courses as a lecturer approved by the BAMF (Federal Office for Migration and Refugees).'),
    'Berning AI und Berning Education': ('Berning AI y Berning Education', 'Berning AI and Berning Education'),
    'Ich verbinde Bildung, KI und die Gestaltung von Arbeitsabläufen. Den IHK-Lehrgang KI-Manager habe ich im November besucht, der Abschluss ist für Januar 2027 geplant.': ('Uno educación, IA y diseño de procesos de trabajo. En noviembre asistí al curso de AI Manager de la IHK (Cámara de Comercio e Industria), cuya finalización está prevista para enero de 2027.', 'I combine education, AI and workflow design. In November I attended the AI Manager course of the IHK (Chamber of Commerce and Industry), completion is planned for January 2027.'),
    '„KI soll uns das Denken nicht abnehmen, sondern uns besser darin machen.“': ('«La IA no debe pensar por nosotros, sino ayudarnos a pensar mejor.»', '“AI should not do our thinking for us. It should make us better at it.”'),
    'Erst der Ablauf.': ('Primero el proceso.', 'First the workflow.'),
    'Dann das Werkzeug.': ('Después la herramienta.', 'Then the tool.'),
    'Arbeitsproben.': ('Muestras de trabajo.', 'Work samples.'),
    'Zum Ausprobieren.': ('Para probar.', 'Ready to try.'),
    'Referenzen aus Unternehmen kann ich noch nicht zeigen, Berning AI ist im Aufbau. Diese Arbeiten können Sie selbst ausprobieren.': ('Todavía no puedo mostrar referencias de empresas, Berning AI está en fase de creación. Estos trabajos los puede probar usted mismo (en alemán).', 'I cannot show company references yet, Berning AI is still being set up. You can try these projects yourself (in German).'),
    'Lehrkraft-Ansicht der Berufssprachkurs-App mit Lernstand der Teilnehmenden': ('Vista del docente de la aplicación de alemán profesional con el progreso de los participantes', 'Teacher view of the vocational German app showing learners’ progress'),
    'Berufssprachkurs-App': ('App de alemán profesional', 'Vocational German app'),
    'Trainiert Fachwortschatz und Prüfung, mit Rollenspielen durch KI.': ('Entrena vocabulario profesional y el examen, con juegos de rol con IA.', 'Trains specialist vocabulary and exam skills, with AI role plays.'),
    'Demo öffnen': ('Abrir demo', 'Open demo'),
    'Startseite des sokratischen KI-Lernbegleiters': ('Página inicial del acompañante de aprendizaje socrático con IA', 'Home page of the Socratic AI learning companion'),
    'KI-Lernbegleiter': ('Acompañante de aprendizaje con IA', 'AI learning companion'),
    'Prototyp, der Fragen stellt, statt fertige Antworten zu geben.': ('Prototipo que hace preguntas en lugar de dar respuestas hechas.', 'Prototype that asks questions instead of giving ready-made answers.'),
    'Prototyp öffnen': ('Abrir prototipo', 'Open prototype'),
    'Bildschirm des Ref-Manager-Prototyps mit Beispieldaten': ('Pantalla del prototipo Ref-Manager con datos de ejemplo', 'Screen of the Ref-Manager prototype with sample data'),
    'Prototyp, mit dem Lehrkräfte im Referendariat Stunden planen.': ('Prototipo para que los docentes en prácticas planifiquen sus clases.', 'Prototype for trainee teachers to plan their lessons.'),
    'Häufige Fragen.': ('Preguntas frecuentes.', 'Frequently asked questions.'),
    'Kurze Antworten.': ('Respuestas breves.', 'Short answers.'),
    'Ihre Frage ist nicht dabei?': ('¿No encuentra su pregunta?', 'Your question is not here?'),
    'Schreiben Sie mir': ('Escríbame', 'Write to me'),
    'Was kostet der Potenzialcheck?': ('¿Cuánto cuesta el análisis de potencial?', 'How much does the potential check cost?'),
    'Das Erstgespräch ist kostenlos und unverbindlich. Der Potenzialcheck kostet 290 € für einen Arbeitsablauf, online durchgeführt, gemäß § 19 UStG ohne Umsatzsteuer.': ('La primera conversación es gratuita y sin compromiso. El análisis de potencial cuesta 290 € por un proceso de trabajo, realizado en línea, sin IVA según el § 19 de la ley alemana del IVA (UStG).', 'The initial call is free and without obligation. The potential check costs €290 for one workflow, carried out online, without VAT under section 19 of the German VAT Act (UStG).'),
    'Müssen wir schon KI nutzen?': ('¿Tenemos que usar ya la IA?', 'Do we already need to use AI?'),
    'Nein. Wichtig ist nur eine Aufgabe, die regelmäßig vorkommt, und eine Person, die sie gut kennt.': ('No. Solo hace falta una tarea que se repita con regularidad y una persona que la conozca bien.', 'No. All you need is a task that comes up regularly and a person who knows it well.'),
    'Was passiert mit unseren Daten?': ('¿Qué pasa con nuestros datos?', 'What happens to our data?'),
    'Für die Analyse genügt der Ablauf, dazu Beispielmaterial ohne Kunden- oder Personendaten. Bevor eine KI-Anwendung mit echten Daten arbeitet, müssen Datenschutz und Zuständigkeiten bei Ihnen geklärt sein. Eine Rechtsberatung biete ich nicht an.': ('Para el análisis basta con el proceso y material de ejemplo sin datos personales ni de clientes. Antes de que una aplicación de IA trabaje con datos reales, la protección de datos y las responsabilidades deben estar aclaradas en su organización. No ofrezco asesoramiento jurídico.', 'For the analysis, the workflow and sample material without customer or personal data are enough. Before an AI application works with real data, data protection and responsibilities must be settled in your organisation. I do not offer legal advice.'),
    'Und wenn sich KI nicht lohnt?': ('¿Y si la IA no vale la pena?', 'And if AI is not worth it?'),
    'Dann sage ich Ihnen das und nenne die Gründe. Oft zeigt die Analyse trotzdem, wo sich der Ablauf ohne KI vereinfachen lässt.': ('Entonces se lo digo y le explico los motivos. A menudo el análisis muestra, aun así, dónde se puede simplificar el proceso sin IA.', 'Then I tell you so and give the reasons. Often the analysis still shows where the workflow can be simplified without AI.'),
    'Wo arbeiten Sie?': ('¿Dónde trabaja?', 'Where do you work?'),
    'Im Emsland, in der Grafschaft Bentheim, im Raum Osnabrück und bundesweit online.': ('En Emsland, en la Grafschaft Bentheim, en la zona de Osnabrück y en línea en toda Alemania.', 'In Emsland, in the County of Bentheim, in the Osnabrück area and online throughout Germany.'),
    'Welche Aufgabe kostet Sie Zeit?': ('¿Qué tarea le quita tiempo?', 'Which task takes up your time?'),
    'Erzählen Sie mir davon.': ('Cuéntemelo.', 'Tell me about it.'),
    'Ich melde mich innerhalb von drei Werktagen. Das Gespräch dauert etwa 30 Minuten und ist unverbindlich.': ('Le respondo en un plazo de tres días laborables. La conversación dura unos 30 minutos y es sin compromiso.', 'I will get back to you within three working days. The call takes about 30 minutes and is without obligation.'),
    'Angebot': ('Oferta', 'Services'),
    'Prozessoptimierung': ('Optimización de procesos (en alemán)', 'Process optimisation (in German)'),
    'Agenten &amp; Automatisierung': ('Agentes y automatización (en alemán)', 'Agents and automation (in German)'),
    'Schulungen &amp; Bildung': ('Formación y educación (en alemán)', 'Training and education (in German)'),
    'Über mich': ('Sobre mí', 'About me'),
}


def build_start(idx: int, folder: str) -> None:
    out = (ROOT / "index.html").read_text(encoding="utf-8")
    for row in START_RAW:
        if row[0] not in out:
            raise SystemExit(f"[{folder}/ Startseite] nicht gefunden: {row[0][:80]!r}")
        out = out.replace(row[0], row[idx] if len(row) > 2 else row[1])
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
    body = re.sub(r'\b(aria-label|alt|title|data-l)="([^"]+)"', attr, body)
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
        out = out.replace(row[0], row[idx] if len(row) > 2 else row[1])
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
