"""Routes for pages that are not the homepage.

About, Vision, Products, and Contact are all now fully designed (see
their templates/pages/*.html and components). No route here uses the
generic "coming soon" placeholder template any more, but
components/placeholder-section.html and static/css/placeholder.css
(the latter also still used by the 404/500 error pages, so it stays
either way) are kept in place, ready to include as-is the moment a new
page needs a "coming soon" state again.
"""

from flask import Blueprint, redirect, render_template, url_for

from app.email_links import COMRADE_EMAIL, gmail_compose_url, mailto_url
from app.social_links import COMRADE_INSTAGRAM_URL, COMRADE_LINKEDIN_URL
from app.routes.recruitment import (
    ACK_FIELDS,
    FORM_STEPS,
    HONEYPOT_FIELD,
    OPEN_POSITIONS,
    ROLE_AREA,
    ROLE_FOCUS,
    ROLE_STAGE,
    ROLE_TITLE,
    ROLE_TYPE,
    GRAPHICS_ROLE_TITLE,
    GRAPHICS_OPEN_POSITIONS,
    GRAPHICS_ROLE_TYPE,
    GRAPHICS_ROLE_FOCUS,
    GRAPHICS_ROLE_AREA,
    GRAPHICS_ROLE_STAGE,
    GRAPHICS_FORM_STEPS,
    GRAPHICS_ACK_FIELDS,
)

pages_bp = Blueprint("pages", __name__)

ABOUT_HERO = {
    "eyebrow": "Who we are",
    "headline": "Safety should never be something you have to remember to carry.",
    "description": (
        "Comrade is being built around a simple idea that personal safety "
        "should integrate naturally into everyday life. We are exploring "
        "new ways to bring thoughtful design and intelligent technology "
        "together in products made for the real world."
    ),
    "quote": "Protection should feel present, not intrusive.",
}

ABOUT_VALUES_HEADING = {
    "headline": "Safety should never stand in the way of living.",
    "description": (
        "At Comrade, we believe everyone deserves the freedom to live, "
        "explore, and pursue their dreams with confidence and peace of mind."
    ),
}

# Freedom/Confidence/Empowerment deliberately reuse the same icons as the
# homepage orbit labels (freedom, confidence, strength) rather than
# introducing near-duplicate icons for closely related concepts: the
# same idea gets the same icon everywhere on the site.
ABOUT_VALUES = [
    {
        "icon": "freedom",
        "title": "Freedom",
        "description": "Live, move, and explore without letting fear define your choices.",
    },
    {
        "icon": "confidence",
        "title": "Confidence",
        "description": "Because feeling prepared can change the way you experience the world.",
    },
    {
        "icon": "innovation",
        "title": "Innovation",
        "description": "Rethinking everyday safety through thoughtful technology and design.",
    },
    {
        "icon": "strength",
        "title": "Empowerment",
        "description": "Creating solutions that put people in control of their own safety.",
    },
]

ABOUT_TEAM_HEADING = {
    "eyebrow": "Our team",
    "headline": "The people behind Comrade",
}

# Real team details, rendered by one reusable team-card component
# (see the team_card macro in about-team.html) in two variants:
# "featured" for the founder, "standard" for everyone else. Every
# field the card can't fill in is left as None/empty and the template
# conditionally skips it (no name/message/email placeholder text) --
# "photo" is a static path, "linkedin"/"instagram" are full URLs,
# "alt" is the photo's accessible description, and "initials" only
# matters when "photo" is None (see the CMO entry below).
#
# "message" is optional and, when present, is a single schema shared
# by every member so one template macro can render all of them:
#   heading   -- e.g. "A MESSAGE FROM THE FOUNDER"
#   lines     -- ordered list of {"type", "text"}. "type" picks the
#                typographic treatment: "paragraph" (default body
#                copy), or for the CTO's message specifically
#                "sanskrit" / "transliteration" / "title".
#   signoff   -- optional closing line (the founder has one, the CTO
#                doesn't; omit entirely rather than leaving a blank
#                line for members who don't).
# A member with "message": None renders no message section at all --
# that's how the CMO stays placeholder-free until a real message
# exists for her; add one here, in this exact shape, and the card
# picks it up with no template/CSS change needed.
#
# The founder photo is shown at its own intrinsic aspect ratio (see
# .comrade-team-card--featured .comrade-team-card__visual in
# about.css) rather than cropped into a fixed box, so if this file is
# ever swapped again, update that aspect-ratio to the new image's
# actual width/height first.
ABOUT_TEAM_LEAD = {
    "role": "Founder & CEO",
    "name": "Yuvraj Kumar",
    "photo": "team_images/Founder&CEO.png",
    "alt": "Portrait of Yuvraj Kumar, Founder & CEO of Comrade",
    "initials": None,
    "linkedin": "https://www.linkedin.com/in/yuvraj-kumar-2244b3345/",
    "instagram": "https://www.instagram.com/ifeelyuvraj/",
    "email": "Kumar.yuvraj2804@gmail.com",
    "message": {
        "heading": "A Message From The Founder",
        "lines": [
            {
                "type": "paragraph",
                "text": (
                    "At Comrade, our vision is simple yet powerful, we "
                    "believe every woman deserves to move through the "
                    "world with confidence free from fear."
                ),
            },
            {
                "type": "paragraph",
                "text": (
                    "My commitment as founder is unwavering to keep "
                    "evolving our products based on real feedback, "
                    "ensuring Comrade remains at the frontier of "
                    "women’s safety tech. We’re here not only to "
                    "defend but to empower. Every step and tap is a "
                    "step toward confidence, resilience, and freedom."
                ),
            },
            {
                "type": "paragraph",
                "text": (
                    "Thank you for believing in our mission. Together, "
                    "we’re building a future where safety and "
                    "empowerment walk hand in hand."
                ),
            },
        ],
        "signoff": "With Gratitude and Determination",
    },
}
ABOUT_TEAM_EXECS = [
    {
        "role": "Chief Technology Officer",
        "name": "Divya Prakash",
        "photo": "team_images/CTO.png",
        "alt": "Portrait of Divya Prakash, Chief Technology Officer of Comrade",
        "initials": None,
        "linkedin": "https://www.linkedin.com/in/divya-prakash-5b564b273/",
        "instagram": "https://www.instagram.com/divy.prakash9521",
        "email": "24f3004288@ds.study.iitm.ac.in",
        "message": None,
    },
    {
        "role": "Chief Marketing Officer",
        "name": "Trisha Roy Choudhury",
        "photo": None,
        "alt": None,
        # No CMO photo exists yet -- the card renders a small branded
        # monogram (see about-team.html/about.css) instead of a photo
        # or a "missing image" placeholder. Initials only used there.
        "initials": "TR",
        "linkedin": "https://www.linkedin.com/in/trisha-roy-choudhury-0425b4334/",
        "instagram": "https://www.instagram.com/trishaa.roy___/",
        "email": None,
        # No CMO message yet. Leave this as None -- do not fill it
        # with placeholder copy. Add a message dict here (same shape
        # as the founder's/CTO's above) once one is provided; the
        # card will pick it up automatically.
        "message": None,
    },
    {
        "role": "Product Engineer",
        "name": "Bhumika Kakade",
        "photo": "team_images/Bhumika.png",
        "alt": "Portrait of Bhumika Kakade, Product Engineer of Comrade",
        "initials": None,
        "linkedin": "https://www.linkedin.com/in/bhumika-kakde-42724a391",
        "instagram": "https://www.instagram.com/bhumikaa_1729",
        "email": "kakdebhumikabharat@gmail.com",
        "message": None,
    },
]


# The headline sentences themselves (with their one highlighted word or
# phrase each) are hardcoded directly in vision-hero.html / vision-why.html,
# the same way the homepage hero and footer statement hardcode their own
# highlight span rather than templating it: the highlighted word's
# position is fixed content, not configuration. Everything here is the
# copy that has no highlight to keep in sync with markup.
VISION_HERO = {
    "eyebrow": "Our vision",
    "description": (
        "Our vision is to reshape the way people experience personal "
        "safety through innovation, thoughtful design, and a deep "
        "understanding of everyday life. We envision a world where "
        "people can move, explore, and live with greater confidence, "
        "without allowing fear to define their choices."
    ),
    "status": "We're still building, testing, and refining what comes next.",
}

VISION_WHY = {
    "eyebrow": "Why Comrade",
}


VISION_PHILOSOPHY_HEADING = {
    "eyebrow": "Our philosophy",
    "headline": "How Comrade Thinks",
}

VISION_PHILOSOPHY = [
    {
        "number": "01",
        "icon": "feel-it",
        "title": "Feel It",
        "description": "Safety should feel present, without ever feeling in the way.",
    },
    {
        "number": "02",
        "icon": "trust-it",
        "title": "Trust It",
        "description": "Thoughtful design begins with reliability, simplicity, and purpose.",
    },
    {
        "number": "03",
        "icon": "move-freely",
        "title": "Move Freely",
        "description": "Safety should empower independence and confidence.",
    },
]


# The two headline sentences (each with one highlighted phrase) are
# hardcoded directly in products-hero.html / products-how.html, the
# same reasoning as VISION_HERO above: a highlight's position is fixed
# content, not configuration.
PRODUCTS_HERO = {
    "eyebrow": "What we're exploring",
    "description": (
        "Comrade is exploring a new generation of everyday products "
        "designed with personal safety at their core."
    ),
}

# "illustration" names a macro branch in products-hero.html (own small
# abstract composition per product, not a shared icon), the same
# pattern icons.html's icon(name) macro uses. "status" drives which
# badge style renders: "coming-soon" is the solid pill, anything else
# (here just "in-development") is the outline pill.
PRODUCTS = [
    {
        "name": "Comrade Pulse",
        "status": "coming-soon",
        "status_label": "Coming Soon",
        "description": "Intelligent safety, designed to feel like second nature.",
        "illustration": "pulse",
    },
    {
        "name": "Comrade Aura",
        "status": "coming-soon",
        "status_label": "Coming Soon",
        "description": "A new way to think about everyday safety.",
        "illustration": "aura",
    },
    {
        "name": "Comrade Essentials",
        "status": "in-development",
        "status_label": "In Development",
        "description": "Everyday objects. A deeper sense of protection.",
        "illustration": "essentials",
    },
]

PRODUCTS_HOW_HEADING = {
    "eyebrow": "How we build",
}

PRODUCTS_HOW = [
    {
        "icon": "share",
        "title": "Connected Thinking",
        "description": "Exploring ways technology can help people stay better connected.",
    },
    {
        "icon": "eye-off",
        "title": "Discreet by Design",
        "description": "Safety solutions should integrate naturally into everyday products.",
    },
    {
        "icon": "accessibility",
        "title": "Thoughtful Interaction",
        "description": "Designed with simplicity and accessibility in mind.",
    },
    {
        "icon": "infinity",
        "title": "Built for Real Life",
        "description": "Technology should support people without getting in the way.",
    },
]


@pages_bp.route("/about", methods=["GET"])
def about():
    return render_template(
        "pages/about.html",
        hero=ABOUT_HERO,
        values_heading=ABOUT_VALUES_HEADING,
        values=ABOUT_VALUES,
        team_heading=ABOUT_TEAM_HEADING,
        team_lead=ABOUT_TEAM_LEAD,
        team_execs=ABOUT_TEAM_EXECS,
    )


@pages_bp.route("/vision", methods=["GET"])
def vision():
    return render_template(
        "pages/vision.html",
        hero=VISION_HERO,
        why=VISION_WHY,
        philosophy_heading=VISION_PHILOSOPHY_HEADING,
        philosophy=VISION_PHILOSOPHY,
    )


@pages_bp.route("/products", methods=["GET"])
def products():
    return render_template(
        "pages/products.html",
        hero=PRODUCTS_HERO,
        products=PRODUCTS,
        how_heading=PRODUCTS_HOW_HEADING,
        how=PRODUCTS_HOW,
    )


# The headline itself (with its one highlighted word) is hardcoded
# directly in contact-hero.html, the same reasoning as every other
# page's hero above. "note" avoids repeating "conversation" since the
# headline already uses that word.
CONTACT_HERO = {
    "eyebrow": "Get in touch",
    "description": (
        "Have a question, a collaboration idea, or want to know more "
        "about what we're building? We'd love to hear from you."
    ),
    "note": "Every meaningful idea starts somewhere. Let's start here.",
}

# All three values are exactly what's already live in footer.html — never a
# second, possibly-drifting copy of the same contact details. "icon"
# names a branch in macros/icons.html; "external" adds target="_blank"
# rel="noopener noreferrer" -- true for all rows now, since Email
# opens Gmail's own web compose in a new tab rather than a mailto:
# handoff (see app/email_links.py for why).
CONTACT_METHODS_HEADING = "Contact"

CONTACT_METHODS = [
    {
        "label": "Email",
        "icon": "mail",
        "value": "comradessafety@gmail.com",
        "href": gmail_compose_url(COMRADE_EMAIL),
        "external": True,
        "copyable": True,
    },
    {
        "label": "Instagram",
        "icon": "instagram",
        "value": "@comrade_safety",
        "href": COMRADE_INSTAGRAM_URL,
        "external": True,
    },
    {
        "label": "LinkedIn",
        "icon": "linkedin",
        "value": "Comrade Safety",
        "href": COMRADE_LINKEDIN_URL,
        "external": True,
    },
]

# The waitlist is a Gmail-compose invitation, not a page section — see
# context_processors.py's WAITLIST_EMAIL_HREF, which drives the
# navbar's global "Join Waitlist" CTA on every page including this
# one. No Contact-page-specific waitlist copy/section to pass here.
@pages_bp.route("/contact", methods=["GET"])
def contact():
    return render_template(
        "pages/contact.html",
        hero=CONTACT_HERO,
        methods_heading=CONTACT_METHODS_HEADING,
        methods=CONTACT_METHODS,
    )


# The Careers page is the public, editorial introduction to the opening
# defined in routes/recruitment.py; it never redefines the role's own
# identity (title, positions, type, focus) — those are imported above
# from recruitment.py so the two pages can never quietly drift apart.
# The headline sentences themselves follow the same hardcode-in-template
# convention as every other page's hero (see PRODUCTS_HERO above).
#
# The one idea a separate "Why Comrade" section used to carry — that
# this is a real-world problem worth solving, not just a resume line —
# lives here instead, as a single clause, the one place on the page
# "personal safety" is named at all. The rest of that section's cards
# (build from the ground up / own meaningful work / learn by building)
# were restating the Workflow and Internship sections in other words,
# so they were cut rather than kept as a fourth retelling.
CAREERS_HERO = {
    "eyebrow": "Careers",
    "description": (
        "We're building technology around personal safety — a problem "
        "that deserves better answers. We're looking for curious "
        "builders who want to help turn early ideas into a working "
        "product."
    ),
}

# "description" is the one sentence this role gets in Current Opening;
# the technical breakdown itself lives only in CAREERS_FOCUS below, so
# it's never stated twice in different words.
CAREERS_OPENING = {
    "role_title": ROLE_TITLE,
    "description": (
        "We're looking for a hands-on builder who can help convert "
        "concepts into functional prototypes, across electronics, "
        "embedded systems, and hardware-software integration."
    ),
    "meta": [OPEN_POSITIONS, ROLE_TYPE, ROLE_FOCUS, ROLE_AREA, ROLE_STAGE],
    "jd_url": "https://docs.google.com/document/d/14JHCBMw0ybz94NGcm1gBDsY5b5-ZDYnF97cYnwnDbvo/edit?usp=sharing",
}

CAREERS_FOCUS = [
    {
        "icon": "circuit",
        "title": "Circuit Design",
        "description": "Designing and refining analog and digital circuits for real hardware.",
    },
    {
        "icon": "cpu",
        "title": "Microcontrollers",
        "description": "Working across Arduino, ESP32, STM32, and similar platforms.",
    },
    {
        "icon": "sensor",
        "title": "Sensors & Modules",
        "description": "Integrating sensors and modules into working systems.",
    },
    {
        "icon": "pcb",
        "title": "PCB Prototyping",
        "description": "Taking circuits from breadboard to a working prototype board.",
    },
    {
        "icon": "layers",
        "title": "Embedded Systems",
        "description": "Writing and debugging firmware that runs on real hardware.",
    },
    {
        "icon": "bug",
        "title": "Testing & Debugging",
        "description": "Measuring, isolating faults, and iterating until it works.",
    },
    {
        "icon": "plug",
        "title": "Hardware-Software Integration",
        "description": "Connecting firmware, hardware, and software into one working system.",
    },
]

CAREERS_WORKFLOW = [
    {"number": "01", "title": "Understand", "description": "Get clear on the problem before touching a single component."},
    {"number": "02", "title": "Research", "description": "Look at what exists, what fails, and what could work better."},
    {"number": "03", "title": "Design", "description": "Plan circuits, select components, and sketch the system."},
    {"number": "04", "title": "Prototype", "description": "Build it on breadboard or a prototype board."},
    {"number": "05", "title": "Test", "description": "Measure, observe, and find where it breaks."},
    {"number": "06", "title": "Improve", "description": "Refine the design based on what testing reveals."},
]

CAREERS_TRAITS = [
    "Hands-on",
    "Curious",
    "Technical",
    "Resourceful",
    "Patient",
    "Experimental",
    "Collaborative",
    "Self-directed",
]

# Deliberately proficiency-level statements, not a second parts list —
# CAREERS_FOCUS above is the one place the actual technical areas
# (circuits, microcontrollers, PCB, embedded systems...) get named.
CAREERS_EXPECTATIONS = {
    "core": [
        "Comfortable with analog and digital electronics fundamentals",
        "Some hands-on microcontroller experience",
        "Has physically prototyped something before — breadboard, soldering, or similar",
        "A genuine debugging mindset: measure, isolate, iterate",
    ],
    "preferred": [
        "PCB design experience",
        "Comfortable writing firmware, not just circuits",
        "Access to basic lab equipment",
        "Familiarity with IoT or communication protocols",
    ],
}

# Everything Current Opening already states as a chip (positions, type,
# focus, area) stays there and isn't repeated here — Duration is the
# one fact that doesn't fit a short chip, so it's the only line this
# section adds.
CAREERS_DURATION = "Based on mutual discussion"

CAREERS_CONFIDENTIALITY = (
    "Selected candidates may receive access to unreleased technical and "
    "product information as part of the development process."
)

CAREERS_SELECTION = [
    {"number": "01", "title": "Application", "description": "Submit your application through the form below."},
    {"number": "02", "title": "Technical Review", "description": "We review your background, projects, and technical answers."},
    {"number": "03", "title": "Discussion / Interview", "description": "Shortlisted applicants are invited to a conversation."},
    {"number": "04", "title": "Selection", "description": "We confirm the interns joining the team."},
    {"number": "05", "title": "Begin Building", "description": "Onboarding, and your first prototype work begins."},
]

CAREERS_CTA = {
    "heading": "Think you can build with us?",
    "description": (
        "Tell us what you've built, how you think, and how you'd "
        "approach the problems we're trying to solve."
    ),
}


GRAPHICS_HERO = {
    "eyebrow": "Careers · Creative & Design",
    "headline": "Shape the visual voice of safety technology.",
    "description": (
        "We're building safety products that integrate naturally into everyday life. "
        "We're looking for a visual storyteller who can translate our mission into "
        "compelling graphics, brand identity, social campaigns, and digital experiences."
    ),
}

GRAPHICS_OPENING = {
    "role_title": GRAPHICS_ROLE_TITLE,
    "description": (
        "We're looking for a creative graphic designer who can craft high-impact "
        "visuals, branding assets, campaign creatives, and product concepts that "
        "communicate protection with confidence and clarity."
    ),
    "meta": [
        GRAPHICS_OPEN_POSITIONS,
        GRAPHICS_ROLE_TYPE,
        GRAPHICS_ROLE_FOCUS,
        GRAPHICS_ROLE_AREA,
        GRAPHICS_ROLE_STAGE,
    ],
    "jd_url": "https://docs.google.com/document/d/1bzcX_ZgnqtAwYHok5sILSHOUltvwjC1AhGfOUQn7Gd0/edit?usp=sharing",
}

GRAPHICS_FOCUS = [
    {
        "icon": "eye",
        "title": "Brand & Visual Identity",
        "description": "Crafting consistent brand guidelines, color palettes, typography, and iconography.",
    },
    {
        "icon": "share",
        "title": "Social & Digital Campaigns",
        "description": "Designing high-engagement posts, carousels, infographics, and launch teasers.",
    },
    {
        "icon": "innovation",
        "title": "Product & Concept Visuals",
        "description": "Creating 2D/3D concept graphics and explainer visuals that illustrate how Comrade works.",
    },
    {
        "icon": "layers",
        "title": "Web & UI Graphics",
        "description": "Designing banners, vector illustrations, and aesthetic assets for web and mobile.",
    },
    {
        "icon": "package",
        "title": "Packaging & Print Collateral",
        "description": "Designing physical collateral, stickers, presentation decks, and prototype packaging.",
    },
    {
        "icon": "strength",
        "title": "Motion & Video (Bonus)",
        "description": "Creating short product animations, reels, and transition graphics.",
    },
]

GRAPHICS_WORKFLOW = [
    {"number": "01", "title": "Brief", "description": "Understand the core message, target audience, and emotional tone."},
    {"number": "02", "title": "Research", "description": "Explore moodboards, references, typography, and visual aesthetics."},
    {"number": "03", "title": "Concept", "description": "Draft rough layouts, composition sketches, and color directions."},
    {"number": "04", "title": "Design", "description": "Craft vector assets and high-fidelity graphics in Figma, Illustrator, or Photoshop."},
    {"number": "05", "title": "Review", "description": "Iterate based on team feedback, legibility, and brand alignment."},
    {"number": "06", "title": "Deliver", "description": "Export clean, production-ready assets in optimized formats."},
]

GRAPHICS_TRAITS = [
    "Visual Storyteller",
    "Detail-Oriented",
    "Creative",
    "Typography-Focused",
    "Iterative",
    "Collaborative",
    "Curious",
    "Empathetic",
]

GRAPHICS_EXPECTATIONS = {
    "core": [
        "Proficiency in Figma, Adobe Illustrator, Photoshop, or advanced Canva",
        "Strong understanding of typography, color harmony, layout, and visual hierarchy",
        "Has a portfolio, Google Drive, or Canva collection of past visual work to share",
        "Open to creative feedback and eager to iterate quickly",
    ],
    "preferred": [
        "Experience creating social media graphics or brand identity systems",
        "Familiarity with motion design, video editing, or 3D rendering (Blender)",
        "Basic understanding of UI/UX design or web aesthetics",
        "A genuine passion for women's safety and mission-driven design",
    ],
}

GRAPHICS_DURATION = "Based on mutual discussion"

GRAPHICS_CONFIDENTIALITY = (
    "Selected designers may receive access to unreleased product designs and "
    "branding concepts as part of the creative process."
)

GRAPHICS_SELECTION = [
    {"number": "01", "title": "Application & Portfolio", "description": "Submit your work via the application form below."},
    {"number": "02", "title": "Portfolio Review", "description": "We review your design aesthetic, originality, and past projects."},
    {"number": "03", "title": "Creative Discussion", "description": "Shortlisted applicants are invited for a conversation / design walk-through."},
    {"number": "04", "title": "Selection", "description": "We confirm the designers joining the team."},
    {"number": "05", "title": "Begin Creating", "description": "Onboarding, and your first creative briefs begin."},
]

GRAPHICS_CTA = {
    "heading": "Think you can design with us?",
    "description": (
        "Share your portfolio, show us what inspires you, and tell us how "
        "you'd bring Comrade's mission to life visually."
    ),
}


@pages_bp.route("/careers", methods=["GET"])
def careers():
    return redirect(url_for("pages.careers_hardware"))


@pages_bp.route("/careers/electronics-hardware-intern", methods=["GET"])
def careers_hardware():
    return render_template(
        "pages/careers.html",
        active_role="hardware",
        page_title="Electronics & Hardware Intern | Careers | Comrade",
        page_meta_description="Join Comrade's product development team as an Electronics & Hardware Intern and help build technology for real-world personal safety.",
        hero=CAREERS_HERO,
        opening=CAREERS_OPENING,
        focus=CAREERS_FOCUS,
        workflow=CAREERS_WORKFLOW,
        traits=CAREERS_TRAITS,
        expectations=CAREERS_EXPECTATIONS,
        duration=CAREERS_DURATION,
        confidentiality=CAREERS_CONFIDENTIALITY,
        selection=CAREERS_SELECTION,
        cta=CAREERS_CTA,
        steps=FORM_STEPS,
        ack_fields=ACK_FIELDS,
        honeypot_field=HONEYPOT_FIELD,
        submit_url=url_for("recruitment.submit"),
        autosave_key="comrade_recruitment_hardware_autosave",
        ack_unpaid_text="I understand that this is currently an unpaid internship focused on hands-on hardware and prototype development.",
        success_message="Thanks for your interest in building with Comrade. We're reviewing a small number of applications for this Electronics & Hardware Internship. If your profile matches what we're looking for, we'll be in touch.",
    )


@pages_bp.route("/careers/graphic-designer", methods=["GET"])
def careers_graphics():
    return render_template(
        "pages/careers.html",
        active_role="graphics",
        page_title="Graphic Designer Intern | Careers | Comrade",
        page_meta_description="Join Comrade's creative team as a Graphic Designer Intern and help shape the visual identity of personal safety technology.",
        hero=GRAPHICS_HERO,
        opening=GRAPHICS_OPENING,
        focus=GRAPHICS_FOCUS,
        workflow=GRAPHICS_WORKFLOW,
        traits=GRAPHICS_TRAITS,
        expectations=GRAPHICS_EXPECTATIONS,
        duration=GRAPHICS_DURATION,
        confidentiality=GRAPHICS_CONFIDENTIALITY,
        selection=GRAPHICS_SELECTION,
        cta=GRAPHICS_CTA,
        steps=GRAPHICS_FORM_STEPS,
        ack_fields=GRAPHICS_ACK_FIELDS,
        honeypot_field=HONEYPOT_FIELD,
        submit_url=url_for("recruitment.submit_graphics"),
        autosave_key="comrade_recruitment_graphics_autosave",
        ack_unpaid_text="I understand that this is currently an unpaid internship focused on hands-on design and brand development.",
        success_message="Thanks for your interest in designing with Comrade. We're reviewing applications for this Graphic Designer Internship. If your profile and portfolio match what we're looking for, we'll be in touch.",
    )
