import re
from pathlib import Path

from candidate_transformer.models import CandidateRecord
from candidate_transformer.normalize import normalize_email, normalize_phone, normalize_skills, normalize_url


def parse_resume_text(path: str | Path | None) -> list[CandidateRecord]:
    if not path:
        return []
    file_path = Path(path)
    if not file_path.exists() or file_path.stat().st_size == 0:
        return []
    text = file_path.read_text(encoding="utf-8", errors="ignore")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    fields = {
        "emails": sorted({email for email in (normalize_email(x) for x in re.findall(r"[\w.+-]+@[\w.-]+\.\w+", text)) if email}),
        "phones": sorted({phone for phone in (normalize_phone(x) for x in re.findall(r"(?:\+\d[\d\s().-]{7,}\d|\b\d{10}\b)", text)) if phone}),
        "links": sorted({url for url in (normalize_url(x) for x in re.findall(r"(?:https?://)?(?:www\.)?(?:linkedin|github)\.com/[^\s,;]+", text, re.I)) if url}),
    }
    if lines:
        fields["full_name"] = lines[0]
    if len(lines) > 1:
        fields["headline"] = lines[1]

    skill_line = _section_line(text, "Skills")
    if skill_line:
        fields["skills"] = normalize_skills(skill_line)

    fields["experience"] = _extract_experience(lines)
    fields["education"] = _extract_education(lines)
    return [CandidateRecord(source=file_path.name, source_type="resume", fields=fields)]


def _section_line(text: str, heading: str) -> str | None:
    match = re.search(rf"{heading}\s*:\s*(.+)", text, re.I)
    return match.group(1).strip() if match else None


def _extract_experience(lines: list[str]) -> list[dict]:
    experience = []
    pattern = re.compile(r"(.+?)\s+at\s+(.+?)\s+\((\w+\s+\d{4})\s*-\s*(Present|\w+\s+\d{4})\)", re.I)
    for line in lines:
        match = pattern.search(line)
        if match:
            experience.append(
                {
                    "title": match.group(1).strip(),
                    "company": match.group(2).strip(),
                    "start": match.group(3).strip(),
                    "end": match.group(4).strip(),
                    "summary": None,
                }
            )
    return experience


def _extract_education(lines: list[str]) -> list[dict]:
    education = []
    pattern = re.compile(r"(B\.?Tech|M\.?Tech|Bachelor|Master|MBA).+?in\s+(.+?),\s+(.+?),\s+(\d{4})", re.I)
    for line in lines:
        match = pattern.search(line)
        if match:
            education.append(
                {
                    "degree": match.group(1).replace(".", ""),
                    "field": match.group(2).strip(),
                    "institution": match.group(3).strip(),
                    "end_year": int(match.group(4)),
                }
            )
    return education
