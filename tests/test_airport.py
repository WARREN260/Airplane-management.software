"""Tests for the Airport model."""

from __future__ import annotations

import pytest

from airport_management.exceptions import DuplicateError, StateError, ValidationError
from airport_management.models.airport import Airport, Gate, Runway


class TestRunway:
    def test_create_valid(self, runway: Runway) -> None:
        assert runway.name == "09L/27R"
        assert runway.length_m == 3460.0
        assert runway.is_active is True

    def test_invalid_length(self) -> None:
        with pytest.raises(ValidationError, match="Runway length must be positive"):
            Runway(name="09L", length_m=0)

    def test_negative_length(self) -> None:
        with pytest.raises(ValidationError, match="Runway length must be positive"):
            Runway(name="09L", length_m=-100)

    def test_empty_name(self) -> None:
        with pytest.raises(ValidationError, match="Runway name cannot be empty"):
            Runway(name="", length_m=3000.0)


class TestGate:
    def test_create_valid(self, gate: Gate) -> None:
        assert gate.number == "A1"
        assert gate.terminal == "T1"
        assert gate.is_occupied is False

    def test_occupy(self, gate: Gate) -> None:
        gate.occupy()
        assert gate.is_occupied is True

    def test_occupy_already_occupied(self, gate: Gate) -> None:
        gate.occupy()
        with pytest.raises(StateError, match="already occupied"):
            gate.occupy()

    def test_release(self, gate: Gate) -> None:
        gate.occupy()
        gate.release()
        assert gate.is_occupied is False

    def test_release_not_occupied(self, gate: Gate) -> None:
        with pytest.raises(StateError, match="not occupied"):
            gate.release()


class TestAirportCreation:
    def test_create_valid(self, airport: Airport) -> None:
        assert airport.code == "JFK"
        assert airport.name == "John F. Kennedy International Airport"
        assert airport.city == "New York"
        assert airport.country == "USA"

    def test_invalid_code_length(self) -> None:
        with pytest.raises(ValidationError, match="Airport code must be exactly 3 characters"):
            Airport("JFKK", "JFK Airport", "NY", "USA", 40.0, -73.0)

    def test_invalid_code_short(self) -> None:
        with pytest.raises(ValidationError, match="Airport code must be exactly 3 characters"):
            Airport("JF", "JFK Airport", "NY", "USA", 40.0, -73.0)

    def test_invalid_latitude(self) -> None:
        with pytest.raises(ValidationError, match="Latitude must be between"):
            Airport("JFK", "JFK Airport", "NY", "USA", 91.0, -73.0)

    def test_invalid_longitude(self) -> None:
        with pytest.raises(ValidationError, match="Longitude must be between"):
            Airport("JFK", "JFK Airport", "NY", "USA", 40.0, -181.0)

    def test_boundary_latitude(self) -> None:
        a = Airport("JFK", "JFK", "NY", "USA", 90.0, 180.0)
        assert a.latitude == 90.0
        assert a.longitude == 180.0

    def test_boundary_negative(self) -> None:
        a = Airport("JFK", "JFK", "NY", "USA", -90.0, -180.0)
        assert a.latitude == -90.0


class TestAirportRunways:
    def test_add_runway(self, airport: Airport, runway: Runway) -> None:
        airport.add_runway(runway)
        assert len(airport.runways) == 1

    def test_add_duplicate_runway(self, airport: Airport, runway: Runway) -> None:
        airport.add_runway(runway)
        with pytest.raises(DuplicateError, match="already exists"):
            airport.add_runway(runway)

    def test_active_runways(self, airport: Airport) -> None:
        active = Runway("09L", 3000.0, is_active=True)
        inactive = Runway("09R", 2500.0, is_active=False)
        airport.add_runway(active)
        airport.add_runway(inactive)
        assert len(airport.active_runways) == 1
        assert airport.active_runways[0].name == "09L"


class TestAirportGates:
    def test_add_gate(self, airport: Airport, gate: Gate) -> None:
        airport.add_gate(gate)
        assert len(airport.gates) == 1

    def test_add_duplicate_gate(self, airport: Airport, gate: Gate) -> None:
        airport.add_gate(gate)
        with pytest.raises(DuplicateError, match="already exists"):
            airport.add_gate(gate)

    def test_available_gates(self, airport: Airport) -> None:
        g1 = Gate("A1", "T1", is_occupied=False)
        g2 = Gate("A2", "T1", is_occupied=True)
        airport.add_gate(g1)
        airport.add_gate(g2)
        assert len(airport.available_gates) == 1

    def test_find_available_gate(self, airport: Airport) -> None:
        g1 = Gate("A1", "T1", is_occupied=True)
        g2 = Gate("B1", "T2", is_occupied=False)
        airport.add_gate(g1)
        airport.add_gate(g2)
        found = airport.find_available_gate()
        assert found is not None
        assert found.number == "B1"

    def test_find_available_gate_terminal(self, airport: Airport) -> None:
        g1 = Gate("A1", "T1", is_occupied=False)
        g2 = Gate("B1", "T2", is_occupied=False)
        airport.add_gate(g1)
        airport.add_gate(g2)
        found = airport.find_available_gate(terminal="T2")
        assert found is not None
        assert found.terminal == "T2"

    def test_find_no_available_gate(self, airport: Airport) -> None:
        g1 = Gate("A1", "T1", is_occupied=True)
        airport.add_gate(g1)
        assert airport.find_available_gate() is None

    def test_find_gate_wrong_terminal(self, airport: Airport) -> None:
        g1 = Gate("A1", "T1", is_occupied=False)
        airport.add_gate(g1)
        assert airport.find_available_gate(terminal="T3") is None
