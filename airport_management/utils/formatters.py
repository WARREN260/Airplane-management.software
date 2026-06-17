"""Formatting utilities."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from airport_management.models.flight import Flight


def format_duration(td: timedelta) -> str:
    total_seconds = int(td.total_seconds())
    if total_seconds < 0:
        return "0h 0m"
    hours, remainder = divmod(total_seconds, 3600)
    minutes = remainder // 60
    return f"{hours}h {minutes}m"


def format_price(amount: float, currency: str = "USD") -> str:
    if amount < 0:
        raise ValueError("Price cannot be negative")
    return f"{currency} {amount:,.2f}"


def format_flight_summary(flight: Flight) -> str:
    duration_str = format_duration(flight.duration)
    return (
        f"{flight.flight_number}: {flight.origin} → {flight.destination} "
        f"({duration_str}, {flight.available_seats}/{flight.capacity} seats)"
    )
