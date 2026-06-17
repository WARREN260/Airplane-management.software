"""Tests for the FlightService."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from airport_management.exceptions import (
    AirplaneNotFoundError,
    AirplaneUnavailableError,
    DuplicateAirplaneError,
    DuplicateFlightError,
    FlightNotFoundError,
)
from airport_management.models.airplane import Airplane, AirplaneStatus
from airport_management.models.flight import Flight, FlightStatus
from airport_management.services.flight_service import FlightService


@pytest.fixture
def service() -> FlightService:
    return FlightService()


@pytest.fixture
def registered_service(service: FlightService, airplane: Airplane) -> FlightService:
    service.register_airplane(airplane)
    return service


def _make_flight(
    number: str = "AA100",
    origin: str = "JFK",
    destination: str = "LAX",
    reg: str = "N12345",
    hours_offset: int = 2,
) -> Flight:
    now = datetime.now()
    return Flight(
        flight_number=number,
        origin=origin,
        destination=destination,
        departure_time=now + timedelta(hours=hours_offset),
        arrival_time=now + timedelta(hours=hours_offset + 5),
        airplane_registration=reg,
        capacity=189,
    )


class TestRegisterAirplane:
    def test_register(self, service: FlightService, airplane: Airplane) -> None:
        service.register_airplane(airplane)
        assert service.total_airplanes == 1

    def test_register_duplicate(
        self, registered_service: FlightService, airplane: Airplane
    ) -> None:
        with pytest.raises(DuplicateAirplaneError, match="already exists"):
            registered_service.register_airplane(airplane)

    def test_get_airplane(
        self, registered_service: FlightService, airplane: Airplane
    ) -> None:
        result = registered_service.get_airplane("N12345")
        assert result.registration == airplane.registration

    def test_get_airplane_not_found(self, service: FlightService) -> None:
        with pytest.raises(AirplaneNotFoundError, match="not found"):
            service.get_airplane("NOPE")


class TestScheduleFlight:
    def test_schedule(self, registered_service: FlightService) -> None:
        flight = _make_flight()
        registered_service.schedule_flight(flight)
        assert registered_service.total_flights == 1

    def test_schedule_duplicate(self, registered_service: FlightService) -> None:
        registered_service.schedule_flight(_make_flight())
        with pytest.raises(DuplicateFlightError, match="already exists"):
            registered_service.schedule_flight(_make_flight())

    def test_schedule_unavailable_airplane(
        self, registered_service: FlightService
    ) -> None:
        airplane = registered_service.get_airplane("N12345")
        airplane.set_status(AirplaneStatus.MAINTENANCE)
        with pytest.raises(AirplaneUnavailableError, match="not available"):
            registered_service.schedule_flight(_make_flight())

    def test_schedule_unknown_airplane(self, service: FlightService) -> None:
        with pytest.raises(AirplaneNotFoundError, match="not found"):
            service.schedule_flight(_make_flight())


class TestGetFlight:
    def test_get_flight(self, registered_service: FlightService) -> None:
        flight = _make_flight()
        registered_service.schedule_flight(flight)
        result = registered_service.get_flight("AA100")
        assert result.flight_number == "AA100"

    def test_get_flight_not_found(self, service: FlightService) -> None:
        with pytest.raises(FlightNotFoundError, match="not found"):
            service.get_flight("NOPE")


class TestCancelFlight:
    def test_cancel(self, registered_service: FlightService) -> None:
        registered_service.schedule_flight(_make_flight())
        registered_service.cancel_flight("AA100")
        f = registered_service.get_flight("AA100")
        assert f.status == FlightStatus.CANCELLED

    def test_cancel_removes_from_airplane(
        self, registered_service: FlightService
    ) -> None:
        registered_service.schedule_flight(_make_flight())
        registered_service.cancel_flight("AA100")
        airplane = registered_service.get_airplane("N12345")
        assert "AA100" not in airplane.assigned_flights


class TestSearchFlights:
    def test_by_status(self, registered_service: FlightService) -> None:
        registered_service.schedule_flight(_make_flight())
        result = registered_service.get_flights_by_status(FlightStatus.SCHEDULED)
        assert len(result) == 1

    def test_by_origin(self, registered_service: FlightService) -> None:
        registered_service.schedule_flight(_make_flight())
        result = registered_service.get_flights_by_origin("JFK")
        assert len(result) == 1
        assert registered_service.get_flights_by_origin("LAX") == []

    def test_by_destination(self, registered_service: FlightService) -> None:
        registered_service.schedule_flight(_make_flight())
        result = registered_service.get_flights_by_destination("LAX")
        assert len(result) == 1

    def test_search_combined(self, registered_service: FlightService) -> None:
        registered_service.schedule_flight(_make_flight())
        result = registered_service.search_flights(origin="JFK", destination="LAX")
        assert len(result) == 1

    def test_search_no_match(self, registered_service: FlightService) -> None:
        registered_service.schedule_flight(_make_flight())
        result = registered_service.search_flights(origin="SFO")
        assert len(result) == 0

    def test_search_by_date(self, registered_service: FlightService) -> None:
        registered_service.schedule_flight(_make_flight())
        today = datetime.now()
        result = registered_service.search_flights(date=today)
        assert len(result) == 1


class TestDelayFlight:
    def test_delay(self, registered_service: FlightService) -> None:
        registered_service.schedule_flight(_make_flight())
        registered_service.delay_flight("AA100", 30)
        f = registered_service.get_flight("AA100")
        assert f.delay_minutes == 30
        assert f.status == FlightStatus.DELAYED


class TestGroundAirplane:
    def test_ground(self, registered_service: FlightService) -> None:
        registered_service.schedule_flight(_make_flight())
        affected = registered_service.ground_airplane("N12345")
        assert "AA100" in affected
        airplane = registered_service.get_airplane("N12345")
        assert airplane.status == AirplaneStatus.GROUNDED
        assert airplane.assigned_flights == []

    def test_ground_no_flights(self, registered_service: FlightService) -> None:
        affected = registered_service.ground_airplane("N12345")
        assert affected == []
