import re
from datetime import datetime
from urllib.parse import urlparse


SKILL_ALIASES = {
    "js": "JavaScript",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "ts": "TypeScript",
    "py": "Python",
    "python": "Python",
    "react.js": "React",
    "react": "React",
    "node": "Node.js",
    "node.js": "Node.js",
    "sql": "SQL",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "aws": "AWS",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
}

COUNTRY_ALIASES = {
    "india": "IN",
    "in": "IN",
    "united states": "US",
    "usa": "US",
    "us": "US",
    "united kingdom": "GB",
    "uk": "GB",
}


def normalize_email(value: str | None) -> str | None:
    if not value:
        return None
    email = value.strip().lower()
    return email if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) else None


def normalize_phone(value: str | None, default_country_code: str = "+91") -> str | None:
    if not value:
        return None
    raw = value.strip()
    has_plus = raw.startswith("+")
    digits = re.sub(r"\D", "", raw)
    if not digits:
        return None
    if has_plus:
        normalized = f"+{digits}"
    elif len(digits) == 10:
        normalized = f"{default_country_code}{digits}"
    elif len(digits) > 10 and digits.startswith("91"):
        normalized = f"+{digits}"
    else:
        normalized = f"+{digits}"
    return normalized if re.fullmatch(r"\+[1-9]\d{7,14}", normalized) else None


def normalize_skill(value: str | None) -> str | None:
    if not value:
        return None
    cleaned = re.sub(r"\s+", " ", value.strip())
    if not cleaned:
        return None
    return SKILL_ALIASES.get(cleaned.lower(), cleaned.title())


def normalize_skills(values: list[str] | str | None) -> list[str]:
    if values is None:
        return []
    if isinstance(values, str):
        parts = re.split(r"[,;/|]", values)
    else:
        parts = values
    normalized = [normalize_skill(part) for part in parts]
    return sorted({skill for skill in normalized if skill})


def normalize_country(value: str | None) -> str | None:
    if not value:
        return None
    return COUNTRY_ALIASES.get(value.strip().lower(), value.strip().upper())


def normalize_url(value: str | None) -> str | None:
    if not value:
        return None
    url = value.strip()
    if not url:
        return None
    if not re.match(r"^https?://", url):
        url = f"https://{url}"
    parsed = urlparse(url)
    if not parsed.netloc:
        return None
    return url.rstrip("/")


def normalize_link_kind(url: str) -> str:
    lowered = url.lower()
    if "linkedin.com" in lowered:
        return "linkedin"
    if "github.com" in lowered:
        return "github"
    return "other"


def normalize_date(value: str | None) -> str | None:
    if not value:
        return None
    text = value.strip()
    if not text:
        return None
    if re.fullmatch(r"\d{4}-\d{2}", text):
        return text
    if re.fullmatch(r"\d{4}", text):
        return f"{text}-01"

    formats = ["%b %Y", "%B %Y", "%m/%Y", "%Y/%m"]
    for fmt in formats:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m")
        except ValueError:
            continue
    return None


def clean_text(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = re.sub(r"\s+", " ", str(value)).strip()
    return cleaned or None
