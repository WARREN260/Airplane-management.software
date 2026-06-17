"""Flight model."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional

from airport_management.exceptions import (
    FlightCancelledError,
    FlightFullError,
    InvalidCapacityError,
    InvalidTransitionError,
    NoSeatsToCancel,
    ValidationError,
)


class FlightStatus(Enum):
    SCHEDULED = "scheduled"
    BOARDING = "boarding"
    DEPARTED = "departed"
    IN_AIR = "in_air"
    LANDED = "landed"
    CANCELLED = "cancelled"
    DELAYED = "delayed"


VALID_TRANSITIONS: dict[FlightStatus, set[FlightStatus]] = {
    FlightStatus.SCHEDULED: {FlightStatus.BOARDING, FlightStatus.CANCELLED, FlightStatus.DELAYED},
    FlightStatus.DELAYED: {FlightStatus.BOARDING, FlightStatus.CANCELLED, FlightStatus.SCHEDULED},
    FlightStatus.BOARDING: {FlightStatus.DEPARTED, FlightStatus.CANCELLED},
    FlightStatus.DEPARTED: {FlightStatus.IN_AIR},
    FlightStatus.IN_AIR: {FlightStatus.LANDED},
    FlightStatus.LANDED: set(),
    FlightStatus.CANCELLED: set(),
}


@dataclass
class Flight:
    flight_number: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    airplane_registration: str
    capacity: int
    status: FlightStatus = FlightStatus.SCHEDULED
    booked_seats: int = 0
    gate: Optional[str] = None
    delay_minutes: int = 0

    def __post_init__(self) -> None:
        if not self.flight_number:
            raise ValidationError("Flight number cannot be empty", field="flight_number")
        if self.origin == self.destination:
            raise ValidationError(
                "Origin and destination must differ", field="destination"
            )
        if self.arrival_time <= self.departure_time:
            raise ValidationError(
                "Arrival must be after departure", field="arrival_time"
            )
        if self.capacity <= 0:
            raise InvalidCapacityError(self.capacity)

    @property
    def available_seats(self) -> int:
        return self.capacity - self.booked_seats

    @property
    def is_full(self) -> bool:
        return self.booked_seats >= self.capacity

    @property
    def duration(self) -> timedelta:
        return self.arrival_time - self.departure_time

    @property
    def effective_departure(self) -> datetime:
        return self.departure_time + timedelta(minutes=self.delay_minutes)

    def book_seat(self) -> None:
        if self.is_full:
            raise FlightFullError(self.flight_number)
        if self.status == FlightStatus.CANCELLED:
            raise FlightCancelledError(self.flight_number)
        self.booked_seats += 1

    def cancel_seat(self) -> None:
        if self.booked_seats <= 0:
            raise NoSeatsToCancel(self.flight_number)
        self.booked_seats -= 1

    def transition_to(self, new_status: FlightStatus) -> None:
        allowed = VALID_TRANSITIONS.get(self.status, set())
        if new_status not in allowed:
            raise InvalidTransitionError(
                f"Flight {self.flight_number}",
                self.status.value,
                new_status.value,
            )
        self.status = new_status

    def add_delay(self, minutes: int) -> None:
        if minutes < 0:
            raise ValidationError(
                "Delay minutes cannot be negative", field="delay_minutes"
            )
        self.delay_minutes += minutes
        if self.status == FlightStatus.SCHEDULED:
            self.status = FlightStatus.DELAYED

    @property
    def occupancy_rate(self) -> float:
        return self.booked_seats / self.capacity if self.capacity > 0 else 0.0
