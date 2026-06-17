"""Custom exception hierarchy for the airport management system."""

from __future__ import annotations


class AirportManagementError(Exception):
    """Base exception for all airport management errors."""

    def __init__(self, message: str, code: str = "UNKNOWN_ERROR") -> None:
        self.message = message
        self.code = code
        super().__init__(self.message)


# --- Validation errors ---


class ValidationError(AirportManagementError):
    """Raised when input data fails validation."""

    def __init__(self, message: str, field: str = "") -> None:
        self.field = field
        super().__init__(message, code="VALIDATION_ERROR")


class InvalidEmailError(ValidationError):
    """Raised for invalid email addresses."""

    def __init__(self, email: str) -> None:
        super().__init__(f"Invalid email address: {email}", field="email")


class InvalidFlightNumberError(ValidationError):
    """Raised for invalid flight numbers."""

    def __init__(self, flight_number: str) -> None:
        super().__init__(
            f"Invalid flight number: {flight_number}. Expected format: AA1234",
            field="flight_number",
        )


class InvalidAirportCodeError(ValidationError):
    """Raised for invalid airport codes."""

    def __init__(self, code: str) -> None:
        super().__init__(
            f"Invalid airport code: {code}. Must be 3 uppercase letters",
            field="code",
        )


class InvalidCapacityError(ValidationError):
    """Raised when capacity is not positive."""

    def __init__(self, capacity: int) -> None:
        super().__init__(f"Capacity must be positive, got {capacity}", field="capacity")


# --- Not-found errors ---


class NotFoundError(AirportManagementError):
    """Raised when a requested entity does not exist."""

    def __init__(self, entity_type: str, identifier: str) -> None:
        self.entity_type = entity_type
        self.identifier = identifier
        super().__init__(
            f"{entity_type} '{identifier}' not found", code="NOT_FOUND"
        )


class AirplaneNotFoundError(NotFoundError):
    def __init__(self, registration: str) -> None:
        super().__init__("Airplane", registration)


class FlightNotFoundError(NotFoundError):
    def __init__(self, flight_number: str) -> None:
        super().__init__("Flight", flight_number)


class PassengerNotFoundError(NotFoundError):
    def __init__(self, passenger_id: str) -> None:
        super().__init__("Passenger", passenger_id)


class BookingNotFoundError(NotFoundError):
    def __init__(self, booking_id: str) -> None:
        super().__init__("Booking", booking_id)


# --- Duplicate / conflict errors ---


class DuplicateError(AirportManagementError):
    """Raised when trying to create an entity that already exists."""

    def __init__(self, entity_type: str, identifier: str) -> None:
        self.entity_type = entity_type
        self.identifier = identifier
        super().__init__(
            f"{entity_type} '{identifier}' already exists", code="DUPLICATE"
        )


class DuplicateAirplaneError(DuplicateError):
    def __init__(self, registration: str) -> None:
        super().__init__("Airplane", registration)


class DuplicateFlightError(DuplicateError):
    def __init__(self, flight_number: str) -> None:
        super().__init__("Flight", flight_number)


class DuplicatePassengerError(DuplicateError):
    def __init__(self, passenger_id: str) -> None:
        super().__init__("Passenger", passenger_id)


class DuplicateBookingError(DuplicateError):
    def __init__(self, booking_id: str) -> None:
        super().__init__("Booking", booking_id)


# --- Business logic / state errors ---


class StateError(AirportManagementError):
    """Raised when an operation is invalid for the current entity state."""

    def __init__(self, message: str) -> None:
        super().__init__(message, code="INVALID_STATE")


class FlightFullError(StateError):
    """Raised when trying to book a full flight."""

    def __init__(self, flight_number: str) -> None:
        super().__init__(f"Flight '{flight_number}' is fully booked")


class FlightCancelledError(StateError):
    """Raised when operating on a cancelled flight."""

    def __init__(self, flight_number: str) -> None:
        super().__init__(f"Flight '{flight_number}' is cancelled")


class InvalidTransitionError(StateError):
    """Raised for invalid status transitions."""

    def __init__(self, entity: str, from_status: str, to_status: str) -> None:
        super().__init__(
            f"Cannot transition {entity} from '{from_status}' to '{to_status}'"
        )


class AirplaneUnavailableError(StateError):
    """Raised when an airplane is not available for an operation."""

    def __init__(self, registration: str, reason: str = "") -> None:
        msg = f"Airplane '{registration}' is not available"
        if reason:
            msg += f": {reason}"
        super().__init__(msg)


class BookingInactiveError(StateError):
    """Raised when operating on an inactive booking."""

    def __init__(self, booking_id: str) -> None:
        super().__init__(f"Booking '{booking_id}' is already inactive")


class NoSeatsToCancel(StateError):
    """Raised when there are no bookings to cancel."""

    def __init__(self, flight_number: str) -> None:
        super().__init__(f"No bookings to cancel on flight '{flight_number}'")
