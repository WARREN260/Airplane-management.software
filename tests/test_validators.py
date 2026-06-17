"""Tests for validator utilities."""

from __future__ import annotations

from airport_management.utils.validators import (
    validate_airport_code,
    validate_email,
    validate_flight_number,
    validate_passport_number,
)


class TestValidateEmail:
    def test_valid(self) -> None:
        assert validate_email("user@example.com") is True

    def test_valid_plus(self) -> None:
        assert validate_email("user+tag@example.com") is True

    def test_valid_dots(self) -> None:
        assert validate_email("first.last@example.co.uk") is True

    def test_missing_at(self) -> None:
        assert validate_email("userexample.com") is False

    def test_missing_domain(self) -> None:
        assert validate_email("user@") is False

    def test_missing_tld(self) -> None:
        assert validate_email("user@example") is False

    def test_empty(self) -> None:
        assert validate_email("") is False

    def test_spaces(self) -> None:
        assert validate_email("user @example.com") is False


class TestValidateFlightNumber:
    def test_valid(self) -> None:
        assert validate_flight_number("AA100") is True

    def test_valid_single_digit(self) -> None:
        assert validate_flight_number("UA1") is True

    def test_valid_four_digits(self) -> None:
        assert validate_flight_number("DL1234") is True

    def test_lowercase(self) -> None:
        assert validate_flight_number("aa100") is False

    def test_no_digits(self) -> None:
        assert validate_flight_number("AA") is False

    def test_three_letters(self) -> None:
        assert validate_flight_number("AAA100") is False

    def test_five_digits(self) -> None:
        assert validate_flight_number("AA12345") is False

    def test_empty(self) -> None:
        assert validate_flight_number("") is False


class TestValidateAirportCode:
    def test_valid(self) -> None:
        assert validate_airport_code("JFK") is True

    def test_valid_lax(self) -> None:
        assert validate_airport_code("LAX") is True

    def test_lowercase(self) -> None:
        assert validate_airport_code("jfk") is False

    def test_too_short(self) -> None:
        assert validate_airport_code("JF") is False

    def test_too_long(self) -> None:
        assert validate_airport_code("JFKK") is False

    def test_digits(self) -> None:
        assert validate_airport_code("J1K") is False

    def test_empty(self) -> None:
        assert validate_airport_code("") is False


class TestValidatePassportNumber:
    def test_valid(self) -> None:
        assert validate_passport_number("AB123456") is True

    def test_valid_all_digits(self) -> None:
        assert validate_passport_number("123456789") is True

    def test_valid_six_chars(self) -> None:
        assert validate_passport_number("AB1234") is True

    def test_too_short(self) -> None:
        assert validate_passport_number("AB123") is False

    def test_too_long(self) -> None:
        assert validate_passport_number("AB12345678") is False

    def test_lowercase(self) -> None:
        assert validate_passport_number("ab123456") is False

    def test_special_chars(self) -> None:
        assert validate_passport_number("AB-12345") is False

    def test_empty(self) -> None:
        assert validate_passport_number("") is False
