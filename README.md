# Candidate Data Transformer

A clean internship-assignment implementation of a multi-source candidate data transformer. It reads messy candidate information from structured and unstructured sources, normalizes values, merges conflicts, tracks provenance, assigns confidence, and writes configurable JSON output.

## Features

- Handles structured sources: recruiter CSV and ATS JSON.
- Handles unstructured sources: recruiter notes and resume text.
- Normalizes emails, phone numbers, dates, countries, URLs, and skills.
- Merges duplicate or conflicting values into one canonical profile.
- Tracks provenance for every parsed field.
- Computes explainable confidence scores.
- Supports runtime-configurable output without code changes.
- Avoids external APIs and network dependencies.
- Includes tests and sample input/output data.

## Project Structure

```text
candidate-data-transformer/
  README.md
  design.md
  pyproject.toml
  run.py
  src/candidate_transformer/
    cli.py
    models.py
    normalize.py
    merge.py
    confidence.py
    projection.py
    validation.py
    parsers/
  data/samples/
  outputs/
  tests/
```

## Setup

Python 3.10+ is enough. No third-party runtime packages are required.

## Run

From the project root:

```bash
python run.py \
  --csv data/samples/recruiter_export.csv \
  --ats data/samples/ats_profile.json \
  --notes data/samples/recruiter_notes.txt \
  --resume data/samples/resume.txt \
  --config data/samples/output_config.json \
  --canonical-out outputs/canonical_profile.json \
  --out outputs/projected_profile.json
```

This writes:

- `outputs/canonical_profile.json`: the full internal canonical profile.
- `outputs/projected_profile.json`: the config-shaped output.

## Test

```bash
python -m unittest discover -s tests
```

## Configurable Output

The runtime config controls the final JSON shape:

```json
{
  "fields": [
    { "path": "id", "from": "candidate_id", "type": "string", "required": true },
    { "path": "name", "from": "full_name", "type": "string", "required": true },
    { "path": "primary_email", "from": "emails[0]", "type": "string" },
    { "path": "skills", "from": "skills[].name", "type": "string[]" }
  ],
  "include_confidence": true,
  "include_provenance": true,
  "on_missing": "null"
}
```

The config can select fields, rename fields, map from canonical paths, include or remove confidence/provenance, and decide how missing values are handled.

## Merge Policy

The merge process uses evidence from all parsed sources:

- Identity fields prefer structured sources when agreement is tied.
- Repeated values across sources receive higher confidence.
- List values such as emails, phones, links, and skills are deduplicated.
- Skills preserve their own sources and confidence scores.
- Output ordering is deterministic.

## Confidence Scoring

Confidence is intentionally simple and explainable:

- Each source type has a reliability weight.
- Values appearing in multiple source types receive an agreement bonus.
- Scores are capped at `0.99`.
- `overall_confidence` is an average of important field and skill confidence values.

## Edge Cases Handled

- Missing files.
- Empty files.
- Malformed ATS JSON.
- Duplicate emails, phones, links, and skills.
- Conflicting names or headlines.
- Unknown countries or skills.
- Missing config paths.

## Assumptions and Limitations

- Resume input is plain text, not binary PDF/DOCX.
- LinkedIn and GitHub are treated as profile URLs, not live API calls.
- Extraction from unstructured text is rule-based and deterministic.
- The project avoids AI APIs so the same inputs always produce the same outputs.

## Demo Video Talking Points

1. Run the CLI command end to end.
2. Show the canonical profile and projected profile.
3. Explain the separation between canonical record and configurable projection.
4. Explain one conflict example: structured source wins identity ties, but repeated values increase confidence.
5. Mention one edge case: malformed JSON or missing files do not crash the pipeline.
