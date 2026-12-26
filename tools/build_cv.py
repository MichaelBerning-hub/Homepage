#!/usr/bin/env python3
"""Erzeugt die drei öffentlichen Lebensläufe (DE, EN, ES) aus einer Quelle.

    python3 tools/build_cv.py

Braucht Google Chrome und die Schrift Carlito. Inhalte stehen in ROWS, je Eintrag (Deutsch, Englisch, Spanisch).
Alle drei Fassungen müssen dieselben Zeiträume und Rollen nennen wie die Bewerbungsunterlagen.
Nach einer Änderung das Datum STAND und die Versionsnummer ?v= der Links auf den Seiten anpassen.
"""
import html, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ("lebenslauf_michael_berning.pdf", "cv_michael_berning_en.pdf", "curriculum_michael_berning_es.pdf")
LANG = ("de", "en", "es")
STAND = ("Lebenslauf · Stand 26. Dezember 2026", "CV · as of 26 December 2026", "Currículum vítae · 26 de diciembre de 2026")
TITLE = ("Lebenslauf Michael Berning", "CV Michael Berning", "Currículum vítae Michael Berning")
PROFIL = ("berningai.com/profil", "berningai.com/en/profile", "berningai.com/es/perfil")
SUB = ("Learning Design · Erwachsenenbildung · KI in der Bildung", "Learning design · Adult education · AI in education",
       "Diseño de aprendizaje · Educación de adultos · IA en la educación")
S = "https://berningai.com"

# ("h", Überschrift) | ("p", Absatz) | ("r", Zeitraum, Titel, Ort, Text) | ("b", Stichwort, Text, Link oder None)
ROWS = [
 ("h", ("Profil", "Profile", "Perfil")),
 ("p", ("Master of Education in Biologie und Spanisch mit Erfahrung in Erwachsenenbildung, Kurskoordination, Schule und universitärer Lernkonzeption. "
        "Ich habe Erwachsene und Jugendliche unterrichtet, Kolleginnen und Kollegen bei ihrem Unterricht gecoacht und Material für andere Lehrende entwickelt. "
        "Heute entwickle ich Prototypen digitaler Lernmodule und Fortbildungskonzepte, auch zum Einsatz von KI.",
        "Educator (Master of Education, Biology and Spanish) with experience in adult education, course coordination, school teaching and university-based learning design. "
        "I have taught adults and teenagers, coached colleagues in their teaching and developed material for other educators. "
        "I currently develop digital learning module prototypes and professional development concepts, including on the use of AI.",
        "Máster en Educación (Biología y Español) con experiencia en educación de adultos, coordinación de cursos, enseñanza escolar y diseño de aprendizaje en la universidad. "
        "He dado clase a personas adultas y jóvenes, he acompañado a colegas en su práctica docente y he elaborado material para otros docentes. "
        "Actualmente desarrollo prototipos de módulos digitales y conceptos de formación, también sobre el uso de la IA.")),
 ("h", ("Erwachsenenbildung und Koordination", "Adult education and coordination", "Educación de adultos y coordinación")),
 ("r", "12/2023 – 04/2025",
  ("Bildungskoordinator, danach Lehrkraft für Deutsch als Zweitsprache", "Education Coordinator, then Teacher of German as a Second Language", "Coordinador educativo y, después, profesor de alemán como segunda lengua"),
  "Ländliche Erwachsenenbildung (LEB) in Niedersachsen e. V., Lingen",
  ("Ab 12/2023 Bildungskoordinator in Teilzeit: Teilnehmende gewonnen und beraten, öffentlich geförderte Kurse (BAMF) verwaltet, mit regionalen Partnern vernetzt. "
   "Ab 05/2024 Lehrkraft in Vollzeit: Sprach- und Integrationskurse für Erwachsene, A1 bis B2. Außerdem Kolleginnen und Kollegen beim Planen und Durchführen ihres Unterrichts gecoacht.",
   "From 12/2023 part-time education coordinator: recruited and advised participants, administered publicly funded courses (BAMF), networked with regional partners. "
   "From 05/2024 full-time teacher: language and integration courses for adults, A1–B2. Also coached colleagues in planning and delivering their lessons.",
   "Desde 12/2023, coordinador educativo a tiempo parcial: captación y orientación de participantes, administración de cursos con financiación pública (BAMF), contacto con entidades de la región. "
   "Desde 05/2024, profesor a tiempo completo: cursos de idioma y de integración para personas adultas, de A1 a B2. Además, acompañamiento a colegas en la planificación y realización de sus clases.")),
 ("h", ("Lernkonzeption und Bildungsforschung", "Learning design and educational research", "Diseño de aprendizaje e investigación educativa")),
 ("r", "2017 – 2019", ("Wissenschaftlicher Mitarbeiter, Biologiedidaktik", "Research Associate, Biology Education", "Investigador asistente, Didáctica de la Biología"),
  ("Universität Bremen und Wilhelm-Kaisen-Oberschule, Bremen", "University of Bremen and Wilhelm-Kaisen-Oberschule, Bremen", "Universidad de Bremen y Wilhelm-Kaisen-Oberschule, Bremen"),
  ("Unterrichtseinheit „Die Öko-Ambulanz“ entwickelt und an der Schule erprobt. Interviewleitfaden erstellt, zwei Experteninterviews (Deutsch, Spanisch) geführt, transkribiert und nach Mayring ausgewertet. "
   "Dreistufige Delphi-Befragung konzipiert, nicht durchgeführt. Posterbeitrag auf der Frühjahrsschule der FDdB, Rostock 2017.",
   "Developed the teaching unit “Die Öko-Ambulanz” and tested it at the school. Wrote an interview guide; conducted, transcribed and analysed (Mayring) two expert interviews in German and Spanish. "
   "Designed a three-round Delphi survey, which was not conducted. Poster at the FDdB spring school, Rostock 2017.",
   "Desarrollo de la unidad didáctica «Die Öko-Ambulanz» y prueba en la escuela. Guion de entrevista; dos entrevistas a expertos (alemán, español) realizadas, transcritas y analizadas según Mayring. "
   "Diseño de una encuesta Delphi en tres rondas, que no llegó a realizarse. Póster en la escuela de primavera de la FDdB, Rostock 2017.")),
 ("r", "2016", ("Wissenschaftlicher Mitarbeiter, Biologiedidaktik", "Research Associate, Biology Education", "Investigador asistente, Didáctica de la Biología"),
  ("Martin-Luther-Universität Halle-Wittenberg", "Martin Luther University Halle-Wittenberg", "Universidad Martín Lutero de Halle-Wittenberg"),
  ("Mitverfasser der Handreichung zum Lernspiel LandYOUs (UFZ/Klett MINT). Abschlusstagung des Projekts SciVis in Berlin gemeinsam mit einer Kollegin organisiert.",
   "Co-author of the teacher’s handbook for the learning game LandYOUs (UFZ/Klett MINT). Organised the closing conference of the SciVis project in Berlin together with a colleague.",
   "Coautor de la guía didáctica del juego educativo LandYOUs (UFZ/Klett MINT). Organización, junto con una colega, del congreso final del proyecto SciVis en Berlín.")),
 ("h", ("Unterricht an Schulen", "School teaching", "Enseñanza escolar")),
 ("r", "05/2025 – 05/2026", ("Lehrkraft im Vorbereitungsdienst, Biologie und Spanisch", "Trainee Teacher (Vorbereitungsdienst), Biology and Spanish", "Profesor en prácticas (Vorbereitungsdienst), Biología y Español"),
  "Gymnasium Dionysianum, Emsland-Gymnasium, Rheine",
  ("Unterricht geplant, durchgeführt und reflektiert; digitale Lernmaterialien erstellt.", "Planned, taught and reflected on lessons; created digital learning materials.", "Planificación, impartición y reflexión de clases; materiales didácticos digitales.")),
 ("r", "2023", ("Vertretungslehrkraft", "Substitute Teacher", "Profesor sustituto"), "Anne-Frank-Oberschule, Meppen",
  ("Biologie, Gesundheit und Soziales, Deutsch als Zweitsprache.", "Biology, Health and Social Care, German as a Second Language.", "Biología, Salud y Asuntos Sociales, alemán como segunda lengua.")),
 ("r", "2019 – 2021", ("Lehrkraft im Vorbereitungsdienst, Biologie und Spanisch", "Trainee Teacher (Vorbereitungsdienst), Biology and Spanish", "Profesor en prácticas (Vorbereitungsdienst), Biología y Español"),
  "Hannah-Arendt-Gymnasium, Krefeld", ""),
 ("h", ("Eigene Konzeptarbeit", "Own concept work", "Trabajo conceptual propio")),
 ("r", ("seit 05/2026", "since 05/2026", "desde 05/2026"), ("Berning AI und Berning Education", "Berning AI and Berning Education", "Berning AI y Berning Education"),
  ("eigenes Vorhaben, im Aufbau · Lingen (Ems)", "self-directed, in development · Lingen (Ems)", "proyecto propio, en desarrollo · Lingen (Ems)"),
  ("KI-Schulungsformate, Fortbildungskonzepte und Prototypen webbasierter Lernmodule. Noch keine Kundenprojekte oder durchgeführten Workshops.",
   "AI training formats, professional development concepts and web-based learning module prototypes. No client projects or delivered workshops yet.",
   "Formatos de formación en IA, conceptos de formación docente y prototipos de módulos web. Aún sin proyectos con clientes ni talleres impartidos.")),
 ("h", ("Weiterbildung", "Professional development", "Formación continua")),
 ("r", "11/2026", ("IHK-Lehrgang „KI-Manager/-in (IHK)“ besucht", "IHK course “KI-Manager/-in (IHK)” (AI Manager) attended", "Curso «KI-Manager/-in (IHK)» (gestor de IA), realizado"),
  ("IHK-Akademie Koblenz gGmbH · 16.–27. November 2026", "IHK-Akademie Koblenz gGmbH (Chamber of Industry and Commerce) · 16–27 November 2026", "IHK-Akademie Koblenz gGmbH (Cámara de Industria y Comercio) · 16–27 de noviembre de 2026"),
  ("Abschlussprüfung im Januar 2027 ausstehend.", "Final examination pending in January 2027.", "Examen final pendiente, enero de 2027.")),
 ("r", "2014", ("Ausbildung zum Mediator", "Mediator training", "Formación como mediador"), "", ""),
 ("h", ("Studium und Zulassung", "Degrees and teaching approval", "Estudios y acreditación")),
 ("r", "2013 – 2015", ("Master of Education, Biologie und Spanisch", "Master of Education, Biology and Spanish", "Master of Education, Biología y Español"),
  ("Universität Osnabrück · Lehramt an Gymnasien · Note 1,5", "Osnabrück University · secondary school teaching · grade 1.5 (German scale, 1.0 = best)", "Universidad de Osnabrück · enseñanza secundaria · nota 1,5 (escala alemana, 1,0 = máxima)"),
  ("Masterarbeit in Biologie (1,3).", "Master’s thesis in Biology (1.3).", "Trabajo de fin de máster en Biología (1,3).")),
 ("r", "2009 – 2013", ("Bachelor of Arts, Biologie und Spanisch", "Bachelor of Arts, Biology and Spanish", "Bachelor of Arts, Biología y Español"),
  ("Universität Osnabrück · Note 1,9", "Osnabrück University · grade 1.9", "Universidad de Osnabrück · nota 1,9"),
  ("Erasmus-Studium an der Universidad de Valladolid.", "Erasmus studies at the Universidad de Valladolid, Spain.", "Estudios Erasmus en la Universidad de Valladolid.")),
 ("r", "", ("BAMF-Zulassung als Lehrkraft in Integrationskursen", "BAMF approval as a teacher in integration courses", "Acreditación de la BAMF como docente en cursos de integración"), "", ""),
 ("h", ("Arbeitsproben", "Selected work", "Trabajos seleccionados")),
 ("b", ("Die Öko-Ambulanz starten (2026, Prototyp)", "Starting the Eco-Ambulance (2026, prototype)", "Die Öko-Ambulanz starten (2026, prototipo, en alemán)"),
  ("15-minütiges Selbstlernmodul für Lehrende, noch nicht mit Nutzenden erprobt.", "15-minute self-study module for educators, not yet tested with users.", "Módulo de autoaprendizaje de 15 minutos para docentes, aún no probado con usuarios."), ("/oekoambulanz/selbstlernmodul/", "/oekoambulanz/selbstlernmodul/en/", "/oekoambulanz/selbstlernmodul/")),
 ("b", ("KI sicher nutzen (2026, Prototyp)", "Using AI safely (2026, prototype)", "Usar la IA con seguridad (2026, prototipo, en alemán)"),
  ("Klickbares Lernmodul für den Arbeitsalltag, noch nicht erprobt.", "Interactive learning module for the workplace, not yet tested.", "Módulo interactivo para el trabajo diario, aún no probado."), ("/education/ki-sicher-nutzen/", "/education/ki-sicher-nutzen/en/", "/education/ki-sicher-nutzen/")),
 ("b", ("Lern-Apps für Deutschkurse (2026, Demo und Prototyp)", "Learning apps for German courses (2026, demo and prototype)", "Apps para cursos de alemán (2026, demo y prototipo)"),
  ("Idee, Konzept und Umsetzung mit KI-Coding-Werkzeugen.", "Idea, concept and build with AI coding tools.", "Idea, concepto y desarrollo con herramientas de programación con IA."), "https://app.michaelberning.com/demo"),
 ("b", ("Handreichung LandYOUs (2016, Mitverfasser)", "Teacher’s handbook LandYOUs (2016, co-author)", "Guía didáctica LandYOUs (2016, coautor)"),
  ("Veröffentlichtes Material zum Einsatz eines Lernspiels im Unterricht.", "Published material for using a learning game in class.", "Material publicado para usar un juego educativo en clase."), "https://mint-zirkel.de/unterrichtsmaterial/landyous-2/"),
 ("h", ("Kenntnisse", "Skills", "Competencias")),
 ("b", ("Lernkonzeption", "Learning design", "Diseño de aprendizaje"), ("Lernziele, Aufgaben, Ablaufpläne und Material", "learning objectives, tasks, session plans and materials", "objetivos, tareas, planes de sesión y materiales"), None),
 ("b", ("Forschung und Evaluation", "Research and evaluation", "Investigación y evaluación"), ("Leitfadeninterviews mit Transkription, qualitative Inhaltsanalyse, Evaluationsplanung", "guided interviews with transcription, qualitative content analysis, evaluation planning", "entrevistas con transcripción, análisis cualitativo de contenido, planificación de la evaluación"), None),
 ("b", ("Werkzeuge", "Tools", "Herramientas"), ("Microsoft 365, Canva, ChatGPT, Claude, Claude Code, Codex, fobizz",) * 3, None),
 ("b", ("Sprachen", "Languages", "Idiomas"), ("Deutsch (Muttersprache), Spanisch (C1), Englisch (B2/C1, Selbsteinschätzung)", "German (native), Spanish (C1), English (B2/C1, self-assessed)", "alemán (lengua materna), español (C1), inglés (B2/C1, autoevaluación)"), None),
 ("b", ("Ehrenamt", "Volunteering", "Voluntariado"), ("Integrationshilfe für Zugewanderte in Lingen (2022, während beruflicher Neuorientierung, und aktuell)", "integration support for newcomers in Lingen (2022, during a career reorientation, and currently)", "apoyo a la integración de personas migrantes en Lingen (2022, durante una reorientación profesional, y actualmente)"), None),
]

CSS = """@page{size:A4;margin:13mm 17mm 15mm 22mm;@bottom-left{content:"Michael Berning · %s";font:8pt Carlito;color:#777}@bottom-right{content:counter(page) " / " counter(pages);font:8pt Carlito;color:#777}}
html{-webkit-print-color-adjust:exact}body{margin:0;font:10.3pt/1.32 Carlito,sans-serif;color:#222}a{color:#2d694d;text-decoration:none}
header{position:relative;min-height:30mm}h1{font-size:25pt;line-height:1;margin:0 0 2mm}.s{color:#2d694d;font-weight:bold;font-size:12pt}.k{color:#666;font-size:9pt;margin-top:1mm}
header img{position:absolute;right:0;top:0;width:29mm;height:29mm;border-radius:50%%;object-fit:cover}
h2{color:#2d694d;font-size:9.5pt;letter-spacing:.7pt;text-transform:uppercase;border-bottom:.6pt solid #b9d0c4;margin:4.2mm 0 1.8mm;padding-bottom:.7mm;break-after:avoid}
p{margin:0}.r{display:grid;grid-template-columns:32mm 1fr;margin-bottom:1.9mm;break-inside:avoid}.r .d{font-weight:bold;font-size:9.3pt;padding-top:.3mm}.r b{font-size:10.8pt}.r i{display:block;color:#666;font-size:9.3pt}
.b{padding-left:4mm;position:relative;margin-bottom:.9mm;break-inside:avoid}.b:before{content:"•";position:absolute;left:0;color:#2d694d}"""

def build(n):
    t = lambda v: html.escape(v if isinstance(v, str) else v[n], quote=False)
    out = []
    for kind, *v in ROWS:
        if kind == "h": out.append(f"<h2>{t(v[0])}</h2>")
        elif kind == "p": out.append(f"<p>{t(v[0])}</p>")
        elif kind == "r":
            ort = f"<i>{t(v[2])}</i>" if t(v[2]) else ""
            out.append(f'<div class="r"><div class="d">{t(v[0])}</div><div><b>{t(v[1])}</b>{ort}{t(v[3])}</div></div>')
        else:
            link = v[2] if isinstance(v[2], str) or not v[2] else v[2][n]  # ein Link für alle Sprachen oder einer je Sprache
            url = link and (link if link.startswith("http") else S + link)
            kopf = f'<a href="{url}">{t(v[0])}</a>' if url else t(v[0])
            out.append(f'<div class="b"><b>{kopf}:</b> {t(v[1])}</div>')
    foto = (ROOT / "assets/img/michael-berning-linkedin.jpg").as_uri()
    doc = f"""<!DOCTYPE html><html lang="{LANG[n]}"><head><meta charset="utf-8"><title>{TITLE[n]}</title><style>{CSS % STAND[n]}</style></head><body>
<header><img src="{foto}" alt="Michael Berning"><h1>Michael Berning</h1><div class="s">{t(SUB)}</div><div class="k">Lingen (Ems) · +49 152 5333 5603 · <a href="mailto:kontakt@michaelberning.com">kontakt@michaelberning.com</a> · <a href="https://{PROFIL[n]}/">{PROFIL[n]}</a></div></header>
{''.join(out)}</body></html>"""
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "cv.html"
        f.write_text(doc, encoding="utf-8")
        subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={ROOT / FILES[n]}", f.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("geschrieben:", FILES[n])

for n in range(3):
    build(n)
