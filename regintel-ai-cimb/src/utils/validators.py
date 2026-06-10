"""Input validation functions."""

import re
from decimal import Decimal


def validate_nric(nric: str) -> bool:
    """Validate Malaysian NRIC format."""
    return bool(re.match(r"^\d{6}-\d{2}-\d{4}$", nric))


def validate_email(email: str) -> bool:
    """Validate email format."""
    return bool(re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email))


def validate_amount(amount: str) -> bool:
    """Validate monetary amount."""
    try:
        return Decimal(amount) > 0
    except Exception:
        return False


def validate_phone_number(phone: str) -> bool:
    """Validate Malaysian phone number."""
    return bool(re.match(r"^\+?6?01\d{8,9}$", phone))
