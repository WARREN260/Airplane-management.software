"""Tests for the Passenger model."""

from __future__ import annotations

import pytest

from airport_management.exceptions import DuplicateError, InvalidEmailError, ValidationError
from airport_management.models.passenger import Passenger


class TestPassengerCreation:
    def test_create_valid(self, passenger: Passenger) -> None:
        assert passenger.passenger_id == "P001"
        assert passenger.first_name == "John"
        assert passenger.last_name == "Doe"
        assert passenger.email == "john.doe@example.com"
        assert passenger.passport_number == "AB123456"

    def test_empty_id(self) -> None:
        with pytest.raises(ValidationError, match="Passenger ID cannot be empty"):
            Passenger("", "John", "Doe", "j@d.com")

    def test_empty_first_name(self) -> None:
        with pytest.raises(ValidationError, match="First and last name are required"):
            Passenger("P1", "", "Doe", "j@d.com")

    def test_empty_last_name(self) -> None:
        with pytest.raises(ValidationError, match="First and last name are required"):
            Passenger("P1", "John", "", "j@d.com")

    def test_invalid_email_no_at(self) -> None:
        with pytest.raises(InvalidEmailError, match="Invalid email"):
            Passenger("P1", "John", "Doe", "invalid-email")

    def test_invalid_email_no_dot(self) -> None:
        with pytest.raises(InvalidEmailError, match="Invalid email"):
            Passenger("P1", "John", "Doe", "invalid@email")


class TestPassengerProperties:
    def test_full_name(self, passenger: Passenger) -> None:
        assert passenger.full_name == "John Doe"

    def test_has_passport(self, passenger: Passenger) -> None:
        assert passenger.has_passport is True

    def test_no_passport(self) -> None:
        p = Passenger("P2", "Jane", "Smith", "j@s.com")
        assert p.has_passport is False

    def test_empty_passport(self) -> None:
        p = Passenger("P2", "Jane", "Smith", "j@s.com", passport_number="")
        assert p.has_passport is False


class TestPassengerBookings:
    def test_add_booking(self, passenger: Passenger) -> None:
        passenger.add_booking("B001")
        assert "B001" in passenger.bookings

    def test_add_duplicate_booking(self, passenger: Passenger) -> None:
        passenger.add_booking("B001")
        with pytest.raises(DuplicateError, match="already exists"):
            passenger.add_booking("B001")

    def test_remove_booking(self, passenger: Passenger) -> None:
        passenger.add_booking("B001")
        passenger.remove_booking("B001")
        assert "B001" not in passenger.bookings

    def test_remove_nonexistent_booking(self, passenger: Passenger) -> None:
        with pytest.raises(ValidationError, match="not found"):
            passenger.remove_booking("NOPE")

    def test_bookings_returns_copy(self, passenger: Passenger) -> None:
        passenger.add_booking("B001")
        bookings = passenger.bookings
        bookings.append("FAKE")
        assert "FAKE" not in passenger.bookings
