SOURCE_WEIGHT = {
    "csv": 0.9,
    "ats_json": 0.88,
    "resume": 0.82,
    "notes": 0.72,
}


def value_confidence(source_types: list[str], value_quality: float = 1.0) -> float:
    if not source_types:
        return 0.0
    strongest = max(SOURCE_WEIGHT.get(source_type, 0.6) for source_type in source_types)
    agreement_bonus = min(0.12, 0.04 * (len(set(source_types)) - 1))
    return round(min(0.99, (strongest + agreement_bonus) * value_quality), 2)


def overall_confidence(field_confidences: list[float]) -> float:
    if not field_confidences:
        return 0.0
    return round(sum(field_confidences) / len(field_confidences), 2)
