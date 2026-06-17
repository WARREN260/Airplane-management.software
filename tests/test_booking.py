"""Tests for the Booking model."""

from __future__ import annotations

from datetime import datetime

import pytest

from airport_management.exceptions import BookingInactiveError, StateError, ValidationError
from airport_management.models.booking import Booking, BookingStatus, SeatClass


class TestBookingCreation:
    def test_create_valid(self, booking: Booking) -> None:
        assert booking.booking_id == "B001"
        assert booking.passenger_id == "P001"
        assert booking.flight_number == "AA100"
        assert booking.seat_class == SeatClass.ECONOMY
        assert booking.base_price == 350.0
        assert booking.status == BookingStatus.CONFIRMED

    def test_empty_booking_id(self) -> None:
        with pytest.raises(ValidationError, match="Booking ID cannot be empty"):
            Booking("", "P1", "AA100", SeatClass.ECONOMY, 100.0, datetime.now())

    def test_negative_price(self) -> None:
        with pytest.raises(ValidationError, match="Base price cannot be negative"):
            Booking("B1", "P1", "AA100", SeatClass.ECONOMY, -100.0, datetime.now())

    def test_zero_price(self) -> None:
        b = Booking("B1", "P1", "AA100", SeatClass.ECONOMY, 0.0, datetime.now())
        assert b.base_price == 0.0


class TestBookingPricing:
    def test_economy_price(self, booking: Booking) -> None:
        assert booking.total_price == 350.0

    def test_business_price(self) -> None:
        b = Booking("B1", "P1", "AA100", SeatClass.BUSINESS, 350.0, datetime.now())
        assert b.total_price == 875.0

    def test_first_class_price(self) -> None:
        b = Booking("B1", "P1", "AA100", SeatClass.FIRST, 350.0, datetime.now())
        assert b.total_price == 1750.0


class TestBookingStatus:
    def test_is_active_confirmed(self, booking: Booking) -> None:
        assert booking.is_active is True

    def test_is_active_checked_in(self, booking: Booking) -> None:
        booking.check_in("12A")
        assert booking.is_active is True

    def test_not_active_cancelled(self, booking: Booking) -> None:
        booking.cancel()
        assert booking.is_active is False

    def test_not_active_no_show(self, booking: Booking) -> None:
        booking.mark_no_show()
        assert booking.is_active is False


class TestBookingCancel:
    def test_cancel_confirmed(self, booking: Booking) -> None:
        refund = booking.cancel()
        assert booking.status == BookingStatus.CANCELLED
        assert refund == 350.0

    def test_cancel_checked_in(self, booking: Booking) -> None:
        booking.check_in("12A")
        refund = booking.cancel()
        assert refund == 175.0  # 50% refund after check-in

    def test_cancel_already_cancelled(self, booking: Booking) -> None:
        booking.cancel()
        with pytest.raises(BookingInactiveError, match="already inactive"):
            booking.cancel()

    def test_cancel_no_show(self, booking: Booking) -> None:
        booking.mark_no_show()
        with pytest.raises(BookingInactiveError, match="already inactive"):
            booking.cancel()


class TestBookingCheckIn:
    def test_check_in(self, booking: Booking) -> None:
        booking.check_in("12A")
        assert booking.status == BookingStatus.CHECKED_IN
        assert booking.seat_number == "12A"
        assert booking.checked_in_at is not None

    def test_check_in_not_confirmed(self, booking: Booking) -> None:
        booking.check_in("12A")
        with pytest.raises(StateError, match="Cannot check in"):
            booking.check_in("12B")


class TestBookingBoard:
    def test_board(self, booking: Booking) -> None:
        booking.check_in("12A")
        booking.board()
        assert booking.status == BookingStatus.BOARDED

    def test_board_not_checked_in(self, booking: Booking) -> None:
        with pytest.raises(StateError, match="must check in"):
            booking.board()


class TestBookingComplete:
    def test_complete(self, booking: Booking) -> None:
        booking.check_in("12A")
        booking.board()
        booking.complete()
        assert booking.status == BookingStatus.COMPLETED

    def test_complete_not_boarded(self, booking: Booking) -> None:
        with pytest.raises(StateError, match="must board"):
            booking.complete()


class TestBookingNoShow:
    def test_mark_no_show_confirmed(self, booking: Booking) -> None:
        booking.mark_no_show()
        assert booking.status == BookingStatus.NO_SHOW

    def test_mark_no_show_checked_in(self, booking: Booking) -> None:
        booking.check_in("12A")
        booking.mark_no_show()
        assert booking.status == BookingStatus.NO_SHOW

    def test_mark_no_show_boarded(self, booking: Booking) -> None:
        booking.check_in("12A")
        booking.board()
        with pytest.raises(StateError, match="Cannot mark no-show"):
            booking.mark_no_show()
