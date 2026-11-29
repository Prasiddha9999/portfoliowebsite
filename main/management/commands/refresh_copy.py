"""Rewrite portfolio copy for the 2026 redesign.

Each change applies only while the field still holds its previous text, so edits
made in the admin are never overwritten. Safe to run more than once.

    python manage.py refresh_copy            # apply
    python manage.py refresh_copy --dry-run  # show what would change
"""
import re

from django.core.management.base import BaseCommand

from main.models import About, Education, Experience, Expertise, PersonalInfo, Project, SiteConfiguration, Skill

BIO = (
    "Software engineer building backend services, data pipelines and AI automation. "
    "Currently at PortPro, building AI agents for billing and document automation, alongside port and terminal "
    "tracking and EDI integrations for logistics teams."
)
BIO_V1 = (
    "Software engineer building backend services, data pipelines and AI automation. "
    "Currently at PortPro, working on port and terminal tracking, EDI integrations and workflow agents for logistics teams."
)
OLD_BIO = (
    "Detail-oriented and passionate Full Stack Web & Data Engineer with 3+ years of freelance experience in backend "
    "development, data pipelines, and scalable applications. Skilled in Python, Node.js, Express, Django, REST APIs, "
    "SQL/NoSQL, and experienced with big data tools such as Spark and Hive. Adept at building efficient ETL workflows, "
    "deploying machine learning models, and creating end-to-end web solutions. Committed to delivering clean, reliable, "
    "and impactful systems, with strong problem-solving, adaptability, and continuous learning."
)
PORTPRO_ABOUT = (
    "I'm a software engineer working across backend services, data pipelines and AI automation. At PortPro I build AI "
    "agents for billing and document workflows: an agreement agent that reads a customer's billing agreement or SOP and "
    "generates the rules, tariffs and scripts that add charges to loads automatically, document rules with automated "
    "validation, and MCP tools that let agents take actions across the TMS. I also work on the port and terminal tracking "
    "platform (Node.js and Express services on MongoDB, EDI mappings with Orderful), build workflow agents with the "
    "Google AI SDK and n8n, and fix bugs across the PortPro platform.\n\n"
)
PORTPRO_ABOUT_V1 = (
    "I'm a software engineer working across backend services, data pipelines and AI automation. At PortPro I build and "
    "maintain the systems behind port and terminal tracking: Node.js and Express services on MongoDB, EDI mappings with "
    "Orderful, and workflow agents built with the Google AI SDK and n8n.\n\n"
)
ABOUT = PORTPRO_ABOUT + (
    "Before PortPro I spent three years freelancing on backend and full-stack projects in Python, Django, Node.js and "
    "Express: REST APIs, SQL and NoSQL data models, ETL workflows on Spark and Hive, and machine-learning models taken "
    "from notebook to production.\n\n"
    "I care about systems that are clean, reliable and easy to operate. I hold a first-class BSc (Hons) in Computer "
    "Science from the University of Wolverhampton and completed an MSc in Computer Science at Sharda University in 2025."
)
# Earlier wording of ABOUT, so sites that already ran this command get the MSc update.
ABOUT_V2 = ABOUT.replace(PORTPRO_ABOUT, PORTPRO_ABOUT_V1)
ABOUT_V1 = ABOUT_V2.replace("completed an MSc in Computer Science at Sharda University in 2025.", "I'm studying for an MSc in Computer Science at Sharda University.")
TITLE = "Software Engineer · Backend, Data & AI"
OLD_TITLE = "Software Engineer | Data Science | Analytics"

# (model, lookup, field, old values, new value)
CHANGES = [
    (PersonalInfo, {}, "title", [OLD_TITLE], TITLE),
    (PersonalInfo, {}, "bio", [OLD_BIO, BIO_V1], BIO),
    (SiteConfiguration, {}, "hero_title", ["Hi, I'm Prasiddha Regmi"], "I build backend systems, data pipelines and AI automation."),
    (SiteConfiguration, {}, "hero_subtitle", [OLD_TITLE], TITLE),
    (SiteConfiguration, {}, "hero_description", [
        "I create innovative web solutions using cutting-edge technologies. Let's build something amazing together!",
        "I create innovative web solutions using cutting-edge technologies.",
        "Software engineer at PortPro, working on port and terminal tracking, EDI integrations and AI agents for logistics "
        "operations. Before that, three years of freelance backend, full-stack and data work with Python, Django and Node.js.",
    ], "Software engineer at PortPro, building AI agents for billing and document automation, plus port and terminal "
       "tracking and EDI integrations. Before that, three years of freelance backend, full-stack and data work with "
       "Python, Django and Node.js."),
    (SiteConfiguration, {}, "site_description", [OLD_BIO, BIO_V1], BIO),
    (SiteConfiguration, {}, "footer_text", [OLD_BIO, BIO_V1], BIO),
    (About, {}, "title", ["Who am I ?", "Who am I?"], "Backend and data engineering, end to end."),
    (About, {}, "description", [OLD_BIO, ABOUT_V1, ABOUT_V2], ABOUT),
    (Expertise, {"text": "Python Expert"}, "text", ["Python Expert"], "Backend services"),
    (Expertise, {"text": "MernStack Devloper"}, "text", ["MernStack Devloper"], "Data pipelines"),
    (Expertise, {"text": "Django Specialist"}, "text", ["Django Specialist"], "AI agents & automation"),
    (Expertise, {"text": "Web Application Developer"}, "text", ["Web Application Developer"], "Full-stack web"),
    (Skill, {"name": "Django Framework"}, "name", ["Django Framework"], "Django"),
    (Skill, {"name": "N8N"}, "name", ["N8N"], "n8n"),
    (Skill, {"name": "MCP Tool"}, "name", ["MCP Tool"], "MCP"),
    (Experience, {"title": "Software Engineer", "company": "PortPro"}, "period", ["Nov 2025- Present"], "Nov 2025 – Present"),
    (Experience, {"title": "Software Engineer", "company": "PortPro"}, "responsibilities", [
        "Architected and optimized a port & terminal tracking platform using Node.js, Express, and MongoDB, implemented high-reliability data pipelines, automated EDI mapping with Orderful, and contributed to scalable frontend enhancements.\n"
        "Designed backend automation agents using the Google AI SDK and n8n, enabling dynamic rule-creation, intelligent workflow orchestration, and autonomous decision logic across logistics operations.\n"
        "Assisted with data analysis and predictive modeling initiatives to enhance container visibility, improve appointment accuracy, and significantly elevate operational efficiency across teams.",
        "Build and optimise the port and terminal tracking platform (Node.js, Express, MongoDB), including high-reliability data pipelines and automated EDI mapping with Orderful.\n"
        "Design backend automation agents with the Google AI SDK and n8n for rule creation, workflow orchestration and automated decisions in logistics operations.\n"
        "Support data analysis and predictive modelling that improves container visibility and appointment accuracy.",
    ], "Build a billing agreement agent that reads customer agreements and SOPs, then generates the charge rules, tariffs and scripts that add charges to loads automatically.\n"
       "Create document rules and an agent that validates load documents automatically.\n"
       "Build MCP tools that let AI agents take actions across the PortPro TMS.\n"
       "Build and optimise the port and terminal tracking platform (Node.js, Express, MongoDB), including high-reliability data pipelines and automated EDI mapping with Orderful.\n"
       "Design workflow agents with the Google AI SDK and n8n for rule creation and automated decisions in logistics operations.\n"
       "Support data analysis and predictive modelling that improves container visibility and appointment accuracy.\n"
       "Fix bugs across the PortPro platform."),
    (Experience, {"title": "Software Engineer (Intern)", "company": "PortPro"}, "period", ["Aug 2025 - Nov 2025"], "Aug 2025 – Nov 2025"),
    (Experience, {"title": "Software Engineer (Intern)", "company": "PortPro"}, "responsibilities", [
        "Enhanced a port & terminal tracking system using Node.js, Express, and MongoDB, built web scrapers, mapped EDI data with Orderful, and supported frontend updates.\n"
        "Developed workflow automations and internal agents using the Google AI SDK and n8n, ensuring smooth system integrations.\n"
        "Assisted with data analysis and predictive modeling, generating insights from logistics data to improve appointment tracking and overall operational efficiency.",
    ], "Extended the port and terminal tracking system (Node.js, Express, MongoDB) and built terminal web scrapers.\n"
       "Mapped EDI data with Orderful and shipped frontend updates.\n"
       "Built workflow automations and internal agents with the Google AI SDK and n8n, and analysed logistics data to improve appointment tracking."),
    (Experience, {"company": "Wayspire"}, "period", ["Jan 2024 - May 2024"], "Jan 2024 – May 2024"),
    (Experience, {"company": "Wayspire"}, "responsibilities", [
        "Worked on data analysis and machine learning models.\nGained hands-on experience in data preprocessing and insights generation.",
    ], "Built and evaluated machine-learning models on real datasets.\nCleaned and prepared data, and reported insights from model results."),
    (Experience, {"company": "Herald College Kathmandu"}, "period", ["Jan 2022 - Dec 2022"], "Jan 2022 – Dec 2022"),
    (Experience, {"company": "Herald College Kathmandu"}, "responsibilities", [
        "Assisted with network control, LAN/WAN, and Microsoft Office support.\nProvided customer service and troubleshooting assistance.",
    ], "Supported campus network operations (LAN/WAN) and Microsoft Office users.\nTroubleshot hardware and software issues for staff and students."),
    (Education, {"institution": "Sharda University"}, "degree", ["MSc-CS"], "MSc in Computer Science"),
    (Education, {"institution": "Sharda University"}, "description", ["Master of Science in Computer Science", "In progress."], "Completed in 2025."),
    (Education, {"institution": "Sharda University"}, "period", ["2023 - Present", "2023 – Present"], "2023 – 2025"),
    (Education, {"institution__iexact": "University of Wolverhampton"}, "institution", ["University Of Wolverhampton"], "University of Wolverhampton"),
    (Education, {"institution__iexact": "University of Wolverhampton"}, "description", ["Got 1st class Honors Degree"], "First-class honours."),
]

PROJECTS = {
    "NBM-LungNet": dict(
        description=("This project focuses on lung cancer and classifying Normal, Benign, and Malignant cases",
                     "Deep-learning system that classifies lung CT scans as normal, benign or malignant. Users choose between ResNet50, DenseNet121 and a custom enhanced CNN in a Django web app."),
        technologies=("Python, Djano, ResNet50, DenseNet121, EnhancedCNN", "Python, Django, ResNet50, DenseNet121, Enhanced CNN"),
        category=("Web App", "Machine learning")),
    "House Price Prediction": dict(
        description=("Utilizes big data to forecast house prices.",
                     "Predicts US house prices with a linear-regression model built on PySpark, served through a Django web app."),
        technologies=("Python, Django, Liner regression, BigData, PySpark", "Python, Django, PySpark, Linear regression, Big data"),
        category=("Web App", "Machine learning")),
    "Skycast": dict(
        description=("AI agent that answers weather and air-quality questions for any city, with live data and advice on activities and clothing.",
                     "AI agent on Google ADK and Gemini that answers weather and air-quality questions for any city from live Open-Meteo data, with activity and clothing advice."),
        category=("AI Agent", "AI agent")),
    "Scoreboard": dict(
        description=("An embedded system capable of adjusting game scores.",
                     "Two-player electronic scoreboard on Arduino with seven-segment score displays, an LCD and reset controls, prototyped in Tinkercad."),
        technologies=("C++, Tinkercad", "C++, Arduino, Tinkercad"),
        category=("IOT", "IoT")),
    "Sewa Ghar": dict(
        description=("A Python-based home service provider web app where users select workers based on their details. (Concept of in driver)",
                     "Home-services marketplace where customers choose workers based on their profiles, modelled on ride-hailing apps like inDrive. Built with Django."),
        technologies=("Python, Django, HTML, CSS, JavaScript", "Python, Django, JavaScript, HTML, CSS")),
    "Fusion Info tek": dict(
        title=("Fusion Info tek", "Fusion InfoTek"),
        description=("It Company of United states.", "Company website for Fusion InfoTek, a US-based IT services firm, built with Django."),
        technologies=("Python, Django, HTML, CSS, JavaScript", "Python, Django, JavaScript, HTML, CSS")),
    "Weather App": dict(
        description=("Displays live weather using an API.", "Django app that shows live weather conditions for any city through a third-party weather API."),
        technologies=("Python, Django, HTML, CSS, JavaScript", "Python, Django, JavaScript, Weather API")),
    "Mini Apps": dict(
        title=("Mini Apps", "Everyday tools"),
        description=("Fun and handy tools like Date Converter, Rasifal, and Love Calculator. Easily convert dates, check your horoscope, or test love compatibility in seconds.",
                     "Free utilities on this site: Nepali BS/AD date converter, live weather, daily Rasifal and a love calculator."),
        category=("Fun and handy tools", "Tools")),
    "Smart Car Parking System": dict(
        description=("Automatically assigns parking slots and opens doors when slots are free.",
                     "Arduino system that detects free slots with sensors, assigns a slot to each arriving car and opens the gate automatically."),
        technologies=("Arduino, C++, Sensors, IoT", "Arduino, C++, Sensors")),
    "Gesture Control System": dict(
        description=("Controls video using sensors.", "Controls video playback with hand gestures, read by ultrasonic sensors on an Arduino."),
        technologies=("Ultrasonic Sensor, Arduino, C++ language", "Arduino, C++, Ultrasonic sensors"),
        category=("IOT", "IoT")),
}


def norm(value):
    return re.sub(r"\s+", " ", (value or "").replace("\r", "")).strip()


class Command(BaseCommand):
    help = "Rewrite portfolio copy for the redesign (only fields still holding their previous text)."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, dry_run=False, **opts):
        changed = skipped = 0

        def apply(obj, field, olds, new, label):
            nonlocal changed, skipped
            current = getattr(obj, field)
            if norm(current) == norm(new):
                return
            if norm(current) not in {norm(o) for o in olds}:
                skipped += 1
                self.stdout.write(f"  skip  {label}.{field} (edited since; left as is)")
                return
            changed += 1
            self.stdout.write(f"  {'would set' if dry_run else 'set'}   {label}.{field}")
            if not dry_run:
                setattr(obj, field, new)
                obj.save(update_fields=[field])

        for model, lookup, field, olds, new in CHANGES:
            for obj in model.objects.filter(**lookup):
                apply(obj, field, olds, new, f"{model.__name__}#{obj.pk}")
        for title, fields in PROJECTS.items():
            for obj in Project.objects.filter(title=title):
                for field, (old, new) in fields.items():
                    if field != "title":
                        apply(obj, field, [old], new, f"Project '{title}'")
                if "title" in fields:
                    apply(obj, "title", [fields["title"][0]], fields["title"][1], f"Project '{title}'")
        self.stdout.write(self.style.SUCCESS(f"{'Would change' if dry_run else 'Changed'} {changed} field(s); skipped {skipped} edited field(s)."))
