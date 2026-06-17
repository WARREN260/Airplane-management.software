"""Booking model."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

from airport_management.exceptions import BookingInactiveError, StateError, ValidationError


class BookingStatus(Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    CHECKED_IN = "checked_in"
    BOARDED = "boarded"
    COMPLETED = "completed"
    NO_SHOW = "no_show"


class SeatClass(Enum):
    ECONOMY = "economy"
    BUSINESS = "business"
    FIRST = "first"


SEAT_CLASS_MULTIPLIER: dict[SeatClass, float] = {
    SeatClass.ECONOMY: 1.0,
    SeatClass.BUSINESS: 2.5,
    SeatClass.FIRST: 5.0,
}


@dataclass
class Booking:
    booking_id: str
    passenger_id: str
    flight_number: str
    seat_class: SeatClass
    base_price: float
    created_at: datetime
    status: BookingStatus = BookingStatus.CONFIRMED
    seat_number: Optional[str] = None
    checked_in_at: Optional[datetime] = None
    special_requests: Optional[str] = None

    def __post_init__(self) -> None:
        if not self.booking_id:
            raise ValidationError("Booking ID cannot be empty", field="booking_id")
        if self.base_price < 0:
            raise ValidationError("Base price cannot be negative", field="base_price")

    @property
    def total_price(self) -> float:
        multiplier = SEAT_CLASS_MULTIPLIER.get(self.seat_class, 1.0)
        return round(self.base_price * multiplier, 2)

    @property
    def is_active(self) -> bool:
        return self.status not in (BookingStatus.CANCELLED, BookingStatus.NO_SHOW)

    def cancel(self) -> float:
        if not self.is_active:
            raise BookingInactiveError(self.booking_id)
        self.status = BookingStatus.CANCELLED
        return self._calculate_refund()

    def check_in(self, seat_number: str) -> None:
        if self.status != BookingStatus.CONFIRMED:
            raise StateError(
                f"Cannot check in booking '{self.booking_id}': "
                f"status is '{self.status.value}', expected 'confirmed'"
            )
        self.status = BookingStatus.CHECKED_IN
        self.seat_number = seat_number
        self.checked_in_at = datetime.now()

    def board(self) -> None:
        if self.status != BookingStatus.CHECKED_IN:
            raise StateError(
                f"Cannot board booking '{self.booking_id}': must check in first"
            )
        self.status = BookingStatus.BOARDED

    def complete(self) -> None:
        if self.status != BookingStatus.BOARDED:
            raise StateError(
                f"Cannot complete booking '{self.booking_id}': must board first"
            )
        self.status = BookingStatus.COMPLETED

    def mark_no_show(self) -> None:
        if self.status not in (BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN):
            raise StateError(
                f"Cannot mark no-show for booking '{self.booking_id}': "
                f"status is '{self.status.value}'"
            )
        self.status = BookingStatus.NO_SHOW

    def _calculate_refund(self) -> float:
        if self.checked_in_at is not None:
            return round(self.total_price * 0.5, 2)
        return self.total_price
