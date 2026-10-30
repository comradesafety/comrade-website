# AI Agent Operating Guidelines: Comrade Platform

Welcome, Agent. This repository contains the public web platform for **Comrade**, a startup developing personal safety technology for women.

This document (`AGENTS.md`) serves as your operational index and rulebook. For deep architectural breakdowns, navigate to the targeted blueprints in the [`blueprint/`](blueprint/) directory.

---

## 1. Fast Reference & Commands

### 1.1 Environment Setup
```bash
# 1. Activate virtual environment
.venv\Scripts\activate      # Windows (PowerShell/CMD)
source .venv/bin/activate     # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Environment configuration
copy .env.example .env        # Windows
cp .env.example .env          # macOS / Linux
```

### 1.2 Execution & Verification
```bash
# Start local development server (runs on http://127.0.0.1:5000)
python run.py

# Execute automated test suite
pytest

# Execute specific test file or filter
pytest -v
pytest -k "recruitment"
```

---

## 2. Invariant Architecture Principles
Every AI agent operating in this codebase must strictly observe these rules:

1. **Strict Light Theme Only:**
   The Comrade UI is strictly locked to light mode. Do not add dark mode stylesheets, `@media (prefers-color-scheme: dark)`, or dark themes. The page explicitly declares `<meta name="color-scheme" content="light">` and `<meta name="darkreader-lock">`.

2. **Zero Raw Hex Colors in Component Styles:**
   All colors, borders, shadows, spacing, and transitions must reference variables defined in [`app/static/css/variables.css`](file:///c:/Users/praka/Documents/comrade-website/app/static/css/variables.css). Never hardcode hex colors or custom timing functions in component stylesheets.

3. **No Build Step / No JavaScript Bundler:**
   This project does not use Node.js, Webpack, Vite, or npm. All frontend logic is written in vanilla browser ES Modules (`app/static/js/`) and pure modular CSS (`app/static/css/`). Do not introduce npm packages or build toolchains.

4. **Strict Content Security Policy (CSP):**
   Security headers in [`app/security.py`](file:///c:/Users/praka/Documents/comrade-website/app/security.py) forbid unauthorized external scripts and inline scripts/styles. Always write CSS in external stylesheets and JS in discrete `.js` files.

5. **Defense-in-Depth Form Validation:**
   Client-side JavaScript validation (`recruitment-form.js`) is an untrusted UX convenience only. All business logic, input sanitization, honeypot trapping, and rate limiting must be enforced server-side in [`app/routes/recruitment.py`](file:///c:/Users/praka/Documents/comrade-website/app/routes/recruitment.py).

6. **No Client-Side Credentials:**
   Cloud integrations (e.g., Google Apps Script webhook URL) are server-side only. Never expose webhook endpoints, API keys, or service credentials in HTML templates or JavaScript.

7. **Zero Redundancy Rule:**
   Do not create redundant files, duplicate stylesheets, shadow helper scripts, or repetitive documentation. Follow single-source-of-truth patterns already established in the codebase.

---

## 3. Modular Blueprints Index (`blueprint/`)

Refer to these dedicated blueprint documents for deep domain knowledge before performing major edits:

- [**System Architecture Blueprint** (`blueprint/bp-architecture.md`)](blueprint/bp-architecture.md):
  Application factory pattern (`create_app`), blueprint routing (`home_bp`, `pages_bp`, `recruitment_bp`), Vercel serverless entrypoint (`api/index.py`), and global context processors.

- [**Frontend & Design Blueprint** (`blueprint/bp-frontend.md`)](blueprint/bp-frontend.md):
  Design token system (`variables.css`), Jinja2 template hierarchy (`base.html`, `pages/`, `components/`, `macros/`), vanilla ES module architecture, and animation flows.

- [**Recruitment Pipeline Blueprint** (`blueprint/bp-recruitment-pipeline.md`)](blueprint/bp-recruitment-pipeline.md):
  Multi-step internship application form flow, honeypot defense, IP cooldown throttle, payload normalization, and Google Apps Script (`Code.gs`) sheet sync.

- [**Security & Configuration Blueprint** (`blueprint/bp-security-config.md`)](blueprint/bp-security-config.md):
  HTTP security headers, CSP, cookie security policies, CSRF handling (`Flask-WTF`), environment variables, and fail-closed configurations.

- [**Testing & QA Blueprint** (`blueprint/bp-testing-qa.md`)](blueprint/bp-testing-qa.md):
  Automated testing protocols with `pytest`, endpoint smoke test coverage, validation assertions, and pre-commit agent checklist.

---

## 4. Code Modification Protocols

### 4.1 Adding or Modifying a Route
1. Define route handler in the corresponding blueprint (`app/routes/home.py`, `app/routes/pages.py`, or `app/routes/recruitment.py`).
2. Keep controllers lightweight: routes supply data dictionaries and call `render_template`; do not assemble HTML strings in Python.
3. If navigation is affected, update `MAIN_NAV_ITEMS` in [`app/context_processors.py`](file:///c:/Users/praka/Documents/comrade-website/app/context_processors.py).

### 4.2 Updating Templates & UI Components
1. Extend `base.html` for complete pages.
2. Put reusable page sections in `app/templates/components/`.
3. Use Jinja macros (`app/templates/macros/buttons.html`, `icons.html`) for interactive buttons and vector icons.
4. Ensure all images use `url_for('static', filename='...')` and include descriptive `alt` attributes.

### 4.3 Modifying Styles
1. Always check [`variables.css`](file:///c:/Users/praka/Documents/comrade-website/app/static/css/variables.css) first. Use `--comrade-*` tokens for colors, spacing, radii, and transitions.
2. Write component-scoped CSS in `app/static/css/<component>.css`.
3. Link the stylesheet in `app/templates/base.html` in the appropriate cascade position.
4. Add mobile/tablet responsive rules to `app/static/css/responsive.css` or component-specific responsive files if isolated.

