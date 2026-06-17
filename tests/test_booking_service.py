"""Tests for the BookingService."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from airport_management.exceptions import (
    BookingNotFoundError,
    DuplicatePassengerError,
    FlightCancelledError,
    FlightFullError,
    FlightNotFoundError,
    PassengerNotFoundError,
)
from airport_management.models.booking import BookingStatus, SeatClass
from airport_management.models.flight import Flight, FlightStatus
from airport_management.models.passenger import Passenger
from airport_management.services.booking_service import BookingService


@pytest.fixture
def service() -> BookingService:
    svc = BookingService()
    passenger = Passenger("P001", "John", "Doe", "john@example.com", "AB123456")
    svc.register_passenger(passenger)
    now = datetime.now()
    flight = Flight(
        flight_number="AA100",
        origin="JFK",
        destination="LAX",
        departure_time=now + timedelta(hours=2),
        arrival_time=now + timedelta(hours=7),
        airplane_registration="N12345",
        capacity=3,
    )
    svc.register_flight(flight)
    return svc


class TestRegister:
    def test_register_passenger(self) -> None:
        svc = BookingService()
        p = Passenger("P001", "John", "Doe", "j@d.com")
        svc.register_passenger(p)
        assert svc.get_passenger("P001").full_name == "John Doe"

    def test_register_duplicate_passenger(self, service: BookingService) -> None:
        p = Passenger("P001", "Jane", "Doe", "jane@d.com")
        with pytest.raises(DuplicatePassengerError, match="already exists"):
            service.register_passenger(p)

    def test_register_flight(self) -> None:
        svc = BookingService()
        now = datetime.now()
        f = Flight("AA100", "JFK", "LAX", now, now + timedelta(hours=5), "N12345", 100)
        svc.register_flight(f)
        assert svc.get_flight("AA100").flight_number == "AA100"

    def test_register_duplicate_flight(self, service: BookingService) -> None:
        now = datetime.now()
        f = Flight("AA100", "JFK", "LAX", now, now + timedelta(hours=5), "N12345", 100)
        with pytest.raises(Exception, match="already exists"):
            service.register_flight(f)

    def test_get_passenger_not_found(self) -> None:
        svc = BookingService()
        with pytest.raises(PassengerNotFoundError, match="not found"):
            svc.get_passenger("NOPE")

    def test_get_flight_not_found(self) -> None:
        svc = BookingService()
        with pytest.raises(FlightNotFoundError, match="not found"):
            svc.get_flight("NOPE")


class TestCreateBooking:
    def test_create(self, service: BookingService) -> None:
        booking = service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 350.0)
        assert booking.booking_id == "B001"
        assert service.total_bookings == 1

    def test_create_business(self, service: BookingService) -> None:
        booking = service.create_booking("B001", "P001", "AA100", SeatClass.BUSINESS, 350.0)
        assert booking.total_price == 875.0

    def test_flight_full(self, service: BookingService) -> None:
        service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        service.create_booking("B002", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        service.create_booking("B003", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        with pytest.raises(FlightFullError, match="fully booked"):
            service.create_booking("B004", "P001", "AA100", SeatClass.ECONOMY, 100.0)

    def test_cancelled_flight(self, service: BookingService) -> None:
        flight = service.get_flight("AA100")
        flight.transition_to(FlightStatus.CANCELLED)
        with pytest.raises(FlightCancelledError, match="cancelled"):
            service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 100.0)

    def test_unknown_passenger(self, service: BookingService) -> None:
        with pytest.raises(PassengerNotFoundError, match="not found"):
            service.create_booking("B001", "NOPE", "AA100", SeatClass.ECONOMY, 100.0)

    def test_unknown_flight(self, service: BookingService) -> None:
        with pytest.raises(FlightNotFoundError, match="not found"):
            service.create_booking("B001", "P001", "NOPE", SeatClass.ECONOMY, 100.0)


class TestCancelBooking:
    def test_cancel(self, service: BookingService) -> None:
        service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 350.0)
        refund = service.cancel_booking("B001")
        assert refund == 350.0

    def test_cancel_releases_seat(self, service: BookingService) -> None:
        service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        flight = service.get_flight("AA100")
        assert flight.booked_seats == 1
        service.cancel_booking("B001")
        assert flight.booked_seats == 0

    def test_cancel_not_found(self, service: BookingService) -> None:
        with pytest.raises(BookingNotFoundError, match="not found"):
            service.cancel_booking("NOPE")


class TestCheckIn:
    def test_check_in(self, service: BookingService) -> None:
        service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        service.check_in("B001", "12A")
        booking = service.get_booking("B001")
        assert booking.status == BookingStatus.CHECKED_IN
        assert booking.seat_number == "12A"


class TestQueries:
    def test_bookings_for_passenger(self, service: BookingService) -> None:
        service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        result = service.get_bookings_for_passenger("P001")
        assert len(result) == 1

    def test_bookings_for_flight(self, service: BookingService) -> None:
        service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        result = service.get_bookings_for_flight("AA100")
        assert len(result) == 1

    def test_active_bookings(self, service: BookingService) -> None:
        service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        service.create_booking("B002", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        service.cancel_booking("B002")
        result = service.get_active_bookings()
        assert len(result) == 1

    def test_revenue(self, service: BookingService) -> None:
        service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        service.create_booking("B002", "P001", "AA100", SeatClass.BUSINESS, 100.0)
        revenue = service.get_revenue()
        assert revenue == 350.0  # 100 + 250

    def test_revenue_per_flight(self, service: BookingService) -> None:
        service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        revenue = service.get_revenue(flight_number="AA100")
        assert revenue == 100.0

    def test_revenue_excludes_cancelled(self, service: BookingService) -> None:
        service.create_booking("B001", "P001", "AA100", SeatClass.ECONOMY, 100.0)
        service.cancel_booking("B001")
        assert service.get_revenue() == 0.0
