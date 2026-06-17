"""Airplane model."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from airport_management.exceptions import (
    AirplaneUnavailableError,
    DuplicateError,
    InvalidCapacityError,
    InvalidTransitionError,
    ValidationError,
)


class AirplaneStatus(Enum):
    ACTIVE = "active"
    MAINTENANCE = "maintenance"
    RETIRED = "retired"
    GROUNDED = "grounded"


@dataclass
class Airplane:
    registration: str
    model: str
    manufacturer: str
    capacity: int
    range_km: float
    status: AirplaneStatus = AirplaneStatus.ACTIVE
    year_manufactured: Optional[int] = None
    maintenance_hours: float = 0.0
    flight_hours: float = 0.0
    _flight_ids: list[str] = field(default_factory=list, repr=False)

    def __post_init__(self) -> None:
        if self.capacity <= 0:
            raise InvalidCapacityError(self.capacity)
        if self.range_km <= 0:
            raise ValidationError("Range must be positive", field="range_km")
        if not self.registration:
            raise ValidationError("Registration cannot be empty", field="registration")

    @property
    def is_available(self) -> bool:
        return self.status == AirplaneStatus.ACTIVE

    def add_flight_hours(self, hours: float) -> None:
        if hours < 0:
            raise ValidationError("Flight hours cannot be negative", field="flight_hours")
        self.flight_hours += hours

    def add_maintenance_hours(self, hours: float) -> None:
        if hours < 0:
            raise ValidationError(
                "Maintenance hours cannot be negative", field="maintenance_hours"
            )
        self.maintenance_hours += hours

    def set_status(self, status: AirplaneStatus) -> None:
        if self.status == AirplaneStatus.RETIRED and status != AirplaneStatus.RETIRED:
            raise InvalidTransitionError(
                f"Airplane {self.registration}",
                self.status.value,
                status.value,
            )
        self.status = status

    def needs_maintenance(self, threshold_hours: float = 500.0) -> bool:
        hours_since = self.flight_hours - self.maintenance_hours
        return hours_since >= threshold_hours

    def assign_flight(self, flight_id: str) -> None:
        if not self.is_available:
            raise AirplaneUnavailableError(
                self.registration, reason=f"status is {self.status.value}"
            )
        if flight_id in self._flight_ids:
            raise DuplicateError("Flight assignment", flight_id)
        self._flight_ids.append(flight_id)

    def remove_flight(self, flight_id: str) -> None:
        if flight_id not in self._flight_ids:
            raise ValidationError(
                f"Flight {flight_id} not assigned to airplane {self.registration}",
                field="flight_id",
            )
        self._flight_ids.remove(flight_id)

    @property
    def assigned_flights(self) -> list[str]:
        return list(self._flight_ids)
