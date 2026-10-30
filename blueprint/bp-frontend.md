# Frontend & Design Blueprint (`bp-frontend.md`)

## 1. Frontend Philosophy & Constraints
The Comrade frontend is built intentionally with **vanilla modern web standards** (ES Modules, CSS Custom Properties, semantic HTML5, Jinja2).
- **No Node.js build step or bundler:** No Webpack, Vite, or Tailwind CLI required. Browser executes standard CSS and JS directly.
- **Light Theme Locked:** `:root { color-scheme: light; }` and `<meta name="color-scheme" content="light">` + `<meta name="darkreader-lock">` in `base.html` lock the interface to light mode. **Never introduce `@media (prefers-color-scheme)` or auto-dark variants.**
- **Strict CSS Token Enforcement:** All colors, radii, shadows, and transitions must reference variables defined in `app/static/css/variables.css`. **Never use raw hex colors or magic spacing numbers in component stylesheets.**

---

## 2. Design Token System (`app/static/css/variables.css`)

| Token Category | Variable Name | Purpose / Value |
|---|---|---|
| **Surfaces** | `--comrade-bg` | Warm cream base canvas (`#f9eee2`) |
| | `--comrade-surface` | Pure white card/section background (`#ffffff`) |
| | `--comrade-surface-soft` | Subtle light cream surface (`#fdf6ee`) |
| | `--comrade-surface-deep`| Alternating section band shade (`#f2e4d2`) |
| **Brand Accent**| `--comrade-primary` | Deep burgundy/magenta brand core (`#970747`) |
| | `--comrade-primary-hover` | Darkened interactive state (`#7a0339`) |
| | `--comrade-primary-light` | Subtle burgundy tint (`rgba(151, 7, 71, 0.04)`) |
| **Typography** | `--comrade-text` | Primary body and heading ink (`#221a18`) |
| | `--comrade-text-muted` | Secondary description ink (`#6f6460`) |
| | `--comrade-font-body` | `"Plus Jakarta Sans", system-ui, sans-serif` |
| **Borders & Shadows** | `--comrade-border` | Subtle divider border (`#e9dccb`) |
| | `--comrade-shadow` | Warm ambient card drop shadow (`rgba(94, 47, 32, 0.14)`) |
| **Radii** | `--comrade-radius-sm` (10px), `--comrade-radius-md` (16px), `--comrade-radius-lg` (28px), `--comrade-radius-pill` (999px) |
| **Transitions** | `--comrade-transition-hover` | 0.22s ease-out (single synchronized hover duration across all elements) |

---

## 3. Template Architecture (`app/templates/`)

```
app/templates/
  base.html                  <-- Top-level shell: SEO, favicons, analytics, CSS/JS links
  pages/                     <-- Route views extending base.html (e.g. home.html, about.html)
  components/                <-- Isolated partials included via {% include ... %}
    navbar.html              <-- Main navigation bar & mobile toggle
    footer.html              <-- Global footer with links & newsletter/contact
    hero.html                <-- Homepage hero layout
    hero-orbit.html          <-- Homepage interactive orbit canvas & labels
    recruitment-form.html    <-- Multi-step hardware recruitment form container
    careers/                 <-- Sub-components dedicated to career page sections
  macros/                    <-- Parametric UI components imported via {% import ... %}
    buttons.html             <-- button() macro for primary/secondary buttons and links
    icons.html               <-- icon() macro for inline vector SVGs
    hero-label.html          <-- hero_label() macro for animated orbit badges
  errors/                    <-- 404.html and 500.html error views
```

### Component Guidelines:
- **Reuse macros:** Use `buttons.html` and `icons.html` instead of writing raw HTML anchor buttons or inline SVG duplicates.
- **Content passing:** Page templates pass structured dictionaries to component partials rather than hardcoding text in subcomponents.

---

## 4. Modular Stylesheets (`app/static/css/`)
Stylesheets are loaded in exact cascading order inside `base.html`:
1. `vendor/bootstrap/css/bootstrap.min.css`: Grid and utility foundation.
2. `variables.css`: Design token definitions on `:root`.
3. `fonts.css`: Self-hosted `@font-face` declaration for Plus Jakarta Sans.
4. `reset.css` & `base.css`: Global baseline, link reset, typography rules.
5. Component stylesheets: `navbar.css`, `hero.css`, `orbit.css`, `buttons.css`, `animations.css`, `footer.css`, `recruitment-form.css`, etc.
6. `responsive.css`: Breakpoint media queries (mobile/tablet layout overrides).

---

## 5. JavaScript Architecture (`app/static/js/`)
All scripts are vanilla ES Modules or discrete browser scripts:
- **`app.js`:** Main application entry module; bootstraps interactive behaviors.
- **`navbar.js`:** Handles header scroll shrinkage, hamburger toggle, and outside-click dismissals.
- **`orbit-animation.js`:** Manages the mathematical orbital motion of brand labels on the hero canvas.
- **`scroll-reveal.js`:** IntersectionObserver-based staggered reveal animations on scroll.
- **`recruitment-form.js`:** Multi-step wizard logic, field-level client validation, progress bar updates, and async POST submission to `/careers/product-development-internship/submit`.

