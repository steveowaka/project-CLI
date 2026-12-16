"""Small reusable helper functions."""

from dateutil import parser as date_parser


def parse_date(value):
    """Turn text like '2026-12-31', '31 Dec 2026' or 'Dec 31' into 'YYYY-MM-DD'.

    Uses the python-dateutil package. Raises ValueError if it can't read it.
    """
    try:
        return date_parser.parse(str(value)).date().isoformat()
    except (ValueError, OverflowError):
        raise ValueError(f"Could not understand the date '{value}'. Try YYYY-MM-DD.")


def split_names(text):
    """Turn 'Alex, Sam' into ['Alex', 'Sam'] (empty text gives [])."""
    if not text:
        return []
    return [name.strip() for name in text.split(",") if name.strip()]
