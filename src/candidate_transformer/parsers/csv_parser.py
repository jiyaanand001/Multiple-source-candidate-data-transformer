import csv
from pathlib import Path

from candidate_transformer.models import CandidateRecord
from candidate_transformer.normalize import clean_text, normalize_email, normalize_phone


def parse_csv(path: str | Path | None) -> list[CandidateRecord]:
    if not path:
        return []
    file_path = Path(path)
    if not file_path.exists() or file_path.stat().st_size == 0:
        return []

    records: list[CandidateRecord] = []
    with file_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            fields = {
                "candidate_id": clean_text(row.get("candidate_id")),
                "full_name": clean_text(row.get("name") or row.get("full_name")),
                "emails": [email for email in [normalize_email(row.get("email"))] if email],
                "phones": [phone for phone in [normalize_phone(row.get("phone"))] if phone],
                "headline": clean_text(row.get("title") or row.get("headline")),
                "current_company": clean_text(row.get("current_company")),
            }
            location = {
                "city": clean_text(row.get("city")),
                "region": clean_text(row.get("region")),
                "country": clean_text(row.get("country")),
            }
            if any(location.values()):
                fields["location"] = location
            records.append(CandidateRecord(source=file_path.name, source_type="csv", fields=fields))
    return records
