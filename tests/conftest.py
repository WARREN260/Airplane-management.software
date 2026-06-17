"""Shared test fixtures."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from airport_management.models.airplane import Airplane
from airport_management.models.airport import Airport, Gate, Runway
from airport_management.models.booking import Booking, SeatClass
from airport_management.models.flight import Flight
from airport_management.models.passenger import Passenger


@pytest.fixture
def airplane() -> Airplane:
    return Airplane(
        registration="N12345",
        model="737-800",
        manufacturer="Boeing",
        capacity=189,
        range_km=5765.0,
        year_manufactured=2020,
    )


@pytest.fixture
def airport() -> Airport:
    return Airport(
        code="JFK",
        name="John F. Kennedy International Airport",
        city="New York",
        country="USA",
        latitude=40.6413,
        longitude=-73.7781,
    )


@pytest.fixture
def passenger() -> Passenger:
    return Passenger(
        passenger_id="P001",
        first_name="John",
        last_name="Doe",
        email="john.doe@example.com",
        passport_number="AB123456",
    )


@pytest.fixture
def flight() -> Flight:
    now = datetime.now()
    return Flight(
        flight_number="AA100",
        origin="JFK",
        destination="LAX",
        departure_time=now + timedelta(hours=2),
        arrival_time=now + timedelta(hours=7),
        airplane_registration="N12345",
        capacity=189,
    )


@pytest.fixture
def booking() -> Booking:
    return Booking(
        booking_id="B001",
        passenger_id="P001",
        flight_number="AA100",
        seat_class=SeatClass.ECONOMY,
        base_price=350.0,
        created_at=datetime.now(),
    )


@pytest.fixture
def runway() -> Runway:
    return Runway(name="09L/27R", length_m=3460.0)


@pytest.fixture
def gate() -> Gate:
    return Gate(number="A1", terminal="T1")
