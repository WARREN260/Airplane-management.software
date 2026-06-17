"""Flight management service."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from airport_management.exceptions import (
    AirplaneNotFoundError,
    AirplaneUnavailableError,
    DuplicateAirplaneError,
    DuplicateFlightError,
    FlightNotFoundError,
)
from airport_management.models.airplane import Airplane, AirplaneStatus
from airport_management.models.flight import Flight, FlightStatus


class FlightService:
    def __init__(self) -> None:
        self._flights: dict[str, Flight] = {}
        self._airplanes: dict[str, Airplane] = {}

    def register_airplane(self, airplane: Airplane) -> None:
        if airplane.registration in self._airplanes:
            raise DuplicateAirplaneError(airplane.registration)
        self._airplanes[airplane.registration] = airplane

    def get_airplane(self, registration: str) -> Airplane:
        if registration not in self._airplanes:
            raise AirplaneNotFoundError(registration)
        return self._airplanes[registration]

    def schedule_flight(self, flight: Flight) -> None:
        if flight.flight_number in self._flights:
            raise DuplicateFlightError(flight.flight_number)
        airplane = self.get_airplane(flight.airplane_registration)
        if not airplane.is_available:
            raise AirplaneUnavailableError(
                airplane.registration,
                reason=f"status is {airplane.status.value}",
            )
        airplane.assign_flight(flight.flight_number)
        self._flights[flight.flight_number] = flight

    def cancel_flight(self, flight_number: str) -> None:
        flight = self.get_flight(flight_number)
        flight.transition_to(FlightStatus.CANCELLED)
        airplane = self._airplanes.get(flight.airplane_registration)
        if airplane:
            airplane.remove_flight(flight_number)

    def get_flight(self, flight_number: str) -> Flight:
        if flight_number not in self._flights:
            raise FlightNotFoundError(flight_number)
        return self._flights[flight_number]

    def get_flights_by_status(self, status: FlightStatus) -> list[Flight]:
        return [f for f in self._flights.values() if f.status == status]

    def get_flights_by_origin(self, origin: str) -> list[Flight]:
        return [f for f in self._flights.values() if f.origin == origin]

    def get_flights_by_destination(self, destination: str) -> list[Flight]:
        return [f for f in self._flights.values() if f.destination == destination]

    def search_flights(
        self,
        origin: Optional[str] = None,
        destination: Optional[str] = None,
        date: Optional[datetime] = None,
    ) -> list[Flight]:
        results = list(self._flights.values())
        if origin:
            results = [f for f in results if f.origin == origin]
        if destination:
            results = [f for f in results if f.destination == destination]
        if date:
            results = [f for f in results if f.departure_time.date() == date.date()]
        return results

    def delay_flight(self, flight_number: str, minutes: int) -> None:
        flight = self.get_flight(flight_number)
        flight.add_delay(minutes)

    def ground_airplane(self, registration: str) -> list[str]:
        airplane = self.get_airplane(registration)
        affected = []
        for fid in airplane.assigned_flights:
            flight = self._flights.get(fid)
            if flight and flight.status in (FlightStatus.SCHEDULED, FlightStatus.DELAYED):
                flight.transition_to(FlightStatus.CANCELLED)
                affected.append(fid)
        airplane.set_status(AirplaneStatus.GROUNDED)
        airplane._flight_ids.clear()
        return affected

    @property
    def total_flights(self) -> int:
        return len(self._flights)

    @property
    def total_airplanes(self) -> int:
        return len(self._airplanes)
