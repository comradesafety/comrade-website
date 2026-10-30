# Architecture Blueprint (`bp-architecture.md`)

## 1. System Overview
Comrade's web platform is built with **Flask 3** following the Application Factory pattern. It renders server-side Jinja2 templates without an intermediate JavaScript frontend framework or heavy bundler. The application is architected for dual-target execution:
1. **Local Development / Traditional WSGI:** Executed via `run.py` using Python's built-in development server or standard WSGI servers (Gunicorn, uWSGI).
2. **Serverless Deployment (Vercel):** Executed via `api/index.py`, exposing the WSGI `app` callable directly to Vercel's Python runtime.

```
                    +--------------------------------+
                    |    Client Browser Request      |
                    +---------------+----------------+
                                    |
                    +---------------+----------------+
                    |     Security Headers Layer     | (app/security.py)
                    +---------------+----------------+
                                    |
            +-----------------------+-----------------------+
            |                                               |
+-----------v-----------+                       +-----------v-----------+
|    Static Asset       |                       |   Route Blueprints    |
| (app/static/*)        |                       |   (app/routes/*)      |
+-----------------------+                       +-----------+-----------+
                                                            |
                        +-----------------------------------+-----------------------------------+
                        |                                   |                                   |
            +-----------v-----------+           +-----------v-----------+           +-----------v-----------+
            |      home_bp          |           |      pages_bp         |           |    recruitment_bp     |
            | (app/routes/home.py)  |           | (app/routes/pages.py) |           |(app/routes/recruitment|
            +-----------+-----------+           +-----------+-----------+           +-----------+-----------+
                        |                                   |                                   |
                        +-----------------------------------+-----------------------------------+
                                                            |
                                                +-----------v-----------+
                                                |  Context Processors   | (app/context_processors.py)
                                                +-----------+-----------+
                                                            |
                                                +-----------v-----------+
                                                | Jinja2 Template Shell | (app/templates/base.html)
                                                +-----------------------+
```

---

## 2. Application Factory (`app/__init__.py`)
The factory function `create_app()` initializes and configures the Flask instance:
- **Instance-relative config:** `instance_relative_config=True` allows local overrides from `instance/`.
- **Environment selection:** Reads `FLASK_ENV` via `config.get_config()`.
- **Secret Key validation:** Enforces a non-empty `SECRET_KEY` in production; provides a fallback warning key only in debug/development mode.
- **Extensions initialization:**
  - `csrf = CSRFProtect()` initialized via `csrf.init_app(app)`.
- **Registry hooks:**
  - `apply_security_headers(app)`: Registers global `@app.after_request` security headers.
  - `register_blueprints(app)`: Mounts modular blueprints.
  - `register_error_handlers(app)`: Registers handlers for 404 and 500 HTTP status codes.
  - `register_context_processors(app)`: Injects navigation, current year, and waitlist mailto anchors globally into Jinja context.

---

## 3. Route Blueprints (`app/routes/`)

### 3.1 `home_bp` (`app/routes/home.py`)
- **Prefix:** `/`
- **Endpoints:**
  - `GET /`: Homepage (`pages/home.html`). Passes `ORBIT_LABELS` (coordinates and icons for Freedom, Safety, Confidence, Strength).
  - `GET /favicon.ico`: Direct send from `static/images/` to prevent browser fallback 404s.
  - `GET /robots.txt`: Direct `Response` object with plain-text robot crawler permissions and sitemap link.
  - `GET /sitemap.xml`: Generates clean XML sitemap with all active canonical URLs.

### 3.2 `pages_bp` (`app/routes/pages.py`)
- **Endpoints:**
  - `GET /about`: Brand story, philosophy, values, and core team member cards.
  - `GET /vision`: Mission statement, problem landscape, and long-term ambition.
  - `GET /products`: Product ethos, discreet hardware-software integration approach.
  - `GET /careers`: Career philosophy, working culture, and hardware internship overview.
  - `GET /contact`: Direct communication channels (Email waitlist, Instagram, LinkedIn).
- **Design Rule:** Routes remain pure controllers; presentation details stay in templates and layout components.

### 3.3 `recruitment_bp` (`app/routes/recruitment.py`)
- **Endpoints:**
  - `GET /careers/product-development-internship`: Permanent redirect (302) to `/careers#application` ensuring legacy bookmarks land seamlessly on the integrated form.
  - `POST /careers/product-development-internship/submit`: Ingests application JSON payload, validates, applies honeypot and IP rate limiting, then forwards server-to-server to Google Apps Script.

---

## 4. Shared Context & Error Handling

### 4.1 Context Processors (`app/context_processors.py`)
- `inject_navigation()`: Exposes `MAIN_NAV_ITEMS` (tuples of route name and label) for synchronized rendering between navbar and footer.
- `inject_current_year()`: Injects current UTC year (`current_year`) for dynamic copyright dates.
- `inject_waitlist_cta()`: Provides `waitlist_email_href`, `comrade_email_href`, and social links generated via `app/email_links.py` and `app/social_links.py`.

### 4.2 Error Handlers (`app/errors.py`)
- `404 Not Found`: Renders `errors/404.html` with HTTP status 404.
- `500 Internal Server Error`: Logs error and traceback, then renders `errors/500.html` with HTTP status 500.

---

## 5. Deployment & Execution Entry Points
- **Local Dev (`run.py`):** Instantiates `app = create_app()` and runs `app.run(debug=True, host="127.0.0.1", port=5000)`.
- **Vercel Serverless (`api/index.py`):** Instantiates `app = create_app()` at module level for WSGI consumption by Vercel serverless functions.

