"""Tests for the custom exception hierarchy."""

from __future__ import annotations

import pytest

from airport_management.exceptions import (
    AirplaneNotFoundError,
    AirplaneUnavailableError,
    AirportManagementError,
    BookingInactiveError,
    BookingNotFoundError,
    DuplicateAirplaneError,
    DuplicateBookingError,
    DuplicateError,
    DuplicateFlightError,
    DuplicatePassengerError,
    FlightCancelledError,
    FlightFullError,
    FlightNotFoundError,
    InvalidAirportCodeError,
    InvalidCapacityError,
    InvalidEmailError,
    InvalidFlightNumberError,
    InvalidTransitionError,
    NoSeatsToCancel,
    NotFoundError,
    PassengerNotFoundError,
    StateError,
    ValidationError,
)


class TestBaseException:
    def test_message_and_code(self) -> None:
        e = AirportManagementError("something broke", code="TEST")
        assert str(e) == "something broke"
        assert e.message == "something broke"
        assert e.code == "TEST"

    def test_default_code(self) -> None:
        e = AirportManagementError("oops")
        assert e.code == "UNKNOWN_ERROR"

    def test_is_exception(self) -> None:
        assert issubclass(AirportManagementError, Exception)


class TestValidationErrors:
    def test_validation_error(self) -> None:
        e = ValidationError("bad input", field="name")
        assert e.field == "name"
        assert e.code == "VALIDATION_ERROR"

    def test_invalid_email(self) -> None:
        e = InvalidEmailError("foo")
        assert "foo" in str(e)
        assert e.field == "email"
        assert isinstance(e, ValidationError)

    def test_invalid_flight_number(self) -> None:
        e = InvalidFlightNumberError("ZZZ")
        assert "ZZZ" in str(e)
        assert e.field == "flight_number"

    def test_invalid_airport_code(self) -> None:
        e = InvalidAirportCodeError("XX")
        assert "XX" in str(e)
        assert e.field == "code"

    def test_invalid_capacity(self) -> None:
        e = InvalidCapacityError(-5)
        assert "-5" in str(e)
        assert e.field == "capacity"


class TestNotFoundErrors:
    def test_not_found_base(self) -> None:
        e = NotFoundError("Widget", "W123")
        assert "Widget" in str(e)
        assert "W123" in str(e)
        assert e.code == "NOT_FOUND"

    def test_airplane_not_found(self) -> None:
        e = AirplaneNotFoundError("N999")
        assert "Airplane" in str(e)
        assert "N999" in str(e)
        assert isinstance(e, NotFoundError)

    def test_flight_not_found(self) -> None:
        e = FlightNotFoundError("XX999")
        assert "Flight" in str(e)

    def test_passenger_not_found(self) -> None:
        e = PassengerNotFoundError("P999")
        assert "Passenger" in str(e)

    def test_booking_not_found(self) -> None:
        e = BookingNotFoundError("B999")
        assert "Booking" in str(e)


class TestDuplicateErrors:
    def test_duplicate_base(self) -> None:
        e = DuplicateError("Item", "I001")
        assert "already exists" in str(e)
        assert e.code == "DUPLICATE"

    def test_duplicate_airplane(self) -> None:
        e = DuplicateAirplaneError("N123")
        assert isinstance(e, DuplicateError)

    def test_duplicate_flight(self) -> None:
        e = DuplicateFlightError("AA100")
        assert "AA100" in str(e)

    def test_duplicate_passenger(self) -> None:
        e = DuplicatePassengerError("P001")
        assert "P001" in str(e)

    def test_duplicate_booking(self) -> None:
        e = DuplicateBookingError("B001")
        assert "B001" in str(e)


class TestStateErrors:
    def test_state_error(self) -> None:
        e = StateError("cannot do that")
        assert e.code == "INVALID_STATE"

    def test_flight_full(self) -> None:
        e = FlightFullError("AA100")
        assert "fully booked" in str(e)
        assert isinstance(e, StateError)

    def test_flight_cancelled(self) -> None:
        e = FlightCancelledError("AA100")
        assert "cancelled" in str(e)

    def test_invalid_transition(self) -> None:
        e = InvalidTransitionError("Flight AA100", "scheduled", "landed")
        assert "Cannot transition" in str(e)
        assert "scheduled" in str(e)
        assert "landed" in str(e)

    def test_airplane_unavailable(self) -> None:
        e = AirplaneUnavailableError("N123", reason="in maintenance")
        assert "not available" in str(e)
        assert "in maintenance" in str(e)

    def test_airplane_unavailable_no_reason(self) -> None:
        e = AirplaneUnavailableError("N123")
        assert "not available" in str(e)

    def test_booking_inactive(self) -> None:
        e = BookingInactiveError("B001")
        assert "already inactive" in str(e)

    def test_no_seats_to_cancel(self) -> None:
        e = NoSeatsToCancel("AA100")
        assert "No bookings to cancel" in str(e)


class TestHierarchy:
    def test_all_inherit_base(self) -> None:
        exceptions = [
            ValidationError("x"),
            InvalidEmailError("x"),
            NotFoundError("T", "id"),
            DuplicateError("T", "id"),
            StateError("x"),
            FlightFullError("x"),
        ]
        for e in exceptions:
            assert isinstance(e, AirportManagementError)

    def test_catch_by_base(self) -> None:
        with pytest.raises(AirportManagementError):
            raise FlightNotFoundError("AA999")

    def test_catch_by_category(self) -> None:
        with pytest.raises(NotFoundError):
            raise BookingNotFoundError("B999")

        with pytest.raises(ValidationError):
            raise InvalidCapacityError(0)

        with pytest.raises(StateError):
            raise FlightCancelledError("AA100")
