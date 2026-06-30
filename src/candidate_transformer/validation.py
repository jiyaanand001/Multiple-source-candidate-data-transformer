REQUIRED_DEFAULT_FIELDS = ["candidate_id", "full_name", "emails", "phones", "skills", "provenance", "overall_confidence"]


def validate_default_profile(profile: dict) -> list[str]:
    errors = []
    for field in REQUIRED_DEFAULT_FIELDS:
        if field not in profile:
            errors.append(f"Missing field: {field}")
    if not isinstance(profile.get("emails", []), list):
        errors.append("emails must be a list")
    if not isinstance(profile.get("phones", []), list):
        errors.append("phones must be a list")
    if not isinstance(profile.get("skills", []), list):
        errors.append("skills must be a list")
    confidence = profile.get("overall_confidence")
    if confidence is not None and not 0 <= confidence <= 1:
        errors.append("overall_confidence must be between 0 and 1")
    return errors
