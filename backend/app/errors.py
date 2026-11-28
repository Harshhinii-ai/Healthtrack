"""Turns Pydantic's technical validation errors into sentences a patient can read."""
from .models import DESCRIPTION_MAX_LENGTH, PATIENT_ID_MAX_LENGTH


def field_name(loc: tuple) -> str:
    # Pydantic reports locations like ("body", "severity"); drop the "body" part.
    # Integers are dropped too: for broken JSON the location is a character position.
    parts = [str(p) for p in loc if p not in ("body", "path", "query") and not isinstance(p, int)]
    return ".".join(parts) or "request"


def friendly_message(error: dict) -> str:
    """Turn one Pydantic error into a sentence a patient can understand."""
    field = field_name(error["loc"])
    kind = error["type"]

    if kind == "json_invalid":
        return "Request body is not valid JSON."
    if kind in ("model_attributes_type", "dict_type"):
        return "Request body must be a JSON object."
    if kind == "missing":
        return "Request body is required." if field == "request" else f"{field} is required."
    if kind == "string_type":
        return f"{field} must be text."
    if kind == "extra_forbidden":
        return f"{field} is not an accepted field."
    if field == "severity":
        return "Severity must be a whole number from 1 to 10."
    if field == "description":
        if kind == "string_too_short":
            return "Description must not be empty."
        if kind == "string_too_long":
            return f"Description must be at most {DESCRIPTION_MAX_LENGTH} characters."
    if field == "patient_id":
        if kind == "string_too_short":
            return "Patient ID must not be empty."
        if kind == "string_too_long":
            return f"Patient ID must be at most {PATIENT_ID_MAX_LENGTH} characters."
        if kind == "string_pattern_mismatch":
            return "Patient ID may only contain letters, numbers, hyphens and underscores."
    return f"{field}: {error['msg']}"


def describe_validation_errors(errors: list[dict]) -> list[dict]:
    return [{"field": field_name(e["loc"]), "message": friendly_message(e)} for e in errors]
