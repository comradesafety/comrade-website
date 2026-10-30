"""Comrade Early-Access Waitlist route and submission handler.

GET /waitlist renders the dedicated waitlist page.
POST /waitlist/submit receives submissions via AJAX or HTML form, performs defense-in-depth
server-side validation (honeypot, IP rate-limiting, schema checks), and forwards the
record to the Google Apps Script Web App endpoint backing the Waitlist Google Sheet.
"""

from datetime import datetime, timezone
import json
import re
import time
import urllib.error
import urllib.request

from flask import Blueprint, current_app, jsonify, render_template, request

waitlist_bp = Blueprint("waitlist", __name__)

DEFAULT_WAITLIST_MESSAGE = (
    "Hi Comrade Team,\n\n"
    "I'd like to join the Comrade waitlist and stay updated on what you're building."
)

EMAIL_PATTERN = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,255}\.[^@\s]{2,24}$")
HONEYPOT_FIELD = "website"
MAX_NAME_LENGTH = 150
MAX_EMAIL_LENGTH = 200
MAX_PHONE_LENGTH = 30
MAX_MESSAGE_LENGTH = 2000

_recent_submissions = {}


@waitlist_bp.route("/waitlist", methods=["GET"])
def waitlist_page():
    return render_template(
        "pages/waitlist.html",
        default_message=DEFAULT_WAITLIST_MESSAGE,
        honeypot_field=HONEYPOT_FIELD,
    )


@waitlist_bp.route("/waitlist/submit", methods=["POST"])
def submit_waitlist():
    client_ip = (
        request.headers.get("CF-Connecting-IP")
        or request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
        or request.remote_addr
        or "unknown"
    )

    now = time.time()
    cooldown = current_app.config.get("WAITLIST_SUBMIT_COOLDOWN_SECONDS", 15)

    # Prune expired IP timestamps
    expired_ips = [ip for ip, t in _recent_submissions.items() if now - t > cooldown]
    for ip in expired_ips:
        del _recent_submissions[ip]

    if client_ip in _recent_submissions:
        remaining = int(cooldown - (now - _recent_submissions[client_ip]))
        return (
            jsonify(
                success=False,
                error=f"Please wait {max(1, remaining)} seconds before submitting again.",
            ),
            429,
        )

    # Extract payload (supports both JSON fetch and multipart/form-urlencoded)
    if request.is_json:
        payload = request.get_json(silent=True) or {}
    else:
        payload = request.form.to_dict()

    # Honeypot defense: silently drop bot submissions without alerting them
    if payload.get(HONEYPOT_FIELD):
        current_app.logger.info("Bot trapped in waitlist honeypot (%s).", client_ip)
        return jsonify(success=True)

    errors, cleaned = _validate_waitlist_payload(payload)
    if errors:
        return jsonify(success=False, error="Please check the highlighted fields.", fields=errors), 400

    script_url = current_app.config.get("GOOGLE_SHEET_WAITLIST_URL")
    if not script_url:
        if current_app.debug or current_app.testing:
            current_app.logger.warning(
                "GOOGLE_SHEET_WAITLIST_URL is not set. Local dev mock: waitlist entry simulated for %s (%s).",
                cleaned["name"],
                cleaned["email"],
            )
            _recent_submissions[client_ip] = now
            return jsonify(success=True, dev_mode=True)

        current_app.logger.error(
            "Waitlist submission validated but GOOGLE_SHEET_WAITLIST_URL is not configured; dropping it."
        )
        return (
            jsonify(
                success=False,
                error="Waitlist processing is temporarily unavailable. Please try again later.",
            ),
            503,
        )

    if not _forward_to_waitlist_sheet(script_url, cleaned):
        return (
            jsonify(
                success=False,
                error="Could not sync your submission to our waitlist sheet. Please check your connection and try again.",
            ),
            502,
        )

    _recent_submissions[client_ip] = now
    return jsonify(success=True)


def _validate_waitlist_payload(payload):
    errors = {}
    cleaned = {}

    name = str(payload.get("name", "")).strip()
    if not name:
        errors["name"] = "Full name is required."
    elif len(name) > MAX_NAME_LENGTH:
        errors["name"] = f"Full name must be {MAX_NAME_LENGTH} characters or less."
    else:
        cleaned["name"] = name

    email = str(payload.get("email", "")).strip()
    if not email:
        errors["email"] = "Email address is required."
    elif len(email) > MAX_EMAIL_LENGTH:
        errors["email"] = f"Email must be {MAX_EMAIL_LENGTH} characters or less."
    elif not EMAIL_PATTERN.match(email):
        errors["email"] = "Please enter a valid email address."
    else:
        cleaned["email"] = email

    phone = str(payload.get("phone", "")).strip()
    if phone and len(phone) > MAX_PHONE_LENGTH:
        errors["phone"] = f"Phone number must be {MAX_PHONE_LENGTH} characters or less."
    else:
        cleaned["phone"] = phone if phone else "N/A"

    message = str(payload.get("message", "")).strip()
    if message and len(message) > MAX_MESSAGE_LENGTH:
        errors["message"] = f"Message must be {MAX_MESSAGE_LENGTH} characters or less."
    else:
        cleaned["message"] = message if message else DEFAULT_WAITLIST_MESSAGE

    return errors, cleaned


def _forward_to_waitlist_sheet(script_url, cleaned):
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    row = [
        now_iso,
        cleaned.get("name", ""),
        cleaned.get("email", ""),
        cleaned.get("phone", "N/A"),
        cleaned.get("message", ""),
        "New",
    ]

    payload = {
        "type": "waitlist",
        "action": "waitlist_submission",
        "timestamp": now_iso,
        "name": cleaned.get("name", ""),
        "email": cleaned.get("email", ""),
        "phone": cleaned.get("phone", "N/A"),
        "message": cleaned.get("message", ""),
        "row": row,
    }

    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        script_url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return 200 <= response.status < 300
    except (urllib.error.URLError, TimeoutError) as exc:
        current_app.logger.error("Failed to forward waitlist entry to Google Apps Script: %s", exc)
        return False
