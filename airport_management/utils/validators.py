"""Input validation utilities."""

from __future__ import annotations

import re


def validate_email(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_flight_number(flight_number: str) -> bool:
    pattern = r"^[A-Z]{2}\d{1,4}$"
    return bool(re.match(pattern, flight_number))


def validate_airport_code(code: str) -> bool:
    pattern = r"^[A-Z]{3}$"
    return bool(re.match(pattern, code))


def validate_passport_number(passport: str) -> bool:
    pattern = r"^[A-Z0-9]{6,9}$"
    return bool(re.match(pattern, passport))
