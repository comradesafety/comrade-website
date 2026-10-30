# Security & Configuration Blueprint (`bp-security-config.md`)

## 1. Security Architecture & Invariants
Comrade enforces strict defense-in-depth across the application lifecycle.

### 1.1 HTTP Security Headers (`app/security.py`)
Applied globally via `@app.after_request`:
- **Content Security Policy (`Content-Security-Policy`):**
  - `default-src 'self'`
  - `script-src 'self'` (Disallows unauthorized external third-party scripts)
  - `style-src 'self'` (Disallows untrusted third-party injected CSS)
  - `img-src 'self' data:` (Permits self-hosted imagery and base64 data URIs)
  - `font-src 'self'` (Enforces self-hosted webfonts)
  - `connect-src 'self'` (Restricts XHR/Fetch destinations)
  - `object-src 'none'` (Blocks Flash/Java/plugins)
  - `frame-ancestors 'none'` (Prevents iframe clickjacking)
- **Permissions Policy (`Permissions-Policy`):**
  - Completely disables high-risk browser capabilities: `camera=(), microphone=(), geolocation=(), payment=(), usb=()`.
- **Cross-Origin & MIME Guards:**
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `Referrer-Policy: strict-origin-when-cross-origin`
- **HSTS (`Strict-Transport-Security`):**
  - Enforced in production (`max-age=31536000; includeSubDomains`).

---

## 2. Session & Cookie Policy (`config.py`)
- `SESSION_COOKIE_HTTPONLY = True`: Blocks JavaScript `document.cookie` access, preventing XSS-based session hijacking.
- `SESSION_COOKIE_SAMESITE = "Lax"`: Protects against cross-site request forgery while preserving standard navigational referrals.
- `SESSION_COOKIE_SECURE`:
  - `False` in local development (`DevelopmentConfig`).
  - `True` in production (`ProductionConfig`), requiring HTTPS.

---

## 3. CSRF Protection
- Managed via `Flask-WTF` (`CSRFProtect`).
- Initialized on app factory creation (`csrf.init_app(app)`).
- `WTF_CSRF_ENABLED = True`.
- `WTF_CSRF_TIME_LIMIT = None` (avoids unexpected token expiry during lengthy form completion).

---

## 4. Environment Configuration (`config.py`)

```
          [Base Config] (config.Config)
          ├── WTF_CSRF_ENABLED = True
          ├── SESSION_COOKIE_HTTPONLY = True
          ├── SESSION_COOKIE_SAMESITE = "Lax"
          ├── SEND_FILE_MAX_AGE_DEFAULT = 0  (ETag validation)
          └── TEMPLATES_AUTO_RELOAD = True
                 ▲                     ▲
                 │                     │
    [DevelopmentConfig]           [ProductionConfig]
    ├── DEBUG = True              ├── DEBUG = False
    ├── SESSION_COOKIE_SECURE = F ├── SESSION_COOKIE_SECURE = True
    └── Insecure fallback key     └── SECRET_KEY mandatory (fails if empty)
```

### Environment Variables (.env)
| Variable | Required In | Description |
|---|---|---|
| `FLASK_ENV` | Optional | `development` or `production` (defaults safely to `production`). |
| `SECRET_KEY` | **Production** | 64+ char cryptographic key for session signatures. Application fails closed at boot if missing in production. |
| `GOOGLE_APPS_SCRIPT_URL` | Application submissions | Web App HTTPS webhook URL for Google Sheets forwarding. |
| `RECRUITMENT_SUBMIT_COOLDOWN_SECONDS` | Optional | Anti-spam cooldown per IP (default: `30`). |

---

## 5. Fail-Closed Principles for AI Agents
1. **Never hardcode secrets:** Never commit tokens, Webhook URLs, or encryption keys to Git.
2. **Never weaken CSP:** Do not add `'unsafe-eval'` or open wildcards (`*`) to the Content Security Policy without review.
3. **No client-side credentials:** Cloud services (Google Apps Script, databases, external APIs) must only be reached via server-side proxy routes.

