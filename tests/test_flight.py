"""Tests for the Flight model."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from airport_management.exceptions import (
    FlightCancelledError,
    FlightFullError,
    InvalidCapacityError,
    InvalidTransitionError,
    NoSeatsToCancel,
    ValidationError,
)
from airport_management.models.flight import Flight, FlightStatus


class TestFlightCreation:
    def test_create_valid(self, flight: Flight) -> None:
        assert flight.flight_number == "AA100"
        assert flight.origin == "JFK"
        assert flight.destination == "LAX"
        assert flight.capacity == 189
        assert flight.status == FlightStatus.SCHEDULED
        assert flight.booked_seats == 0

    def test_empty_flight_number(self) -> None:
        now = datetime.now()
        with pytest.raises(ValidationError, match="Flight number cannot be empty"):
            Flight("", "JFK", "LAX", now, now + timedelta(hours=5), "N12345", 189)

    def test_same_origin_destination(self) -> None:
        now = datetime.now()
        with pytest.raises(ValidationError, match="Origin and destination must differ"):
            Flight("AA100", "JFK", "JFK", now, now + timedelta(hours=5), "N12345", 189)

    def test_arrival_before_departure(self) -> None:
        now = datetime.now()
        with pytest.raises(ValidationError, match="Arrival must be after departure"):
            Flight("AA100", "JFK", "LAX", now, now - timedelta(hours=1), "N12345", 189)

    def test_arrival_equals_departure(self) -> None:
        now = datetime.now()
        with pytest.raises(ValidationError, match="Arrival must be after departure"):
            Flight("AA100", "JFK", "LAX", now, now, "N12345", 189)

    def test_invalid_capacity(self) -> None:
        now = datetime.now()
        with pytest.raises(InvalidCapacityError, match="Capacity must be positive"):
            Flight("AA100", "JFK", "LAX", now, now + timedelta(hours=5), "N12345", 0)


class TestFlightProperties:
    def test_available_seats(self, flight: Flight) -> None:
        assert flight.available_seats == 189

    def test_is_full_false(self, flight: Flight) -> None:
        assert flight.is_full is False

    def test_duration(self, flight: Flight) -> None:
        assert flight.duration == timedelta(hours=5)

    def test_effective_departure_no_delay(self, flight: Flight) -> None:
        assert flight.effective_departure == flight.departure_time

    def test_effective_departure_with_delay(self, flight: Flight) -> None:
        flight.add_delay(30)
        expected = flight.departure_time + timedelta(minutes=30)
        assert flight.effective_departure == expected

    def test_occupancy_rate_empty(self, flight: Flight) -> None:
        assert flight.occupancy_rate == 0.0

    def test_occupancy_rate_half(self, flight: Flight) -> None:
        flight.booked_seats = 94
        assert pytest.approx(flight.occupancy_rate, abs=0.01) == 94 / 189


class TestFlightBooking:
    def test_book_seat(self, flight: Flight) -> None:
        flight.book_seat()
        assert flight.booked_seats == 1
        assert flight.available_seats == 188

    def test_book_seat_full(self, flight: Flight) -> None:
        flight.booked_seats = 189
        with pytest.raises(FlightFullError, match="fully booked"):
            flight.book_seat()

    def test_book_cancelled(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.CANCELLED)
        with pytest.raises(FlightCancelledError, match="cancelled"):
            flight.book_seat()

    def test_cancel_seat(self, flight: Flight) -> None:
        flight.book_seat()
        flight.cancel_seat()
        assert flight.booked_seats == 0

    def test_cancel_seat_empty(self, flight: Flight) -> None:
        with pytest.raises(NoSeatsToCancel, match="No bookings to cancel"):
            flight.cancel_seat()

    def test_is_full(self, flight: Flight) -> None:
        flight.booked_seats = 189
        assert flight.is_full is True


class TestFlightStatusTransitions:
    def test_scheduled_to_boarding(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.BOARDING)
        assert flight.status == FlightStatus.BOARDING

    def test_scheduled_to_cancelled(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.CANCELLED)
        assert flight.status == FlightStatus.CANCELLED

    def test_scheduled_to_delayed(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.DELAYED)
        assert flight.status == FlightStatus.DELAYED

    def test_boarding_to_departed(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.BOARDING)
        flight.transition_to(FlightStatus.DEPARTED)
        assert flight.status == FlightStatus.DEPARTED

    def test_departed_to_in_air(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.BOARDING)
        flight.transition_to(FlightStatus.DEPARTED)
        flight.transition_to(FlightStatus.IN_AIR)
        assert flight.status == FlightStatus.IN_AIR

    def test_in_air_to_landed(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.BOARDING)
        flight.transition_to(FlightStatus.DEPARTED)
        flight.transition_to(FlightStatus.IN_AIR)
        flight.transition_to(FlightStatus.LANDED)
        assert flight.status == FlightStatus.LANDED

    def test_invalid_transition(self, flight: Flight) -> None:
        with pytest.raises(InvalidTransitionError, match="Cannot transition"):
            flight.transition_to(FlightStatus.LANDED)

    def test_cancelled_no_transitions(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.CANCELLED)
        with pytest.raises(InvalidTransitionError, match="Cannot transition"):
            flight.transition_to(FlightStatus.SCHEDULED)

    def test_landed_no_transitions(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.BOARDING)
        flight.transition_to(FlightStatus.DEPARTED)
        flight.transition_to(FlightStatus.IN_AIR)
        flight.transition_to(FlightStatus.LANDED)
        with pytest.raises(InvalidTransitionError, match="Cannot transition"):
            flight.transition_to(FlightStatus.SCHEDULED)

    def test_delayed_to_boarding(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.DELAYED)
        flight.transition_to(FlightStatus.BOARDING)
        assert flight.status == FlightStatus.BOARDING

    def test_delayed_to_cancelled(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.DELAYED)
        flight.transition_to(FlightStatus.CANCELLED)
        assert flight.status == FlightStatus.CANCELLED

    def test_delayed_to_scheduled(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.DELAYED)
        flight.transition_to(FlightStatus.SCHEDULED)
        assert flight.status == FlightStatus.SCHEDULED


class TestFlightDelay:
    def test_add_delay(self, flight: Flight) -> None:
        flight.add_delay(30)
        assert flight.delay_minutes == 30

    def test_add_delay_cumulative(self, flight: Flight) -> None:
        flight.add_delay(30)
        flight.add_delay(15)
        assert flight.delay_minutes == 45

    def test_add_delay_transitions_to_delayed(self, flight: Flight) -> None:
        flight.add_delay(30)
        assert flight.status == FlightStatus.DELAYED

    def test_negative_delay(self, flight: Flight) -> None:
        with pytest.raises(ValidationError, match="Delay minutes cannot be negative"):
            flight.add_delay(-10)

    def test_delay_non_scheduled_no_transition(self, flight: Flight) -> None:
        flight.transition_to(FlightStatus.BOARDING)
        flight.add_delay(15)
        assert flight.status == FlightStatus.BOARDING
        assert flight.delay_minutes == 15
