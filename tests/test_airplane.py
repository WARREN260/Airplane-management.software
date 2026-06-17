"""Tests for the Airplane model."""

from __future__ import annotations

import pytest

from airport_management.exceptions import (
    AirplaneUnavailableError,
    DuplicateError,
    InvalidCapacityError,
    InvalidTransitionError,
    ValidationError,
)
from airport_management.models.airplane import Airplane, AirplaneStatus


class TestAirplaneCreation:
    def test_create_valid(self, airplane: Airplane) -> None:
        assert airplane.registration == "N12345"
        assert airplane.model == "737-800"
        assert airplane.manufacturer == "Boeing"
        assert airplane.capacity == 189
        assert airplane.range_km == 5765.0
        assert airplane.status == AirplaneStatus.ACTIVE
        assert airplane.year_manufactured == 2020
        assert airplane.flight_hours == 0.0
        assert airplane.maintenance_hours == 0.0

    def test_invalid_capacity(self) -> None:
        with pytest.raises(InvalidCapacityError, match="Capacity must be positive"):
            Airplane("N1", "737", "Boeing", capacity=0, range_km=1000.0)

    def test_negative_capacity(self) -> None:
        with pytest.raises(InvalidCapacityError, match="Capacity must be positive"):
            Airplane("N1", "737", "Boeing", capacity=-5, range_km=1000.0)

    def test_invalid_range(self) -> None:
        with pytest.raises(ValidationError, match="Range must be positive"):
            Airplane("N1", "737", "Boeing", capacity=100, range_km=0)

    def test_empty_registration(self) -> None:
        with pytest.raises(ValidationError, match="Registration cannot be empty"):
            Airplane("", "737", "Boeing", capacity=100, range_km=1000.0)


class TestAirplaneAvailability:
    def test_is_available_active(self, airplane: Airplane) -> None:
        assert airplane.is_available is True

    def test_not_available_maintenance(self, airplane: Airplane) -> None:
        airplane.set_status(AirplaneStatus.MAINTENANCE)
        assert airplane.is_available is False

    def test_not_available_grounded(self, airplane: Airplane) -> None:
        airplane.set_status(AirplaneStatus.GROUNDED)
        assert airplane.is_available is False


class TestAirplaneHours:
    def test_add_flight_hours(self, airplane: Airplane) -> None:
        airplane.add_flight_hours(100.0)
        assert airplane.flight_hours == 100.0
        airplane.add_flight_hours(50.0)
        assert airplane.flight_hours == 150.0

    def test_negative_flight_hours(self, airplane: Airplane) -> None:
        with pytest.raises(ValidationError, match="Flight hours cannot be negative"):
            airplane.add_flight_hours(-10.0)

    def test_add_maintenance_hours(self, airplane: Airplane) -> None:
        airplane.add_maintenance_hours(20.0)
        assert airplane.maintenance_hours == 20.0

    def test_negative_maintenance_hours(self, airplane: Airplane) -> None:
        with pytest.raises(ValidationError, match="Maintenance hours cannot be negative"):
            airplane.add_maintenance_hours(-5.0)


class TestAirplaneStatus:
    def test_set_status(self, airplane: Airplane) -> None:
        airplane.set_status(AirplaneStatus.MAINTENANCE)
        assert airplane.status == AirplaneStatus.MAINTENANCE

    def test_retired_cannot_change(self, airplane: Airplane) -> None:
        airplane.set_status(AirplaneStatus.RETIRED)
        with pytest.raises(InvalidTransitionError, match="Cannot transition"):
            airplane.set_status(AirplaneStatus.ACTIVE)

    def test_retired_stays_retired(self, airplane: Airplane) -> None:
        airplane.set_status(AirplaneStatus.RETIRED)
        airplane.set_status(AirplaneStatus.RETIRED)
        assert airplane.status == AirplaneStatus.RETIRED


class TestAirplaneMaintenance:
    def test_needs_maintenance_under_threshold(self, airplane: Airplane) -> None:
        airplane.add_flight_hours(100.0)
        assert airplane.needs_maintenance() is False

    def test_needs_maintenance_at_threshold(self, airplane: Airplane) -> None:
        airplane.add_flight_hours(500.0)
        assert airplane.needs_maintenance() is True

    def test_needs_maintenance_above_threshold(self, airplane: Airplane) -> None:
        airplane.add_flight_hours(600.0)
        assert airplane.needs_maintenance() is True

    def test_maintenance_resets_counter(self, airplane: Airplane) -> None:
        airplane.add_flight_hours(500.0)
        airplane.add_maintenance_hours(500.0)
        assert airplane.needs_maintenance() is False

    def test_custom_threshold(self, airplane: Airplane) -> None:
        airplane.add_flight_hours(100.0)
        assert airplane.needs_maintenance(threshold_hours=50.0) is True


class TestAirplaneFlights:
    def test_assign_flight(self, airplane: Airplane) -> None:
        airplane.assign_flight("AA100")
        assert "AA100" in airplane.assigned_flights

    def test_assign_duplicate_flight(self, airplane: Airplane) -> None:
        airplane.assign_flight("AA100")
        with pytest.raises(DuplicateError, match="already exists"):
            airplane.assign_flight("AA100")

    def test_assign_not_available(self, airplane: Airplane) -> None:
        airplane.set_status(AirplaneStatus.MAINTENANCE)
        with pytest.raises(AirplaneUnavailableError, match="not available"):
            airplane.assign_flight("AA100")

    def test_remove_flight(self, airplane: Airplane) -> None:
        airplane.assign_flight("AA100")
        airplane.remove_flight("AA100")
        assert "AA100" not in airplane.assigned_flights

    def test_remove_nonexistent_flight(self, airplane: Airplane) -> None:
        with pytest.raises(ValidationError, match="not assigned"):
            airplane.remove_flight("NOPE")

    def test_assigned_flights_returns_copy(self, airplane: Airplane) -> None:
        airplane.assign_flight("AA100")
        flights = airplane.assigned_flights
        flights.append("FAKE")
        assert "FAKE" not in airplane.assigned_flights
