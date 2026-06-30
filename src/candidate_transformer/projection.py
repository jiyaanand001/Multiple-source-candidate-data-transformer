from typing import Any


def project_profile(profile: dict[str, Any], config: dict[str, Any] | None) -> dict[str, Any]:
    if not config:
        return profile

    output: dict[str, Any] = {}
    on_missing = config.get("on_missing", "null")
    for field in config.get("fields", []):
        path = field["path"]
        source_path = field.get("from", path)
        value = resolve_path(profile, source_path)
        if value is None:
            if field.get("required") and on_missing == "error":
                raise ValueError(f"Missing required field: {source_path}")
            if on_missing == "omit":
                continue
        set_path(output, path, value)

    if config.get("include_confidence", False):
        output["overall_confidence"] = profile.get("overall_confidence")
    if config.get("include_provenance", False):
        output["provenance"] = profile.get("provenance", [])
    return output


def resolve_path(data: Any, path: str) -> Any:
    if "[]" in path:
        before, after = path.split("[]", 1)
        collection = resolve_path(data, before)
        if not isinstance(collection, list):
            return []
        suffix = after[1:] if after.startswith(".") else after
        if not suffix:
            return collection
        return [resolve_path(item, suffix) for item in collection if resolve_path(item, suffix) is not None]

    current = data
    for token in _tokens(path):
        if current is None:
            return None
        if isinstance(token, int):
            if not isinstance(current, list) or token >= len(current):
                return None
            current = current[token]
        else:
            if not isinstance(current, dict):
                return None
            current = current.get(token)
    return current


def set_path(data: dict[str, Any], path: str, value: Any) -> None:
    parts = path.split(".")
    current = data
    for part in parts[:-1]:
        current = current.setdefault(part, {})
    current[parts[-1]] = value


def _tokens(path: str) -> list[str | int]:
    tokens: list[str | int] = []
    for part in path.split("."):
        while "[" in part:
            name, rest = part.split("[", 1)
            if name:
                tokens.append(name)
            index, part = rest.split("]", 1)
            tokens.append(int(index))
            if part.startswith("."):
                part = part[1:]
        if part:
            tokens.append(part)
    return tokens
