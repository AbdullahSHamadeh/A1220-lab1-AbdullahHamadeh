"""Turn an extracted JSON object into four consistent fields."""

import json
import math
import re

CATEGORIES = (
    "Meals",
    "Transport",
    "Lodging",
    "Office Supplies",
    "Entertainment",
    "Other",
)
# Accept a decimal point and correctly grouped thousands. Ambiguous totals need review.
AMOUNT = re.compile(
    r"(?:(?:USD|AED|\$)\s*)?"
    r"(-?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]{1,2})?)",
    re.IGNORECASE,
)


def sanitize_amount(amount):
    """Return a finite number or None for missing or unrecognized totals."""
    if not isinstance(amount, (str, int, float)) or isinstance(amount, bool):
        return None
    match = AMOUNT.fullmatch(str(amount).strip())
    if not match:
        return None
    number = float(match.group(1).replace(",", ""))
    return number if math.isfinite(number) else None


def _text(value):
    if not isinstance(value, str):
        return None
    return value.strip() or None


def parse_fields(text):
    """Keep only the four expected keys. Never invent a missing field."""
    raw = json.loads(text)
    if not isinstance(raw, dict):
        raise json.JSONDecodeError("Expected a JSON object", text, 0)
    category = _text(raw.get("category"))
    return {
        "date": _text(raw.get("date")),
        "amount": sanitize_amount(raw.get("amount")),
        "vendor": _text(raw.get("vendor")),
        "category": category if category in CATEGORIES else None,
    }
