# Multi-Source Candidate Data Transformer - Technical Design

## Problem

Candidate data arrives from many places: recruiter CSV exports, ATS JSON, resumes, and recruiter notes. These sources can be incomplete, duplicated, or conflicting. The goal is to produce one canonical candidate profile that is clean, deterministic, explainable, and configurable at output time.

## Pipeline

1. **Detect and parse**: Each input source is parsed by a source-specific parser. CSV and ATS JSON are treated as structured sources. Resume and notes text are treated as unstructured sources and parsed with deterministic regular expressions and simple section rules.
2. **Normalize**: Emails are lowercased, phones are converted to an E.164-like format, countries are converted to ISO-style codes where known, dates are converted to `YYYY-MM`, URLs are made absolute, and skills are mapped to canonical names such as `py -> Python` and `postgres -> PostgreSQL`.
3. **Merge**: Parsed records become evidence items. Scalar fields use an agreement-first policy with source priority as a tie-breaker. List fields are deduplicated and sorted deterministically. Skills keep value-level confidence and sources.
4. **Confidence**: Each value gets a transparent score using source reliability and cross-source agreement. Structured sources receive slightly higher identity weight; unstructured sources help strengthen skills and experience.
5. **Project**: The internal canonical profile is separate from the final output. A runtime config selects fields, renames fields, maps from canonical paths, toggles confidence/provenance, and chooses how missing values are handled.
6. **Validate**: The default profile is checked for required keys and basic shape before writing JSON output.

## Canonical Schema

The canonical profile contains `candidate_id`, `full_name`, `emails`, `phones`, `location`, `links`, `headline`, `years_experience`, `skills`, `experience`, `education`, `provenance`, and `overall_confidence`. This schema is intentionally richer than a custom output so downstream products can request different projections without changing pipeline code.

## Merge and Conflict Policy

For identity fields such as name and candidate ID, structured sources are preferred when agreement is tied. For skills and experience, resume and notes are useful because they often contain richer detail, but repeated values across sources receive higher confidence. Alternate list values such as multiple emails are preserved instead of thrown away. The same input always produces the same sorted output.

## Runtime Config

The projection layer accepts config fields with `path`, optional `from`, `type`, optional `required`, and optional `normalize`. Missing values can be returned as `null`, omitted, or treated as errors. This keeps the canonical record stable while allowing configurable output schemas.

## Edge Cases

- Missing or empty files return no records and do not crash the run.
- Malformed JSON returns no records instead of stopping the pipeline.
- Duplicate emails, phones, links, and skills are deduplicated.
- Conflicting names prefer structured evidence unless another value has stronger agreement.
- Unknown countries and skills are preserved in a cleaned form instead of guessed incorrectly.

## Deliberately Left Out

This submission does not call external APIs, scrape LinkedIn/GitHub, parse binary PDF/DOCX files, or use machine learning extraction. Those would improve coverage but add reliability, privacy, and dependency risks. The project focuses on a correct, explainable, deterministic core.
