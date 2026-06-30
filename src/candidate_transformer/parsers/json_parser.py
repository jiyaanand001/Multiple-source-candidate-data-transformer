import json
from pathlib import Path

from candidate_transformer.models import CandidateRecord
from candidate_transformer.normalize import clean_text, normalize_email, normalize_phone, normalize_url


def parse_ats_json(path: str | Path | None) -> list[CandidateRecord]:
    if not path:
        return []
    file_path = Path(path)
    if not file_path.exists() or file_path.stat().st_size == 0:
        return []
    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []

    items = data if isinstance(data, list) else [data]
    records: list[CandidateRecord] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        fields = {
            "candidate_id": clean_text(item.get("id") or item.get("candidate_id")),
            "full_name": clean_text(item.get("name") or item.get("full_name")),
            "emails": _list_normalized(item.get("emails") or item.get("email"), normalize_email),
            "phones": _list_normalized(item.get("phones") or item.get("phone"), normalize_phone),
            "headline": clean_text(item.get("headline")),
            "years_experience": item.get("years_experience"),
            "skills": item.get("skills") or [],
        }
        location = item.get("location")
        if isinstance(location, dict):
            fields["location"] = {
                "city": clean_text(location.get("city")),
                "region": clean_text(location.get("region")),
                "country": clean_text(location.get("country")),
            }
        links = _list_normalized(item.get("links"), normalize_url)
        if links:
            fields["links"] = links
        if isinstance(item.get("experience"), list):
            fields["experience"] = item["experience"]
        if isinstance(item.get("education"), list):
            fields["education"] = item["education"]
        records.append(CandidateRecord(source=file_path.name, source_type="ats_json", fields=fields))
    return records


def _list_normalized(value, normalizer):
    if value is None:
        return []
    values = value if isinstance(value, list) else [value]
    return [item for item in (normalizer(str(v)) for v in values) if item]
