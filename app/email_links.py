"""Email links shared by contact touchpoints on the site.

Supports standard RFC 6068 mailto: links configured for universal compatibility
across Android, iOS, and desktop web browsers, alongside Gmail web-compose fallbacks.
"""

from urllib.parse import quote, urlencode

COMRADE_EMAIL = "comradessafety@gmail.com"


def mailto_url(to: str = COMRADE_EMAIL, subject: str | None = None, body: str | None = None) -> str:
    """Build a standard RFC 6068 mailto: URI.

    Uses quote(..., safe='') to ensure spaces are encoded as %20 (not +)
    and special characters are safely escaped. This guarantees consistent
    parsing across Android intent handlers, iOS Mail, and desktop email clients.
    """
    parts = []
    if subject:
        parts.append(f"subject={quote(subject, safe='')}")
    if body:
        parts.append(f"body={quote(body, safe='')}")

    if parts:
        return f"mailto:{to}?{'&'.join(parts)}"
    return f"mailto:{to}"


def gmail_compose_url(to: str = COMRADE_EMAIL, subject: str | None = None, body: str | None = None) -> str:
    """Build a Gmail web-compose URL."""
    params = {"view": "cm", "fs": "1", "to": to}
    if subject:
        params["su"] = subject
    if body:
        params["body"] = body
    return "https://mail.google.com/mail/?" + urlencode(params)
