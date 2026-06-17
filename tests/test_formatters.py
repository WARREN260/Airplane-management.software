"""Tests for formatter utilities."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from airport_management.models.flight import Flight
from airport_management.utils.formatters import (
    format_duration,
    format_flight_summary,
    format_price,
)


class TestFormatDuration:
    def test_hours_and_minutes(self) -> None:
        assert format_duration(timedelta(hours=5, minutes=30)) == "5h 30m"

    def test_hours_only(self) -> None:
        assert format_duration(timedelta(hours=3)) == "3h 0m"

    def test_minutes_only(self) -> None:
        assert format_duration(timedelta(minutes=45)) == "0h 45m"

    def test_zero(self) -> None:
        assert format_duration(timedelta()) == "0h 0m"

    def test_negative(self) -> None:
        assert format_duration(timedelta(hours=-1)) == "0h 0m"

    def test_large_duration(self) -> None:
        assert format_duration(timedelta(hours=24, minutes=15)) == "24h 15m"


class TestFormatPrice:
    def test_basic(self) -> None:
        assert format_price(350.0) == "USD 350.00"

    def test_custom_currency(self) -> None:
        assert format_price(100.0, currency="EUR") == "EUR 100.00"

    def test_zero(self) -> None:
        assert format_price(0.0) == "USD 0.00"

    def test_large(self) -> None:
        assert format_price(1_250_000.50) == "USD 1,250,000.50"

    def test_negative(self) -> None:
        with pytest.raises(ValueError, match="Price cannot be negative"):
            format_price(-100.0)


class TestFormatFlightSummary:
    def test_summary(self) -> None:
        now = datetime.now()
        flight = Flight(
            flight_number="AA100",
            origin="JFK",
            destination="LAX",
            departure_time=now,
            arrival_time=now + timedelta(hours=5, minutes=30),
            airplane_registration="N12345",
            capacity=189,
        )
        summary = format_flight_summary(flight)
        assert "AA100" in summary
        assert "JFK" in summary
        assert "LAX" in summary
        assert "5h 30m" in summary
        assert "189/189" in summary

    def test_summary_with_bookings(self) -> None:
        now = datetime.now()
        flight = Flight(
            flight_number="UA200",
            origin="SFO",
            destination="ORD",
            departure_time=now,
            arrival_time=now + timedelta(hours=4),
            airplane_registration="N67890",
            capacity=150,
        )
        flight.booked_seats = 50
        summary = format_flight_summary(flight)
        assert "100/150" in summary
