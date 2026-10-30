# Recruitment Pipeline Blueprint (`bp-recruitment-pipeline.md`)

## 1. System Overview
The recruitment system accepts job applications for Comrade's **Electronics & Hardware Intern** role. It couples a multi-step client wizard with an anti-abuse, validating server endpoint in Flask, forwarding verified records to a private Google Apps Script Web App backed by Google Sheets.

```
+--------------------+        JSON POST        +--------------------+
|  Candidate Browser | ---------------------> |  Flask Application |
| recruitment-form.js|                        |   recruitment.py   |
+--------------------+                        +---------+----------+
                                                        |
                 Server-Side Checks:                    |
                 - Honeypot check                       |
                 - IP cooldown throttle                 |
                 - Strict schema validation             |
                                                        |
                                       HTTPS Webhook    |
                                       Forward (urllib) v
                                              +--------------------+
                                              | Google Apps Script |
                                              |      Code.gs       |
                                              +---------+----------+
                                                        |
                                 +----------------------+----------------------+
                                 |                                             |
                     +-----------v-----------+                     +-----------v-----------+
                     |     Google Sheet      |                     | HTML Email Alerts     |
                     |   "Applications V2"   |                     | Candidate + Recruiter |
                     +-----------------------+                     +-----------------------+
```

---

## 2. Single Source of Truth (`app/routes/recruitment.py`)
Role parameters are defined exclusively in `app/routes/recruitment.py` and imported by `pages.py` to prevent drift:
- `ROLE_TITLE = "Electronics & Hardware Intern"`
- `ROLE_TEAM = "Comrade · Hardware team"`
- `OPEN_POSITIONS = "1–3 positions"`
- `ROLE_TYPE = "Unpaid internship"`
- `ROLE_FOCUS = "Product development"`
- `ROLE_AREA = "Hardware + Embedded"`
- `ROLE_STAGE = "Prototype → MVP"`

---

## 3. Four-Step Application Workflow

| Step | Section Name | Key Fields Collected |
|---|---|---|
| **Step 1** | Personal & Academic | Full Name, Email, Phone, College/University, Degree/Major |
| **Step 2** | Technical Proficiency | 1-5 scale ratings on: Analog Electronics, Digital Electronics, Microcontrollers, PCB Design, Hardware Prototyping |
| **Step 3** | Engineering Projects | Challenging Project narrative (text), LinkedIn URL, GitHub / Portfolio URL |
| **Step 4** | Commitment & Ethics | Weekly Hours, Duration, Working Mode, Motivation, 3 mandatory legal/internship acknowledgments |

---

## 4. Multi-Layer Validation & Anti-Abuse

### 4.1 Client-Side (`app/static/js/recruitment-form.js`)
- UX convenience only (real-time error badges, step progression gating).
- **Never trusted as a security barrier.**

### 4.2 Server-Side (`app/routes/recruitment.py`)
- **Honeypot Trap:** Hidden field `company_website` must remain empty. If populated by a bot, the request is silently dropped with a mock success response (`200 OK`) without notifying the bot or sending data downstream.
- **In-Memory IP Cooldown:** Uses `_recent_submissions` dictionary with an IP cooldown window (`RECRUITMENT_SUBMIT_COOLDOWN_SECONDS`, default 30s) to prevent spam flooding.
- **Data Type & Length Enforcement:**
  - `EMAIL_PATTERN` regex check for valid email syntax.
  - Short text limited to `MAX_SHORT_TEXT = 200` characters.
  - Long narratives limited to `MAX_LONG_TEXT = 4000` characters.
  - URLs limited to `MAX_URL_LENGTH = 300` characters.
  - Skill levels strictly whitelisted against `SKILL_SCALE_OPTIONS` ("Beginner" to "Advanced").
  - Mandatory boolean acknowledgement fields checked.

---

## 5. Google Apps Script Bridge (`google-apps-script/Code.gs`)
- **Zero Client Credential Exposure:** The Google Apps Script URL (`GOOGLE_APPS_SCRIPT_URL`) is kept in server environment variables. The browser never connects to Google directly.
- **Forwarding Mechanism:** Flask issues a server-to-server outbound HTTPS POST request via Python's standard `urllib.request`.
- **Apps Script Execution:**
  - Appends submission row to Google Sheet tab `"Applications V2"`.
  - Sends a branded candidate receipt confirmation email.
  - Sends an alert email to Comrade's recruitment inbox (`comradessafety@gmail.com`).
  - Sets application review status default to `"New"`.

