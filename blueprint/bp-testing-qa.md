# Testing & Quality Assurance Blueprint (`bp-testing-qa.md`)

## 1. Testing Philosophy & Scope
Quality assurance in Comrade emphasizes lightweight, high-confidence regression testing. Since the codebase relies on server-rendered Jinja2 templates and strict backend validation, testing focuses on:
1. **Route availability & status code verification.**
2. **Security header propagation across every HTTP response.**
3. **Form validation, honeypot traps, and anti-abuse limits.**
4. **Error handling (404 and 500 behavior).**

---

## 2. Test Execution
Automated tests are written with `pytest`:

```bash
# Run complete test suite
pytest

# Run tests with verbose output
pytest -v

# Run tests matching a specific pattern
pytest -k "recruitment"
```

---

## 3. Recommended Test Suite Matrix

### 3.1 Route Smoke & Security Header Tests
Each endpoint must verify:
- Response HTTP status `200 OK`.
- Header presence: `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`.
- Expected page title or marker text in rendered HTML.

Endpoints covered:
- `/` (`home.index`)
- `/about` (`pages.about`)
- `/vision` (`pages.vision`)
- `/products` (`pages.products`)
- `/careers` (`pages.careers`)
- `/contact` (`pages.contact`)
- `/careers/product-development-internship` (redirects to `/careers#application`)
- `/favicon.ico`
- `/robots.txt`
- `/sitemap.xml`

### 3.2 Recruitment Submission Verification
- **Valid payload:** Sends valid JSON payload, mocks `urllib.request.urlopen`, expects `{"status": "success", "message": ...}`.
- **Honeypot trap:** Sends payload with populated `company_website` field; verifies silent `200 OK` return without calling upstream webhook.
- **Field constraints:** Submits payload exceeding `MAX_SHORT_TEXT`, `MAX_LONG_TEXT`, or invalid email format; verifies `400 Bad Request` with descriptive field error.
- **Cooldown rate limit:** Submits twice consecutively from same IP; verifies `429 Too Many Requests` on subsequent attempt within cooldown window.

### 3.3 Error Handler Verification
- Requesting `/non-existent-route-xyz` returns status `404` and renders `errors/404.html`.

---

## 4. Agent Pre-Commit QA Checklist
Before concluding any modification or adding features, agents must verify:
- [ ] No raw hex color codes introduced (use `--comrade-*` tokens).
- [ ] No inline scripts or inline CSS styles introduced (violates CSP).
- [ ] Light theme preserved; no dark-mode overrides or media queries added.
- [ ] `FLASK_ENV=development python run.py` boots cleanly without import errors.
- [ ] Automated tests pass (`pytest`).
- [ ] No uncommitted scratch files or unnecessary duplicate code left behind.

