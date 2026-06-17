"""Tests for the CLI application."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from airport_management.cli.app import AirportApp


@pytest.fixture
def app() -> AirportApp:
    return AirportApp()


@pytest.fixture
def loaded_app() -> AirportApp:
    """App with an airplane, flight, and passenger already registered."""
    a = AirportApp()
    with patch("builtins.input", side_effect=["N12345", "737", "Boeing", "189", "5765", ""]):
        a._register_airplane()
    with patch("builtins.input", side_effect=[
        "AA100", "JFK", "LAX", "N12345", "189",
        "2026-12-01 08:00", "2026-12-01 13:00",
    ]):
        a._schedule_flight()
    with patch("builtins.input", side_effect=["P001", "John", "Doe", "j@d.com", "", ""]):
        a._register_passenger()
    return a


# ── Main Menu ────────────────────────────────────────────────────────────


class TestMainMenu:
    def test_exit(self, app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["0", "y"]):
            app._main_menu()
            assert app._running is False

    def test_exit_cancelled(self, app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["0", "n"]):
            app._main_menu()
            assert app._running is True

    def test_invalid_option(self, app: AirportApp, capsys: pytest.CaptureFixture[str]) -> None:
        with patch("builtins.input", return_value="9"):
            app._main_menu()
        assert "Error" in capsys.readouterr().out

    def test_airplane_menu_dispatch(self, app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["1", "0"]):
            app._main_menu()

    def test_flight_menu_dispatch(self, app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["2", "0"]):
            app._main_menu()

    def test_passenger_menu_dispatch(self, app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["3", "0"]):
            app._main_menu()

    def test_booking_menu_dispatch(self, app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["4", "0"]):
            app._main_menu()

    def test_reports_menu_dispatch(self, app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["5", "0"]):
            app._main_menu()


# ── Airplane Management ──────────────────────────────────────────────────


class TestAirplaneMenu:
    def test_register_airplane(self, app: AirportApp, capsys: pytest.CaptureFixture[str]) -> None:
        inputs = ["N99999", "A320", "Airbus", "180", "6000", "2022"]
        with patch("builtins.input", side_effect=inputs):
            app._register_airplane()
        out = capsys.readouterr().out
        assert "N99999" in out
        assert "registered" in out.lower()

    def test_register_airplane_invalid_capacity(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        inputs = ["N99999", "A320", "Airbus", "0", "6000", "2022"]
        with patch("builtins.input", side_effect=inputs):
            app._register_airplane()
        assert "Error" in capsys.readouterr().out

    def test_register_airplane_missing_fields(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        inputs = ["", "", "", "", "", ""]
        with patch("builtins.input", side_effect=inputs):
            app._register_airplane()
        assert "Error" in capsys.readouterr().out

    def test_list_airplanes_empty(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        app._list_airplanes()
        assert "No airplanes" in capsys.readouterr().out

    def test_list_airplanes_with_data(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        loaded_app._list_airplanes()
        out = capsys.readouterr().out
        assert "N12345" in out

    def test_view_airplane_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", return_value="NOPE"):
            app._view_airplane()
        assert "Error" in capsys.readouterr().out

    def test_view_airplane_found(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", return_value="N12345"):
            loaded_app._view_airplane()
        out = capsys.readouterr().out
        assert "N12345" in out
        assert "Boeing" in out

    def test_change_status_grounded(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["N12345", "grounded"]):
            loaded_app._change_airplane_status()
        out = capsys.readouterr().out
        assert "GROUNDED" in out

    def test_change_status_maintenance(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["N12345", "maintenance"]):
            loaded_app._change_airplane_status()
        out = capsys.readouterr().out
        assert "MAINTENANCE" in out

    def test_change_status_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["NOPE", "active"]):
            app._change_airplane_status()
        assert "Error" in capsys.readouterr().out

    def test_change_status_empty_choice(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["N12345", ""]):
            loaded_app._change_airplane_status()

    def test_log_flight_hours(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["N12345", "100"]):
            loaded_app._log_flight_hours()
        out = capsys.readouterr().out
        assert "100.0" in out

    def test_log_flight_hours_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["NOPE", "10"]):
            app._log_flight_hours()
        assert "Error" in capsys.readouterr().out

    def test_log_flight_hours_none_input(self, app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["N12345", ""]):
            app._log_flight_hours()

    def test_log_maintenance_hours(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["N12345", "50"]):
            loaded_app._log_maintenance_hours()
        out = capsys.readouterr().out
        assert "50.0" in out

    def test_log_maintenance_hours_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["NOPE", "10"]):
            app._log_maintenance_hours()
        assert "Error" in capsys.readouterr().out

    def test_log_maintenance_hours_none_input(self, app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["N12345", ""]):
            app._log_maintenance_hours()

    def test_airplane_menu_invalid(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", return_value="9"):
            app._airplane_menu()
        assert "Error" in capsys.readouterr().out

    def test_airplane_menu_back(self, app: AirportApp) -> None:
        with patch("builtins.input", return_value="0"):
            app._airplane_menu()

    def test_airplane_needs_maintenance_warning(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["N12345", "600"]):
            loaded_app._log_flight_hours()
        out = capsys.readouterr().out
        assert "maintenance" in out.lower()


# ── Flight Management ────────────────────────────────────────────────────


class TestFlightMenu:
    def test_schedule_flight(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        inputs = [
            "BB200", "SFO", "ORD", "N12345", "100",
            "2026-12-02 10:00", "2026-12-02 14:00",
        ]
        with patch("builtins.input", side_effect=inputs):
            loaded_app._schedule_flight()
        out = capsys.readouterr().out
        assert "BB200" in out

    def test_schedule_flight_bad_date(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        inputs = [
            "BB200", "SFO", "ORD", "N12345", "100",
            "bad-date", "also-bad",
        ]
        with patch("builtins.input", side_effect=inputs):
            loaded_app._schedule_flight()
        assert "Error" in capsys.readouterr().out

    def test_schedule_flight_missing_fields(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        inputs = ["", "", "", "", "", "", ""]
        with patch("builtins.input", side_effect=inputs):
            app._schedule_flight()
        assert "Error" in capsys.readouterr().out

    def test_schedule_flight_unknown_airplane(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        inputs = [
            "AA100", "JFK", "LAX", "NOPE", "189",
            "2026-12-01 08:00", "2026-12-01 13:00",
        ]
        with patch("builtins.input", side_effect=inputs):
            app._schedule_flight()
        assert "Error" in capsys.readouterr().out

    def test_list_flights_empty(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        app._list_flights()
        assert "No flights" in capsys.readouterr().out

    def test_list_flights_with_data(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        loaded_app._list_flights()
        out = capsys.readouterr().out
        assert "AA100" in out

    def test_view_flight_found(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", return_value="AA100"):
            loaded_app._view_flight()
        out = capsys.readouterr().out
        assert "AA100" in out
        assert "JFK" in out

    def test_view_flight_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", return_value="NOPE"):
            app._view_flight()
        assert "Error" in capsys.readouterr().out

    def test_cancel_flight(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["AA100", "y"]):
            loaded_app._cancel_flight()
        out = capsys.readouterr().out
        assert "cancelled" in out.lower()

    def test_cancel_flight_not_confirmed(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["AA100", "n"]):
            loaded_app._cancel_flight()

    def test_cancel_flight_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["NOPE", "y"]):
            app._cancel_flight()
        assert "Error" in capsys.readouterr().out

    def test_delay_flight(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["AA100", "30"]):
            loaded_app._delay_flight()
        out = capsys.readouterr().out
        assert "delayed" in out.lower()

    def test_delay_flight_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["NOPE", "30"]):
            app._delay_flight()
        assert "Error" in capsys.readouterr().out

    def test_delay_flight_none_input(self, app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["AA100", ""]):
            app._delay_flight()

    def test_search_flights_no_results(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["ZZZ", "", ""]):
            loaded_app._search_flights()
        assert "No flights match" in capsys.readouterr().out

    def test_search_flights_with_results(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["JFK", "", ""]):
            loaded_app._search_flights()
        out = capsys.readouterr().out
        assert "AA100" in out

    def test_search_flights_bad_date(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["", "", "bad-date"]):
            loaded_app._search_flights()
        assert "Error" in capsys.readouterr().out

    def test_search_flights_by_date(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["", "", "2026-12-01"]):
            loaded_app._search_flights()
        out = capsys.readouterr().out
        assert "AA100" in out

    def test_flight_menu_invalid(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", return_value="9"):
            app._flight_menu()
        assert "Error" in capsys.readouterr().out

    def test_flight_menu_back(self, app: AirportApp) -> None:
        with patch("builtins.input", return_value="0"):
            app._flight_menu()

    def test_view_delayed_flight(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["AA100", "30"]):
            loaded_app._delay_flight()
        capsys.readouterr()
        with patch("builtins.input", return_value="AA100"):
            loaded_app._view_flight()
        out = capsys.readouterr().out
        assert "Delayed" in out or "30" in out


# ── Passenger Management ─────────────────────────────────────────────────


class TestPassengerMenu:
    def test_register_passenger(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        inputs = ["P-TEST", "Alice", "Smith", "alice@test.com", "AB123456", ""]
        with patch("builtins.input", side_effect=inputs):
            app._register_passenger()
        out = capsys.readouterr().out
        assert "Alice Smith" in out

    def test_register_passenger_auto_id(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        inputs = ["", "Alice", "Smith", "alice@test.com", "", ""]
        with patch("builtins.input", side_effect=inputs):
            app._register_passenger()
        out = capsys.readouterr().out
        assert "Generated ID" in out
        assert "registered" in out.lower()

    def test_register_passenger_invalid_email(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        inputs = ["P-TEST", "Alice", "Smith", "bademail", "", ""]
        with patch("builtins.input", side_effect=inputs):
            app._register_passenger()
        assert "Error" in capsys.readouterr().out

    def test_register_passenger_missing_fields(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        inputs = ["P-TEST", "", "", "", "", ""]
        with patch("builtins.input", side_effect=inputs):
            app._register_passenger()
        assert "Error" in capsys.readouterr().out

    def test_list_passengers_empty(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        app._list_passengers()
        assert "No passengers" in capsys.readouterr().out

    def test_list_passengers_with_data(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        loaded_app._list_passengers()
        out = capsys.readouterr().out
        assert "John" in out

    def test_view_passenger_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", return_value="NOPE"):
            app._view_passenger()
        assert "Error" in capsys.readouterr().out

    def test_view_passenger_found(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", return_value="P001"):
            loaded_app._view_passenger()
        out = capsys.readouterr().out
        assert "John Doe" in out

    def test_view_passenger_with_bookings(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["BK-T", "P001", "AA100", "economy", "100"]):
            loaded_app._create_booking()
        capsys.readouterr()
        with patch("builtins.input", return_value="P001"):
            loaded_app._view_passenger()
        out = capsys.readouterr().out
        assert "BK-T" in out

    def test_passenger_menu_invalid(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", return_value="9"):
            app._passenger_menu()
        assert "Error" in capsys.readouterr().out

    def test_passenger_menu_back(self, app: AirportApp) -> None:
        with patch("builtins.input", return_value="0"):
            app._passenger_menu()


# ── Booking Management ───────────────────────────────────────────────────


class TestBookingMenu:
    def test_create_booking(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["BK-001", "P001", "AA100", "economy", "350"]):
            loaded_app._create_booking()
        out = capsys.readouterr().out
        assert "BK-001" in out
        assert "created" in out.lower()

    def test_create_booking_auto_id(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["", "P001", "AA100", "economy", "350"]):
            loaded_app._create_booking()
        out = capsys.readouterr().out
        assert "Generated ID" in out

    def test_create_booking_business(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["BK-B", "P001", "AA100", "business", "200"]):
            loaded_app._create_booking()
        out = capsys.readouterr().out
        assert "500.00" in out  # 200 * 2.5

    def test_create_booking_unknown_passenger(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        with patch("builtins.input", side_effect=["BK-001", "NOPE", "AA100", "economy", "350"]):
            loaded_app._create_booking()
        assert "Error" in capsys.readouterr().out

    def test_create_booking_empty_seat_choice(
        self, loaded_app: AirportApp
    ) -> None:
        with patch("builtins.input", side_effect=["BK-001", "P001", "AA100", "", "350"]):
            loaded_app._create_booking()

    def test_list_bookings_empty(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        app._list_bookings()
        assert "No bookings" in capsys.readouterr().out

    def test_list_bookings_with_data(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["BK-001", "P001", "AA100", "economy", "350"]):
            loaded_app._create_booking()
        capsys.readouterr()
        loaded_app._list_bookings()
        out = capsys.readouterr().out
        assert "BK-001" in out

    def test_view_booking(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["BK-001", "P001", "AA100", "economy", "350"]):
            loaded_app._create_booking()
        capsys.readouterr()
        with patch("builtins.input", return_value="BK-001"):
            loaded_app._view_booking()
        out = capsys.readouterr().out
        assert "BK-001" in out
        assert "Economy" in out

    def test_view_booking_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", return_value="NOPE"):
            app._view_booking()
        assert "Error" in capsys.readouterr().out

    def test_cancel_booking(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["BK-001", "P001", "AA100", "economy", "350"]):
            loaded_app._create_booking()
        capsys.readouterr()
        with patch("builtins.input", side_effect=["BK-001", "y"]):
            loaded_app._cancel_booking()
        out = capsys.readouterr().out
        assert "cancelled" in out.lower()
        assert "350.00" in out

    def test_cancel_booking_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["NOPE", "y"]):
            app._cancel_booking()
        assert "Error" in capsys.readouterr().out

    def test_cancel_booking_declined(self, loaded_app: AirportApp) -> None:
        with patch("builtins.input", side_effect=["BK-001", "n"]):
            loaded_app._cancel_booking()

    def test_check_in(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["BK-001", "P001", "AA100", "economy", "350"]):
            loaded_app._create_booking()
        capsys.readouterr()
        with patch("builtins.input", side_effect=["BK-001", "12A"]):
            loaded_app._check_in_booking()
        out = capsys.readouterr().out
        assert "checked in" in out.lower()
        assert "12A" in out

    def test_check_in_no_seat(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["BK-001", ""]):
            app._check_in_booking()
        assert "Error" in capsys.readouterr().out

    def test_check_in_not_found(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["NOPE", "12A"]):
            app._check_in_booking()
        assert "Error" in capsys.readouterr().out

    def test_booking_menu_invalid(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", return_value="9"):
            app._booking_menu()
        assert "Error" in capsys.readouterr().out

    def test_booking_menu_back(self, app: AirportApp) -> None:
        with patch("builtins.input", return_value="0"):
            app._booking_menu()


# ── Reports ──────────────────────────────────────────────────────────────


class TestReports:
    def test_system_overview_empty(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        app._system_overview()
        out = capsys.readouterr().out
        assert "Total airplanes" in out

    def test_system_overview_with_data(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        loaded_app._system_overview()
        out = capsys.readouterr().out
        assert "1" in out

    def test_revenue_report(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", side_effect=["BK-001", "P001", "AA100", "economy", "350"]):
            loaded_app._create_booking()
        capsys.readouterr()
        loaded_app._revenue_report()
        out = capsys.readouterr().out
        assert "350.00" in out

    def test_occupancy_report_empty(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        app._occupancy_report()
        assert "No flights" in capsys.readouterr().out

    def test_occupancy_report_with_data(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        loaded_app._occupancy_report()
        out = capsys.readouterr().out
        assert "AA100" in out

    def test_maintenance_report_empty(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        app._maintenance_report()
        assert "No airplanes" in capsys.readouterr().out

    def test_maintenance_report_with_data(
        self, loaded_app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        capsys.readouterr()
        loaded_app._maintenance_report()
        out = capsys.readouterr().out
        assert "N12345" in out

    def test_reports_menu_invalid(
        self, app: AirportApp, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with patch("builtins.input", return_value="9"):
            app._reports_menu()
        assert "Error" in capsys.readouterr().out

    def test_reports_menu_back(self, app: AirportApp) -> None:
        with patch("builtins.input", return_value="0"):
            app._reports_menu()


# ── UI Helpers ───────────────────────────────────────────────────────────


class TestUIHelpers:
    def test_prompt_int_invalid(self, capsys: pytest.CaptureFixture[str]) -> None:
        from airport_management.cli.ui_helpers import prompt_int

        with patch("builtins.input", return_value="abc"):
            result = prompt_int("Test")
        assert result is None

    def test_prompt_int_valid(self) -> None:
        from airport_management.cli.ui_helpers import prompt_int

        with patch("builtins.input", return_value="42"):
            result = prompt_int("Test")
        assert result == 42

    def test_prompt_int_default(self) -> None:
        from airport_management.cli.ui_helpers import prompt_int

        with patch("builtins.input", return_value=""):
            result = prompt_int("Test", default=10)
        assert result == 10

    def test_prompt_float_invalid(self, capsys: pytest.CaptureFixture[str]) -> None:
        from airport_management.cli.ui_helpers import prompt_float

        with patch("builtins.input", return_value="abc"):
            result = prompt_float("Test")
        assert result is None

    def test_prompt_float_valid(self) -> None:
        from airport_management.cli.ui_helpers import prompt_float

        with patch("builtins.input", return_value="3.14"):
            result = prompt_float("Test")
        assert result == 3.14

    def test_prompt_choice_invalid(self, capsys: pytest.CaptureFixture[str]) -> None:
        from airport_management.cli.ui_helpers import prompt_choice

        with patch("builtins.input", return_value="invalid"):
            result = prompt_choice("Pick", ["a", "b"])
        assert result is None

    def test_prompt_choice_valid(self) -> None:
        from airport_management.cli.ui_helpers import prompt_choice

        with patch("builtins.input", return_value="a"):
            result = prompt_choice("Pick", ["a", "b"])
        assert result == "a"

    def test_prompt_eof(self) -> None:
        from airport_management.cli.ui_helpers import prompt

        with patch("builtins.input", side_effect=EOFError):
            result = prompt("Test", "default")
        assert result == "default"

    def test_print_table_empty(self, capsys: pytest.CaptureFixture[str]) -> None:
        from airport_management.cli.ui_helpers import print_table

        print_table(["A", "B"], [])
        assert "No data" in capsys.readouterr().out

    def test_print_table_with_data(self, capsys: pytest.CaptureFixture[str]) -> None:
        from airport_management.cli.ui_helpers import print_table

        print_table(["Name", "Age"], [["Alice", "30"], ["Bob", "25"]])
        out = capsys.readouterr().out
        assert "Alice" in out
        assert "Bob" in out

    def test_confirm_yes(self) -> None:
        from airport_management.cli.ui_helpers import confirm

        with patch("builtins.input", return_value="y"):
            assert confirm("Sure?") is True

    def test_confirm_no(self) -> None:
        from airport_management.cli.ui_helpers import confirm

        with patch("builtins.input", return_value="n"):
            assert confirm("Sure?") is False


class TestMainEntry:
    def test_main_keyboard_interrupt(self, capsys: pytest.CaptureFixture[str]) -> None:
        from airport_management.cli.app import main

        with patch.object(AirportApp, "run", side_effect=KeyboardInterrupt):
            main()
        out = capsys.readouterr().out
        assert "Goodbye" in out or "Interrupted" in out
