"""Booking management service."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from airport_management.exceptions import (
    BookingNotFoundError,
    DuplicateFlightError,
    DuplicatePassengerError,
    FlightCancelledError,
    FlightFullError,
    FlightNotFoundError,
    PassengerNotFoundError,
)
from airport_management.models.booking import Booking, SeatClass
from airport_management.models.flight import Flight, FlightStatus
from airport_management.models.passenger import Passenger


class BookingService:
    def __init__(self) -> None:
        self._bookings: dict[str, Booking] = {}
        self._passengers: dict[str, Passenger] = {}
        self._flights: dict[str, Flight] = {}

    def register_passenger(self, passenger: Passenger) -> None:
        if passenger.passenger_id in self._passengers:
            raise DuplicatePassengerError(passenger.passenger_id)
        self._passengers[passenger.passenger_id] = passenger

    def register_flight(self, flight: Flight) -> None:
        if flight.flight_number in self._flights:
            raise DuplicateFlightError(flight.flight_number)
        self._flights[flight.flight_number] = flight

    def get_passenger(self, passenger_id: str) -> Passenger:
        if passenger_id not in self._passengers:
            raise PassengerNotFoundError(passenger_id)
        return self._passengers[passenger_id]

    def get_flight(self, flight_number: str) -> Flight:
        if flight_number not in self._flights:
            raise FlightNotFoundError(flight_number)
        return self._flights[flight_number]

    def create_booking(
        self,
        booking_id: str,
        passenger_id: str,
        flight_number: str,
        seat_class: SeatClass,
        base_price: float,
    ) -> Booking:
        passenger = self.get_passenger(passenger_id)
        flight = self.get_flight(flight_number)

        if flight.status == FlightStatus.CANCELLED:
            raise FlightCancelledError(flight_number)
        if flight.is_full:
            raise FlightFullError(flight_number)

        booking = Booking(
            booking_id=booking_id,
            passenger_id=passenger_id,
            flight_number=flight_number,
            seat_class=seat_class,
            base_price=base_price,
            created_at=datetime.now(),
        )
        flight.book_seat()
        passenger.add_booking(booking_id)
        self._bookings[booking_id] = booking
        return booking

    def cancel_booking(self, booking_id: str) -> float:
        booking = self.get_booking(booking_id)
        refund = booking.cancel()
        flight = self._flights.get(booking.flight_number)
        if flight:
            flight.cancel_seat()
        return refund

    def get_booking(self, booking_id: str) -> Booking:
        if booking_id not in self._bookings:
            raise BookingNotFoundError(booking_id)
        return self._bookings[booking_id]

    def check_in(self, booking_id: str, seat_number: str) -> None:
        booking = self.get_booking(booking_id)
        booking.check_in(seat_number)

    def get_bookings_for_passenger(self, passenger_id: str) -> list[Booking]:
        return [b for b in self._bookings.values() if b.passenger_id == passenger_id]

    def get_bookings_for_flight(self, flight_number: str) -> list[Booking]:
        return [b for b in self._bookings.values() if b.flight_number == flight_number]

    def get_active_bookings(self) -> list[Booking]:
        return [b for b in self._bookings.values() if b.is_active]

    def get_revenue(self, flight_number: Optional[str] = None) -> float:
        bookings = self._bookings.values()
        if flight_number:
            bookings = [b for b in bookings if b.flight_number == flight_number]
        return sum(b.total_price for b in bookings if b.is_active)

    @property
    def total_bookings(self) -> int:
        return len(self._bookings)
