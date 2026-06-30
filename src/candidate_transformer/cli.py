import argparse
import json
from pathlib import Path

from candidate_transformer.merge import merge_records
from candidate_transformer.parsers.csv_parser import parse_csv
from candidate_transformer.parsers.json_parser import parse_ats_json
from candidate_transformer.parsers.notes_parser import parse_notes
from candidate_transformer.parsers.resume_parser import parse_resume_text
from candidate_transformer.projection import project_profile
from candidate_transformer.validation import validate_default_profile


def main() -> None:
    parser = argparse.ArgumentParser(description="Transform messy candidate data into a clean JSON profile.")
    parser.add_argument("--csv", help="Recruiter CSV export")
    parser.add_argument("--ats", help="ATS JSON blob")
    parser.add_argument("--notes", help="Recruiter notes text")
    parser.add_argument("--resume", help="Resume text file")
    parser.add_argument("--config", help="Runtime output config JSON")
    parser.add_argument("--canonical-out", default="outputs/canonical_profile.json")
    parser.add_argument("--out", default="outputs/projected_profile.json")
    args = parser.parse_args()

    records = []
    records.extend(parse_csv(args.csv))
    records.extend(parse_ats_json(args.ats))
    records.extend(parse_notes(args.notes))
    records.extend(parse_resume_text(args.resume))

    profile = merge_records(records)
    errors = validate_default_profile(profile)
    if errors:
        raise SystemExit("Validation failed:\n" + "\n".join(errors))

    config = _load_json(args.config) if args.config else None
    projected = project_profile(profile, config)

    _write_json(args.canonical_out, profile)
    _write_json(args.out, projected)
    print(json.dumps(projected, indent=2, sort_keys=True))


def _load_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _write_json(path: str, data: dict) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
