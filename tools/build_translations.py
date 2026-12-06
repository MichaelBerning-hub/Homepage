#!/usr/bin/env python3
"""Erzeugt es/index.html und en/index.html aus der deutschen index.html.

Die deutsche Seite ist die Quelle. Nach jeder Änderung an index.html:
    python3 tools/build_translations.py

Übersetzt wird Textstück für Textstück: jeder Text zwischen zwei Tags und
die Attribute content, aria-label, alt und title. Ein Textstück wird nur
ersetzt, wenn es genau so in TEXT steht. Fehlt ein deutsches Textstück in
TEXT (und in GLEICH), bricht das Skript ab und listet alle fehlenden auf.
Dann die Übersetzung in TEXT ergänzen.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "index.html").read_text(encoding="utf-8")

# Feste Ersetzungen am Seitengerüst: (Deutsch, Spanisch, Englisch).
# Jeder deutsche Text muss genau so in index.html vorkommen.
STRUKTUR = [
    ('<html lang="de">', '<html lang="es">', '<html lang="en">'),
    ('<div class="lang" aria-label="Sprache"><a href="./" aria-current="true">DE</a><a href="es/" lang="es" hreflang="es">ES</a><a href="en/" lang="en" hreflang="en">EN</a></div>',
     '<div class="lang" aria-label="Idioma"><a href="../" lang="de" hreflang="de">DE</a><a href="./" aria-current="true">ES</a><a href="../en/" lang="en" hreflang="en">EN</a></div>',
     '<div class="lang" aria-label="Language"><a href="../" lang="de" hreflang="de">DE</a><a href="../es/" lang="es" hreflang="es">ES</a><a href="./" aria-current="true">EN</a></div>'),
    ('<link rel="canonical" href="https://berningai.com/">', '<link rel="canonical" href="https://berningai.com/es/">', '<link rel="canonical" href="https://berningai.com/en/">'),
    ('<meta property="og:url" content="https://berningai.com/">', '<meta property="og:url" content="https://berningai.com/es/">', '<meta property="og:url" content="https://berningai.com/en/">'),
    ('<meta property="og:locale" content="de_DE">', '<meta property="og:locale" content="es_ES">', '<meta property="og:locale" content="en_GB">'),
    # Seiten, die es übersetzt gibt
    ('href="/lernwirksam/"', 'href="/lernwirksam/es/"', 'href="/lernwirksam/en/"'),
    ('href="/quellen/"', 'href="/quellen/es/"', 'href="/quellen/en/"'),
    # Lebenslauf je Sprache
    ('/lebenslauf_michael_berning.pdf?v=20261130', '/cv_michael_berning_en.pdf?v=20261130', '/cv_michael_berning_en.pdf?v=20261130'),
]

# Textstücke, die in allen Sprachen gleich bleiben
GLEICH = {
    "DE", "ES", "EN", "MB", "X", "in", "PDF", "Demo", "LinkedIn", "Xing",
    "Michael Berning", "Berning AI", "Lernwirksam", "Learnings", "Ref-Manager",
    "LandYOUs", "Ökoambulanz", "Bio trifft Bot", "E-Learning", "Lingen (Ems)",
    "kontakt@michaelberning.com", "© 2026 Michael Berning · Lingen (Ems)",
    "width=device-width, initial-scale=1", "website", "de_DE",
}

# Deutsch: (Spanisch, Englisch)
TEXT = {
    # Kopf
    "Michael Berning – KI-Trainer &amp; Learning Designer für Bildung und Weiterbildung":
        ("Michael Berning – Formador en IA y Learning Designer para la educación y la formación continua",
         "Michael Berning – AI Trainer &amp; Learning Designer for Education and Professional Development"),
    "Michael Berning: KI-Trainer und Learning Designer für Bildung und Weiterbildung. Digitale Lernangebote, KI-Workshops und Bildungsprojekte. Lingen (Ems), remote und hybrid.":
        ("Michael Berning: formador en IA y Learning Designer para la educación y la formación continua. Ofertas de aprendizaje digitales, talleres de IA y proyectos educativos. Lingen (Ems), en remoto e híbrido.",
         "Michael Berning: AI trainer and learning designer for education and professional development. Digital learning offers, AI workshops and education projects. Lingen (Ems), remote and hybrid."),
    "Lernangebote digital und mit KI gestalten, Bildungsprojekte koordinieren, KI-Workshops durchführen.":
        ("Diseñar ofertas de aprendizaje digitales y con IA, coordinar proyectos educativos, impartir talleres de IA.",
         "Designing digital and AI-supported learning, coordinating education projects, running AI workshops."),
    "Sprache": ("Idioma", "Language"),
    "Michael Berning – zur Startseite": ("Michael Berning – a la página de inicio", "Michael Berning – to the home page"),
    "Hauptmenü": ("Menú principal", "Main menu"),
    "Menü öffnen": ("Abrir menú", "Open menu"),
    "E-Mail": ("Correo electrónico", "Email"),
    "Rechtliches": ("Aviso legal", "Legal"),
    "Nach oben": ("Volver arriba", "Back to top"),
    # Topbar und Navigation
    "Zum Inhalt springen": ("Ir al contenido", "Skip to content"),
    "Verfügbar für eine Festanstellung ab sofort": ("Disponible para un puesto fijo de inmediato", "Available for a permanent position now"),
    "· Lingen (Ems), remote &amp; hybrid": ("· Lingen (Ems), remoto e híbrido", "· Lingen (Ems), remote &amp; hybrid"),
    "Digitales Lernen · KI · Bildung": ("Aprendizaje digital · IA · Educación", "Digital Learning · AI · Education"),
    "Über mich": ("Sobre mí", "About me"),
    "Schwerpunkte": ("Áreas", "Focus areas"),
    "Projekte": ("Proyectos", "Projects"),
    "Intern": ("Área interna", "Internal"),
    "Lebenslauf": ("CV", "CV"),
    "Kontakt": ("Contacto", "Contact"),
    # Hero
    "· Lingen (Ems)": ("· Lingen (Ems)", "· Lingen (Ems)"),
    "KI-Trainer &amp; Learning Designer für Bildung und Weiterbildung":
        ("Formador en IA y Learning Designer para la educación y la formación continua",
         "AI Trainer &amp; Learning Designer for Education and Professional Development"),
    "Lernen gestalten.": ("Diseñar el aprendizaje.", "Designing learning."),
    "Mit": ("Con", "With"),
    "KI": ("IA", "AI"),
    "Für Menschen.": ("Para las personas.", "For people."),
    "Ich entwickle": ("Desarrollo", "I develop"),
    "digitale Lernangebote": ("ofertas de aprendizaje digitales", "digital learning offers"),
    ", koordiniere": (", coordino", ", coordinate"),
    "Bildungsprojekte": ("proyectos educativos", "education projects"),
    "und konzipiere": ("y diseño", "and design"),
    "KI-Workshops": ("talleres de IA", "AI workshops"),
    "– mit Erfahrung aus Schule, Hochschule und Erwachsenenbildung.":
        ("– con experiencia en la escuela, la universidad y la educación de adultos.",
         "– drawing on experience in schools, higher education and adult education."),
    "KI-Lernmodul ausprobieren": ("Probar el módulo de IA", "Try the AI learning module"),
    "Projekte ansehen": ("Ver proyectos", "View projects"),
    # 3D-Würfel
    "&amp; Lern-Apps": ("y apps de aprendizaje", "&amp; learning apps"),
    "DaF · DaZ": ("Alemán L2", "German L2"),
    "Instructional": ("Instructional", "Instructional"),
    "Design": ("Design", "Design"),
    "Redaktion": ("Edición", "Editing"),
    "Schulmaterial": ("Material escolar", "School materials"),
    "Workshops": ("Talleres", "Workshops"),
    "Scrollen ↓": ("Desplazar ↓", "Scroll ↓"),
    # Auf einen Blick
    "Auf einen Blick für Recruiter": ("De un vistazo para recruiters", "At a glance for recruiters"),
    "Zielrollen": ("Puestos objetivo", "Target roles"),
    "Schwerpunkt:": ("Enfoque:", "Focus:"),
    "KI-Training &amp; Learning Design für Bildung und Weiterbildung ·":
        ("formación en IA y Learning Design para la educación y la formación continua ·",
         "AI training &amp; learning design for education and professional development ·"),
    "auch:": ("también:", "also:"),
    "Digitales Bildungsmanagement, Bildungsprojektkoordination":
        ("gestión educativa digital, coordinación de proyectos educativos",
         "digital education management, education project coordination"),
    "Verfügbarkeit": ("Disponibilidad", "Availability"),
    "Festanstellung, ab sofort": ("Puesto fijo, de inmediato", "Permanent position, available now"),
    "Arbeitsort": ("Lugar de trabajo", "Location"),
    "Lingen (Ems) und Umgebung, remote deutschlandweit, hybrid in Großstädten nach Absprache":
        ("Lingen (Ems) y alrededores, en remoto en toda Alemania, híbrido en grandes ciudades previo acuerdo",
         "Lingen (Ems) and surrounding area, remote across Germany, hybrid in larger cities by arrangement"),
    "Abschlüsse": ("Titulaciones", "Qualifications"),
    "M.Ed. Biologie &amp; Spanisch · BAMF-zugelassener Dozent DaF/DaZ · IHK-Lehrgang KI-Manager (Abschluss Januar 2027)":
        ("M.Ed. Biología y Español · Docente de alemán como lengua extranjera acreditado por la BAMF · Curso IHK de AI Manager (finaliza en enero de 2027)",
         "M.Ed. Biology &amp; Spanish · BAMF-approved teacher of German as a second language · IHK course AI Manager (completion January 2027)"),
    "Sprachen": ("Idiomas", "Languages"),
    "Deutsch (Muttersprache), Spanisch C1, Englisch B2":
        ("Alemán (lengua materna), español C1, inglés B2", "German (native), Spanish C1, English B2"),
    "Lebenslauf (PDF)": ("CV (PDF)", "CV (PDF)"),
    "Kontakt aufnehmen": ("Contactar", "Get in touch"),
    # Über mich
    "Ich bin Master of Education in Biologie und Spanisch und arbeite seit 2016 in der Bildung: mit Unterrichtspraxis an Gymnasien, als Vertretungslehrkraft an einer Oberschule, als wissenschaftlicher Mitarbeiter in der Biologiedidaktik an den Universitäten Halle und Bremen und in der Erwachsenenbildung.":
        ("Tengo un Master of Education en Biología y Español y trabajo en educación desde 2016: con práctica docente en institutos de bachillerato, como profesor sustituto en una escuela secundaria, como investigador en didáctica de la biología en las universidades de Halle y Bremen y en la educación de adultos.",
         "I hold a Master of Education in Biology and Spanish and have worked in education since 2016: teaching practice at grammar schools, as a substitute teacher at a secondary school, as a research associate in biology education at the universities of Halle and Bremen, and in adult education."),
    "Im November 2026 habe ich den IHK-Zertifikatslehrgang KI-Manager besucht, den ich im Januar 2027 abschließe. KI nutze ich jeden Tag: Mit ChatGPT, Claude und Claude Code entwickle ich Lernmaterial und eigene Lern-Apps, zum Beispiel die Berufssprachkurs-App mit KI-Rollenspielen.":
        ("En noviembre de 2026 cursé el curso certificado IHK de AI Manager, que finalizo en enero de 2027. Uso la IA a diario: con ChatGPT, Claude y Claude Code desarrollo material didáctico y apps de aprendizaje propias, por ejemplo la app para cursos de alemán profesional con juegos de rol con IA.",
         "In November 2026 I attended the IHK certificate course AI Manager, which I will complete in January 2027. I use AI every day: with ChatGPT, Claude and Claude Code I develop learning materials and my own learning apps, for example the job-related German course app with AI role plays."),
    "Ich lebe in Lingen (Ems) und engagiere mich ehrenamtlich in der Integrationshilfe für Zugewanderte.":
        ("Vivo en Lingen (Ems) y colaboro como voluntario en la integración de personas migrantes.",
         "I live in Lingen (Ems) and volunteer in integration support for immigrants."),
    # Schwerpunkte
    "Bildung trifft KI": ("La educación se encuentra con la IA", "Education meets AI"),
    "BAMF-Dozent, Bildungskoordinator und Entwickler von Lernangeboten – mit einem klaren Prinzip: KI ist Werkzeug, kein Ersatz.":
        ("Docente BAMF, coordinador educativo y desarrollador de ofertas de aprendizaje, con un principio claro: la IA es una herramienta, no un sustituto.",
         "BAMF teacher, education coordinator and developer of learning offers – with one clear principle: AI is a tool, not a replacement."),
    "Jeder KI-Inhalt wird fachlich und didaktisch geprüft, bevor Lernende ihn sehen.":
        ("Todo contenido generado con IA se revisa en cuanto a contenido y didáctica antes de que lo vean los alumnos.",
         "Every piece of AI-generated content is checked for accuracy and teaching quality before learners see it."),
    "KI-Training &amp; Workshops": ("Formación en IA y talleres", "AI training &amp; workshops"),
    "KI-Kompetenz für Teams in Unternehmen und Bildungseinrichtungen: erst absichern, dann einsetzen – Kompetenz statt bloßer Teilnahme. Nebenberuflich als Berning AI (im Aufbau), vereinbar mit einer Festanstellung.":
        ("Competencia en IA para equipos de empresas e instituciones educativas: primero asegurar, luego usar; competencia en lugar de mera asistencia. Como actividad secundaria bajo el nombre Berning AI (en desarrollo), compatible con un puesto fijo.",
         "AI literacy for teams in companies and education institutions: secure first, then deploy – competence rather than mere attendance. Part-time as Berning AI (in development), compatible with a permanent position."),
    "KI-Kompetenz": ("Competencia en IA", "AI literacy"),
    "Learning Design &amp; digitale Lernangebote": ("Learning Design y aprendizaje digital", "Learning design &amp; digital learning"),
    "Lernmodule, Lern-Apps und Unterrichtsmaterial – vom Lernproblem aus gedacht, KI-gestützt erstellt und fachlich geprüft.":
        ("Módulos y apps de aprendizaje y material didáctico: pensados desde el problema de aprendizaje, creados con apoyo de IA y revisados en cuanto a contenido.",
         "Learning modules, learning apps and teaching materials – designed from the learning problem, created with AI support and checked for accuracy."),
    "Meine Learnings": ("Mis Learnings", "My Learnings"),
    "Bildungsmanagement &amp; DaF/DaZ": ("Gestión educativa y alemán como lengua extranjera", "Education management &amp; German as a second language"),
    "Sprach- und Qualifizierungskurse nach BAMF-Vorgaben koordiniert und als BAMF-zugelassener Dozent unterrichtet, auch live online.":
        ("He coordinado cursos de idiomas y de cualificación según las normas de la BAMF y he impartido clases como docente acreditado por la BAMF, también en directo en línea.",
         "Coordinated language and qualification courses to BAMF requirements and taught as a BAMF-approved teacher, including live online."),
    "Fallbeispiel": ("Caso práctico", "Case study"),
    # Projekte
    "Projekte &amp; Lernangebote": ("Proyectos y ofertas de aprendizaje", "Projects &amp; learning offers"),
    "Bei jedem Eintrag steht, was": ("En cada entrada se indica", "Each entry shows what"),
    "meine Rolle": ("mi papel", "my role"),
    "war.": ("en el proyecto.", "was."),
    "Eigenes Angebot · im Aufbau · 2026": ("Oferta propia · en desarrollo · 2026", "Own offer · in development · 2026"),
    "Praxisnahe KI-Workshops für Unternehmen, Bildungsträger und Organisationen: von KI für Einsteiger über KI-Kompetenz nach Art. 4 der EU-KI-Verordnung bis zu KI-Champions im Team. Gearbeitet wird mit Aufgaben, die die Teilnehmenden aus ihrem Arbeitsalltag mitbringen.":
        ("Talleres prácticos de IA para empresas, centros de formación y organizaciones: desde IA para principiantes y la competencia en IA según el art. 4 del Reglamento europeo de IA hasta AI Champions en el equipo. Se trabaja con tareas que los participantes traen de su trabajo diario.",
         "Practical AI workshops for companies, education providers and organisations: from AI for beginners and AI literacy under Art. 4 of the EU AI Act to AI champions in the team. Participants work on tasks from their own daily work."),
    "Meine Rolle:": ("Mi papel:", "My role:"),
    "Konzept, Workshop-Formate, Folien und Arbeitsblätter": ("Concepto, formatos de taller, diapositivas y fichas de trabajo", "Concept, workshop formats, slides and worksheets"),
    "Zur Seite": ("Ir a la página (en alemán)", "Go to page (German)"),
    "Workshop-Formate": ("Formatos de taller (PDF, en alemán)", "Workshop formats (PDF, German)"),
    "Konzept": ("Concepto", "Concept"),
    "Eigene Apps · online &amp; Prototyp": ("Apps propias · en línea y prototipo", "Own apps · online &amp; prototype"),
    "Lern-Apps für BAMF-Sprachkurse": ("Apps para cursos de idiomas de la BAMF", "Learning Apps for BAMF Language Courses"),
    "Berufssprachkurs-App mit Fachwortschatz, Redemitteln, DTB-Training und KI-Rollenspielen; Integrationskurs-App (A1–B1, DTZ, „Leben in Deutschland“). Lehrkräfte sehen den Lernstand.":
        ("App para cursos de alemán profesional con vocabulario técnico, expresiones útiles, entrenamiento para el DTB y juegos de rol con IA; app para cursos de integración (A1–B1, DTZ, «Vivir en Alemania»). El profesorado ve el progreso.",
         "Job-related German course app with specialist vocabulary, useful phrases, DTB exam training and AI role plays; integration course app (A1–B1, DTZ, “Living in Germany”). Teachers can see learners’ progress."),
    "Idee, Konzept, Umsetzung mit KI-Coding-Werkzeugen": ("Idea, concepto, desarrollo con herramientas de programación con IA", "Idea, concept, built with AI coding tools"),
    "Integrationskurs": ("Curso de integración", "Integration course"),
    "Präsentation": ("Presentación", "Presentation"),
    "Eigene App · Prototyp online · 2026": ("App propia · prototipo en línea · 2026", "Own app · prototype online · 2026"),
    "Web-App für Referendar:innen, seit Dezember 2026 als Prototyp online, Pilotnutzung in Vorbereitung: Reihen und Stunden planen, Arbeitsblätter in drei Niveaus, Unterrichtsbesuche Schritt für Schritt bis zum Langentwurf, Export als Word-Datei. Die KI begründet jeden Vorschlag mit „Warum so?“ und nennt nur Quellen, die die Nutzer:innen selbst hinterlegt haben. Lehrpläne werden verlinkt, nicht kopiert. Läuft kostenlos auf Cloudflare; Zugang nur mit Einladung. Die Demo zeigt die Oberfläche mit Beispieldaten.":
        ("Aplicación web para docentes en prácticas, prototipo en línea desde diciembre de 2026, uso piloto en preparación: planificar unidades y clases, fichas en tres niveles, visitas de clase paso a paso hasta la planificación detallada, exportación a Word. La IA justifica cada propuesta con «¿Por qué así?» y solo cita fuentes que los propios usuarios han añadido. Los currículos se enlazan, no se copian. Funciona gratis en Cloudflare; acceso solo por invitación. La demo muestra la interfaz con datos de ejemplo.",
         "Web app for trainee teachers, online as a prototype since December 2026, pilot use in preparation: plan units and lessons, worksheets at three levels, lesson observations step by step up to the full lesson plan, export as a Word file. The AI justifies every suggestion with “Why this way?” and only cites sources the users have added themselves. Curricula are linked, not copied. Runs free of charge on Cloudflare; access by invitation only. The demo shows the interface with sample data."),
    "Demo ansehen": ("Ver demo", "View demo"),
    "Weitere Projekte anzeigen (2)": ("Mostrar más proyectos (2)", "Show more projects (2)"),
    "Prototyp": ("Prototipo", "Prototype"),
    "Sokratischer KI-Lernbegleiter": ("Acompañante socrático de IA", "Socratic AI Learning Companion"),
    "Vermittelt KI-Nutzung über Fragen statt fertiger Antworten. Ohne Anmeldung nutzbar.":
        ("Enseña a usar la IA mediante preguntas en lugar de respuestas hechas. Se puede usar sin registrarse.",
         "Teaches AI use through questions instead of ready-made answers. No sign-up needed."),
    "Konzept und Prototyp": ("Concepto y prototipo", "Concept and prototype"),
    "Ausprobieren": ("Probar", "Try it"),
    "Fallbeispiel · LEB Lingen · 2023–2025": ("Caso práctico · LEB Lingen · 2023–2025", "Case study · LEB Lingen · 2023–2025"),
    "Sprachkurse für Erwachsene koordinieren": ("Coordinar cursos de idiomas para adultos", "Coordinating Language Courses for Adults"),
    "Sprach- und Qualifizierungsangebote nach BAMF-Vorgaben organisiert, mit Dozent:innen und Partnern abgestimmt, Interessierte beraten und Kurse verwaltet. Ab Mai 2024 selbst als BAMF-Lehrkraft unterrichtet, auch live online.":
        ("Organicé ofertas de idiomas y de cualificación según las normas de la BAMF, me coordiné con docentes y socios, asesoré a interesados y gestioné cursos. Desde mayo de 2024 también impartí clases como docente BAMF, incluso en directo en línea.",
         "Organised language and qualification courses to BAMF requirements, coordinated with teachers and partners, advised prospective learners and managed courses. From May 2024 also taught as a BAMF teacher, including live online."),
    "Bildungskoordinator und BAMF-Dozent DaF/DaZ": ("Coordinador educativo y docente BAMF de alemán como lengua extranjera", "Education coordinator and BAMF teacher of German as a second language"),
    "Lernangebote": ("Ofertas de aprendizaje", "Learning offers"),
    "Ratgeber · kostenlos · 2026": ("Guía · gratuita · 2026", "Guide · free · 2026"),
    "Einstieg in KI für Biologielehrkräfte: Grundlagen, Datenschutz, gute Prompts und drei Unterrichtsskizzen, jedes Kapitel mit Praxisbeispiel.":
        ("Introducción a la IA para docentes de biología: fundamentos, protección de datos, buenos prompts y tres esbozos de clase, cada capítulo con un ejemplo práctico (en alemán).",
         "Getting started with AI for biology teachers: basics, data protection, good prompts and three lesson outlines, each chapter with a practical example (in German)."),
    "Konzept und Text": ("Concepto y texto", "Concept and text"),
    "Lesen": ("Leer", "Read"),
    "KI-fit in 10 Schritten": ("En forma con la IA en 10 pasos", "AI-ready in 10 steps"),
    "Lernpfad für Lehrkräfte, Dozierende und Kursleitende ohne Vorwissen: von den Grundlagen über Prompts, Prüfen und Datenschutz bis zum Einsatz im Unterricht. Jeder Schritt mit Beispiel und Praxisaufgabe.":
        ("Itinerario para docentes y formadores sin conocimientos previos: de los fundamentos a los prompts, la verificación y la protección de datos hasta el uso en clase. Cada paso con ejemplo y tarea práctica (en alemán).",
         "Learning path for teachers, lecturers and course leaders with no prior knowledge: from the basics through prompts, checking and data protection to classroom use. Each step with an example and a practical task (in German)."),
    "PDF öffnen (12 MB)": ("Abrir PDF (12 MB)", "Open PDF (12 MB)"),
    "E-Learning · Personalentwicklung": ("E-learning · Desarrollo de personal", "E-learning · Staff development"),
    "KI sicher im Arbeitsalltag nutzen": ("Usar la IA con seguridad en el trabajo", "Using AI safely at work"),
    "Klickbares Lernmodul für Mitarbeitende (ca. 12 Min.): Daten-Ampel, Praxisfall mit Entscheidungen, Prompt-Werkstatt, Wissenscheck. Bezug: KI-Kompetenzpflicht nach Art. 4 EU AI Act.":
        ("Módulo interactivo para empleados (aprox. 12 min): semáforo de datos, caso práctico con decisiones, taller de prompts, test de conocimientos. Referencia: obligación de competencia en IA según el art. 4 del Reglamento europeo de IA.",
         "Interactive learning module for employees (approx. 12 min.): data traffic light, practice case with decisions, prompt workshop, knowledge check. Reference: AI literacy obligation under Art. 4 EU AI Act."),
    "Konzept, Lernziele, Szenarien, Umsetzung": ("Concepto, objetivos de aprendizaje, escenarios, desarrollo", "Concept, learning objectives, scenarios, implementation"),
    "Weitere Lernangebote anzeigen (7)": ("Mostrar más ofertas de aprendizaje (7)", "Show more learning offers (7)"),
    "Lernmodul · 2026": ("Módulo de aprendizaje · 2026", "Learning module · 2026"),
    "Diskret am Praxisempfang": ("Discreción en la recepción médica", "Discretion at the Practice Reception"),
    "Interaktives Modul zu Datenschutz und Schweigepflicht für Praxispersonal: fünf Schritte, Quiz, Moodle-Plan.":
        ("Módulo interactivo sobre protección de datos y secreto profesional para el personal de consultas médicas: cinco pasos, cuestionario, plan para Moodle.",
         "Interactive module on data protection and confidentiality for medical practice staff: five steps, quiz, Moodle plan."),
    "Konzept, Lernziele, Inhalte, Didaktik": ("Concepto, objetivos de aprendizaje, contenidos, didáctica", "Concept, learning objectives, content, didactics"),
    "Ansehen": ("Ver", "View"),
    "Fortbildung · 90 Min.": ("Formación · 90 min", "Training · 90 min."),
    "Prompt-Werkstatt für Lehrende": ("Taller de prompts para docentes", "Prompt Workshop for Teachers"),
    "Prompt-Design mit ACTION+, Meta-Prompting und sokratischen Fragen.":
        ("Diseño de prompts con ACTION+, meta-prompting y preguntas socráticas.",
         "Prompt design with ACTION+, meta-prompting and Socratic questions."),
    "Übung · Lernwirksam": ("Ejercicio · Lernwirksam", "Exercise · Lernwirksam"),
    "KI-Feedback beurteilen": ("Evaluar el feedback de la IA", "Assessing AI Feedback"),
    "Übung für Deutschlehrkräfte: KI-Feedback auf eine fiktive Bewerbung vergleichen und bewerten.":
        ("Ejercicio para docentes de alemán: comparar y evaluar el feedback de la IA sobre una solicitud de empleo ficticia.",
         "Exercise for German teachers: compare and assess AI feedback on a fictitious job application."),
    "Lernziel, Fälle, Kriterien, Transferaufgabe": ("Objetivo de aprendizaje, casos, criterios, tarea de transferencia", "Learning objective, cases, criteria, transfer task"),
    "Unterrichtseinheit": ("Unidad didáctica", "Teaching unit"),
    "Erst sprechen, dann schreiben": ("Primero hablar, luego escribir", "Speak First, Then Write"),
    "Einheit für einen Integrationskurs (A1–B1): mündliche Planung in Paaren, Redemittel nach Niveau, Partnerfeedback – KI als Feedback, nicht als Ghostwriter.":
        ("Unidad para un curso de integración (A1–B1): planificación oral en parejas, expresiones según el nivel, feedback entre compañeros; la IA como feedback, no como escritor fantasma.",
         "Unit for an integration course (A1–B1): oral planning in pairs, phrases by level, peer feedback – AI as feedback, not as a ghostwriter."),
    "eigene Einheit, konzipiert und im Kurs unterrichtet": ("unidad propia, diseñada e impartida en el curso", "own unit, designed and taught in the course"),
    "PDF (Englisch)": ("PDF (inglés)", "PDF (English)"),
    "Handreichung · 2026": ("Guía didáctica · 2026", "Handout · 2026"),
    "KI im Unterricht vorbereiten": ("Preparar clases con IA", "Preparing Lessons with AI"),
    "Leitfaden: ChatGPT und Claude kombinieren – eine KI entwirft, die andere prüft. Mit Prompt-Formel, Checkliste und Datenschutz-Hinweisen.":
        ("Guía: combinar ChatGPT y Claude; una IA redacta y la otra revisa. Con fórmula de prompt, lista de control e indicaciones sobre protección de datos (en alemán).",
         "Guide: combining ChatGPT and Claude – one AI drafts, the other checks. With a prompt formula, checklist and data protection notes (in German)."),
    "eigene Handreichung, Inhalt und Gestaltung": ("guía propia, contenido y diseño", "own handout, content and design"),
    "PDF öffnen": ("Abrir PDF", "Open PDF"),
    "Schulprojekt · 2018 / 2026": ("Proyecto escolar · 2018 / 2026", "School project · 2018 / 2026"),
    "Schüler:innen werden zu „Öko-Sanitätern“ und fördern die biologische Vielfalt an ihrer Schule. Handreichung in Version 2.0 (2026): drei Module für die Klassen 7–10, mit Wahl- und Oberstufenmodul fünf Module bis Klasse 13.":
        ("Los alumnos se convierten en «eco-sanitarios» y fomentan la biodiversidad en su escuela. Guía en versión 2.0 (2026): tres módulos para los cursos 7.º a 10.º y, con los módulos optativo y de bachillerato, cinco módulos hasta el curso 13.º.",
         "Students become “eco-paramedics” and promote biodiversity at their school. Handout version 2.0 (2026): three modules for years 7–10, and with the elective and upper-secondary modules five modules up to year 13."),
    "Konzept und Handreichung (2018), 2026 überarbeitet; Selbstlernmodul als Prototyp (2026)":
        ("Concepto y guía (2018), revisados en 2026; módulo de autoaprendizaje como prototipo (2026)",
         "Concept and handout (2018), revised in 2026; self-study module as a prototype (2026)"),
    "Zum Projekt": ("Al proyecto", "To the project"),
    "Selbstlernmodul": ("Módulo de autoaprendizaje", "Self-study module"),
    "Klett MINT · 2016": ("Klett MINT · 2016", "Klett MINT · 2016"),
    "Lernspiel von UFZ und Universität Halle zur Landnutzung.":
        ("Juego educativo del UFZ y la Universidad de Halle sobre el uso del suelo.",
         "Educational game on land use by the UFZ and the University of Halle."),
    "Mitautor des Lehrerhandbuchs": ("Coautor del manual del profesorado", "Co-author of the teacher’s handbook"),
    "Material": ("Material", "Materials"),
    "Alle Lernangebote auf Lernwirksam": ("Todas las ofertas en Lernwirksam", "All learning offers on Lernwirksam"),
    # Leitsatz und Kontakt
    "KI als Werkzeug. Nicht als Ersatz.": ("La IA como herramienta. No como sustituto.", "AI as a tool. Not a replacement."),
    "Lassen Sie uns sprechen.": ("Hablemos.", "Let’s talk."),
    "Offen für Stellen in und um Lingen (Ems), Remote-Stellen deutschlandweit und – nach Absprache – hybride Stellen in Großstädten. Ebenso für Gespräche über digitales Lernen und KI in der Bildung.":
        ("Abierto a puestos en Lingen (Ems) y alrededores, puestos remotos en toda Alemania y, previo acuerdo, puestos híbridos en grandes ciudades. También a conversaciones sobre aprendizaje digital e IA en la educación.",
         "Open to positions in and around Lingen (Ems), remote positions across Germany and – by arrangement – hybrid positions in larger cities. Also happy to talk about digital learning and AI in education."),
    "E-Mail schreiben": ("Escribir un correo", "Send an email"),
    # Fußzeile
    "Digitales Bildungsmanagement, Bildungsprojekte und KI-Workshops aus Lingen (Ems).":
        ("Gestión educativa digital, proyectos educativos y talleres de IA desde Lingen (Ems).",
         "Digital education management, education projects and AI workshops from Lingen (Ems)."),
    "Profil": ("Perfil", "Profile"),
    "Angebote": ("Ofertas", "Offers"),
    "Berufssprachkurs-App": ("App de alemán profesional", "Job-related German app"),
    "Links &amp; Quellen": ("Enlaces y fuentes", "Links &amp; sources"),
    "Impressum": ("Aviso legal (Impressum)", "Legal notice (Impressum)"),
    "Datenschutz": ("Privacidad", "Privacy"),
}

ATTR = ("content", "aria-label", "alt", "title", "placeholder")
_TEXT_RE = re.compile(r">([^<]+)<")
_ATTR_RE = re.compile(r'\b(' + "|".join(ATTR) + r')="([^"]*)"')
_SKIP_RE = re.compile(r"<(script|style)\b.*?</\1>", re.S)


def _deutsch(s: str) -> bool:
    return bool(re.search(r"[A-Za-zÄÖÜäöüß]", s))


def _bereiche(html: str):
    """Teilt die Seite in (übersetzbar?, Stück) – Skripte und Styles bleiben unberührt."""
    pos = 0
    for m in _SKIP_RE.finditer(html):
        yield True, html[pos:m.start()]
        yield False, m.group(0)
        pos = m.end()
    yield True, html[pos:]


def fehlende(html: str) -> list:
    miss = []
    for ok, part in _bereiche(html):
        if not ok:
            continue
        found = [m.group(1).strip() for m in _TEXT_RE.finditer(part)]
        found += [m.group(2).strip() for m in _ATTR_RE.finditer(part)]
        for t in found:
            if t and _deutsch(t) and t not in TEXT and t not in GLEICH \
                    and not t.startswith(("http", "#", "/")) and t not in miss:
                miss.append(t)
    return miss


def build(idx: int, folder: str) -> None:
    out = SRC
    for row in STRUKTUR:
        if row[0] not in out:
            raise SystemExit(f"[{folder}] nicht gefunden: {row[0][:80]!r}")
        out = out.replace(row[0], row[idx])

    def text(m):
        raw = m.group(1)
        key = raw.strip()
        if key in TEXT:
            lead = raw[:len(raw) - len(raw.lstrip())]
            trail = raw[len(raw.rstrip()):]
            return ">" + lead + TEXT[key][idx - 1] + trail + "<"
        return m.group(0)

    def attr(m):
        key = m.group(2).strip()
        if key in TEXT:
            return f'{m.group(1)}="{TEXT[key][idx - 1]}"'
        return m.group(0)

    parts = []
    for ok, part in _bereiche(out):
        if ok:
            part = _TEXT_RE.sub(text, part)
            part = _ATTR_RE.sub(attr, part)
        parts.append(part)
    out = "".join(parts)
    path = ROOT / folder / "index.html"
    path.parent.mkdir(exist_ok=True)
    path.write_text(out, encoding="utf-8")
    print("geschrieben:", path.relative_to(ROOT))


if __name__ == "__main__":
    miss = fehlende(SRC)
    if miss:
        print("Ohne Übersetzung (in TEXT oder GLEICH ergänzen):", file=sys.stderr)
        for t in miss:
            print("  -", t, file=sys.stderr)
        raise SystemExit(1)
    build(1, "es")
    build(2, "en")
