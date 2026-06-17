"""Passenger model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Passenger:
    passenger_id: str
    first_name: str
    last_name: str
    email: str
    passport_number: Optional[str] = None
    phone: Optional[str] = None
    _booking_ids: list[str] = field(default_factory=list, repr=False)

    def __post_init__(self) -> None:
        if not self.passenger_id:
            raise ValueError("Passenger ID cannot be empty")
        if not self.first_name or not self.last_name:
            raise ValueError("First and last name are required")
        if "@" not in self.email or "." not in self.email:
            raise ValueError("Invalid email address")

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def add_booking(self, booking_id: str) -> None:
        if booking_id in self._booking_ids:
            raise ValueError(f"Booking {booking_id} already exists for passenger")
        self._booking_ids.append(booking_id)

    def remove_booking(self, booking_id: str) -> None:
        if booking_id not in self._booking_ids:
            raise ValueError(f"Booking {booking_id} not found for passenger")
        self._booking_ids.remove(booking_id)

    @property
    def bookings(self) -> list[str]:
        return list(self._booking_ids)

    @property
    def has_passport(self) -> bool:
        return self.passport_number is not None and len(self.passport_number) > 0
