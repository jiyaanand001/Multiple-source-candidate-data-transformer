from collections import defaultdict
from typing import Any

from candidate_transformer.confidence import overall_confidence, value_confidence
from candidate_transformer.models import CandidateRecord, Evidence
from candidate_transformer.normalize import (
    clean_text,
    normalize_country,
    normalize_date,
    normalize_link_kind,
    normalize_skill,
    normalize_skills,
)


FIELD_PRIORITY = {
    "candidate_id": ["csv", "ats_json", "resume", "notes"],
    "full_name": ["csv", "ats_json", "resume", "notes"],
    "headline": ["ats_json", "csv", "resume", "notes"],
    "years_experience": ["ats_json", "notes", "resume", "csv"],
}


def merge_records(records: list[CandidateRecord]) -> dict[str, Any]:
    evidence = _collect_evidence(records)
    profile: dict[str, Any] = {
        "candidate_id": _pick_scalar(evidence, "candidate_id"),
        "full_name": _pick_scalar(evidence, "full_name"),
        "emails": _pick_list(evidence, "emails"),
        "phones": _pick_list(evidence, "phones"),
        "location": _merge_location(evidence),
        "links": _merge_links(evidence),
        "headline": _pick_scalar(evidence, "headline"),
        "years_experience": _pick_scalar(evidence, "years_experience"),
        "skills": _merge_skills(evidence),
        "experience": _merge_experience(evidence),
        "education": _merge_education(evidence),
    }
    profile["provenance"] = _provenance(evidence)
    profile["overall_confidence"] = overall_confidence(_field_confidences(profile))
    return profile


def _collect_evidence(records: list[CandidateRecord]) -> dict[str, list[Evidence]]:
    evidence: dict[str, list[Evidence]] = defaultdict(list)
    for record in records:
        for field, value in record.fields.items():
            if value in (None, "", [], {}):
                continue
            if field == "skills":
                value = normalize_skills(value)
            if field == "experience":
                value = [_normalize_experience(item) for item in value if isinstance(item, dict)]
            if field == "education":
                value = [_normalize_education(item) for item in value if isinstance(item, dict)]
            evidence[field].append(Evidence(field, value, record.source, f"parsed_{record.source_type}", record.source_type))
    return evidence


def _pick_scalar(evidence: dict[str, list[Evidence]], field: str):
    values = evidence.get(field, [])
    if not values:
        return None
    expanded = []
    for item in values:
        value = clean_text(str(item.value)) if item.value is not None else None
        if value:
            expanded.append(Evidence(field, value, item.source, item.method, item.source_type))
    if not expanded:
        return None
    return _best_value(expanded, field).value


def _pick_list(evidence: dict[str, list[Evidence]], field: str) -> list[str]:
    grouped: dict[str, list[Evidence]] = defaultdict(list)
    for item in evidence.get(field, []):
        values = item.value if isinstance(item.value, list) else [item.value]
        for value in values:
            if value:
                grouped[str(value)].append(Evidence(field, str(value), item.source, item.method, item.source_type))
    return sorted(grouped, key=lambda value: (-len(grouped[value]), value))


def _merge_location(evidence: dict[str, list[Evidence]]) -> dict[str, str | None]:
    result = {"city": None, "region": None, "country": None}
    location_items = [item for item in evidence.get("location", []) if isinstance(item.value, dict)]
    for part in result:
        part_evidence = []
        for item in location_items:
            value = item.value.get(part)
            if value:
                if part == "country":
                    value = normalize_country(value)
                part_evidence.append(Evidence(f"location.{part}", value, item.source, item.method, item.source_type))
        if part_evidence:
            result[part] = _best_value(part_evidence, f"location.{part}").value
    return result


def _merge_links(evidence: dict[str, list[Evidence]]) -> list[dict[str, str]]:
    urls = _pick_list(evidence, "links")
    return [{"kind": normalize_link_kind(url), "url": url} for url in urls]


def _merge_skills(evidence: dict[str, list[Evidence]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[Evidence]] = defaultdict(list)
    for item in evidence.get("skills", []):
        skills = item.value if isinstance(item.value, list) else [item.value]
        for skill in skills:
            normalized = normalize_skill(str(skill))
            if normalized:
                grouped[normalized].append(Evidence("skills", normalized, item.source, item.method, item.source_type))

    output = []
    for skill in sorted(grouped):
        source_types = [item.source_type for item in grouped[skill]]
        output.append(
            {
                "name": skill,
                "confidence": value_confidence(source_types),
                "sources": sorted({item.source for item in grouped[skill]}),
            }
        )
    return output


def _merge_experience(evidence: dict[str, list[Evidence]]) -> list[dict[str, Any]]:
    merged: dict[tuple[str, str], dict[str, Any]] = {}
    for item in evidence.get("experience", []):
        for exp in item.value:
            key = ((exp.get("company") or "").lower(), (exp.get("title") or "").lower())
            if not key[0] and not key[1]:
                continue
            merged.setdefault(key, exp)
    return sorted(merged.values(), key=lambda exp: (exp.get("start") or "9999-99", exp.get("company") or ""))


def _merge_education(evidence: dict[str, list[Evidence]]) -> list[dict[str, Any]]:
    merged: dict[tuple[str, str], dict[str, Any]] = {}
    for item in evidence.get("education", []):
        for edu in item.value:
            key = ((edu.get("institution") or "").lower(), (edu.get("degree") or "").lower())
            if not key[0] and not key[1]:
                continue
            merged.setdefault(key, edu)
    return sorted(merged.values(), key=lambda edu: (edu.get("end_year") or 9999, edu.get("institution") or ""))


def _best_value(items: list[Evidence], field: str) -> Evidence:
    priority = FIELD_PRIORITY.get(field, ["csv", "ats_json", "resume", "notes"])

    def score(item: Evidence):
        same_value_count = sum(1 for other in items if other.value == item.value)
        source_rank = priority.index(item.source_type) if item.source_type in priority else len(priority)
        return (-same_value_count, source_rank, str(item.value))

    return sorted(items, key=score)[0]


def _normalize_experience(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "company": clean_text(item.get("company")),
        "title": clean_text(item.get("title")),
        "start": None if str(item.get("start", "")).lower() == "present" else normalize_date(str(item.get("start"))) if item.get("start") else None,
        "end": None if str(item.get("end", "")).lower() == "present" else normalize_date(str(item.get("end"))) if item.get("end") else None,
        "summary": clean_text(item.get("summary")),
    }


def _normalize_education(item: dict[str, Any]) -> dict[str, Any]:
    end_year = item.get("end_year")
    try:
        end_year = int(end_year) if end_year is not None else None
    except (TypeError, ValueError):
        end_year = None
    return {
        "institution": clean_text(item.get("institution")),
        "degree": clean_text(item.get("degree")),
        "field": clean_text(item.get("field")),
        "end_year": end_year,
    }


def _provenance(evidence: dict[str, list[Evidence]]) -> list[dict[str, str]]:
    rows = []
    for field in sorted(evidence):
        for item in evidence[field]:
            rows.append({"field": field, "source": item.source, "method": item.method})
    return rows


def _field_confidences(profile: dict[str, Any]) -> list[float]:
    scores = []
    for skill in profile.get("skills", []):
        scores.append(skill["confidence"])
    for field in ["candidate_id", "full_name", "emails", "phones", "headline"]:
        if profile.get(field):
            scores.append(0.9)
    return scores
