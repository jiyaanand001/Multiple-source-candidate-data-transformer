import re
from pathlib import Path

from candidate_transformer.models import CandidateRecord
from candidate_transformer.normalize import normalize_email, normalize_phone, normalize_skills, normalize_url


def parse_notes(path: str | Path | None) -> list[CandidateRecord]:
    if not path:
        return []
    file_path = Path(path)
    if not file_path.exists() or file_path.stat().st_size == 0:
        return []
    text = file_path.read_text(encoding="utf-8", errors="ignore")
    fields = _extract_text_fields(text)
    return [CandidateRecord(source=file_path.name, source_type="notes", fields=fields)]


def _extract_text_fields(text: str) -> dict:
    emails = sorted({email for email in (normalize_email(x) for x in re.findall(r"[\w.+-]+@[\w.-]+\.\w+", text)) if email})
    phones = sorted({phone for phone in (normalize_phone(x) for x in re.findall(r"(?:\+\d[\d\s().-]{7,}\d|\b\d{10}\b)", text)) if phone})
    links = sorted({url for url in (normalize_url(x) for x in re.findall(r"(?:https?://)?(?:www\.)?(?:linkedin|github)\.com/[^\s,;]+", text, re.I)) if url})

    fields = {"emails": emails, "phones": phones, "links": links}

    name_match = re.search(r"(?:candidate|name)\s*:\s*([A-Z][A-Za-z .'-]+)", text, re.I)
    if name_match:
        fields["full_name"] = name_match.group(1).strip()

    headline_match = re.search(r"(?:headline|title)\s*:\s*(.+)", text, re.I)
    if headline_match:
        fields["headline"] = headline_match.group(1).strip()

    years_match = re.search(r"(\d+(?:\.\d+)?)\+?\s+years?", text, re.I)
    if years_match:
        fields["years_experience"] = float(years_match.group(1))

    skills_match = re.search(r"skills?\s*:\s*(.+)", text, re.I)
    if skills_match:
        fields["skills"] = normalize_skills(skills_match.group(1))

    return fields
