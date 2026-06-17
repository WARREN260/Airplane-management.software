"""SQLAlchemy database models for AeroX."""

from __future__ import annotations

from datetime import datetime

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# ── User / Auth ──────────────────────────────────────────────────────────


class User(UserMixin, db.Model):  # type: ignore[name-defined]
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    google_id = db.Column(db.String(256), unique=True, nullable=True)
    email = db.Column(db.String(256), unique=True, nullable=False)
    name = db.Column(db.String(256), nullable=False)
    picture = db.Column(db.String(512), nullable=True)
    role = db.Column(db.String(50), default="passenger", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship("Booking", backref="user", lazy=True)
    activities = db.relationship("ActivityLog", backref="user", lazy=True)


# ── Airplane ─────────────────────────────────────────────────────────────


class Airplane(db.Model):  # type: ignore[name-defined]
    __tablename__ = "airplanes"

    id = db.Column(db.Integer, primary_key=True)
    registration = db.Column(db.String(20), unique=True, nullable=False)
    model = db.Column(db.String(100), nullable=False)
    manufacturer = db.Column(db.String(100), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    range_km = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="active", nullable=False)
    year_manufactured = db.Column(db.Integer, nullable=True)
    flight_hours = db.Column(db.Float, default=0.0)
    maintenance_hours = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    flights = db.relationship("Flight", backref="airplane", lazy=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "registration": self.registration,
            "model": self.model,
            "manufacturer": self.manufacturer,
            "capacity": self.capacity,
            "range_km": self.range_km,
            "status": self.status,
            "year_manufactured": self.year_manufactured,
            "flight_hours": self.flight_hours,
            "maintenance_hours": self.maintenance_hours,
        }


# ── Flight ───────────────────────────────────────────────────────────────


class Flight(db.Model):  # type: ignore[name-defined]
    __tablename__ = "flights"

    id = db.Column(db.Integer, primary_key=True)
    flight_number = db.Column(db.String(10), unique=True, nullable=False)
    origin = db.Column(db.String(10), nullable=False)
    destination = db.Column(db.String(10), nullable=False)
    departure_time = db.Column(db.DateTime, nullable=False)
    arrival_time = db.Column(db.DateTime, nullable=False)
    airplane_id = db.Column(db.Integer, db.ForeignKey("airplanes.id"), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    booked_seats = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default="scheduled", nullable=False)
    gate = db.Column(db.String(10), nullable=True)
    delay_minutes = db.Column(db.Integer, default=0)
    base_price = db.Column(db.Float, default=100.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship("Booking", backref="flight", lazy=True)

    @property
    def available_seats(self) -> int:
        return self.capacity - self.booked_seats

    @property
    def is_full(self) -> bool:
        return self.booked_seats >= self.capacity

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "flight_number": self.flight_number,
            "origin": self.origin,
            "destination": self.destination,
            "departure_time": self.departure_time.isoformat(),
            "arrival_time": self.arrival_time.isoformat(),
            "airplane_registration": self.airplane.registration if self.airplane else None,
            "capacity": self.capacity,
            "booked_seats": self.booked_seats,
            "available_seats": self.available_seats,
            "status": self.status,
            "gate": self.gate,
            "delay_minutes": self.delay_minutes,
            "base_price": self.base_price,
        }


# ── Booking ──────────────────────────────────────────────────────────────


class Booking(db.Model):  # type: ignore[name-defined]
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    booking_ref = db.Column(db.String(20), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    flight_id = db.Column(db.Integer, db.ForeignKey("flights.id"), nullable=False)
    seat_class = db.Column(db.String(20), default="economy", nullable=False)
    seat_number = db.Column(db.String(10), nullable=True)
    status = db.Column(db.String(20), default="confirmed", nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    checked_in = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "booking_ref": self.booking_ref,
            "user_id": self.user_id,
            "flight_number": self.flight.flight_number if self.flight else None,
            "seat_class": self.seat_class,
            "seat_number": self.seat_number,
            "status": self.status,
            "total_price": self.total_price,
            "checked_in": self.checked_in,
            "created_at": self.created_at.isoformat(),
        }


# ── Activity Log ─────────────────────────────────────────────────────────


class ActivityLog(db.Model):  # type: ignore[name-defined]
    __tablename__ = "activity_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    entity_type = db.Column(db.String(50), nullable=False)
    entity_id = db.Column(db.String(50), nullable=True)
    details = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": self.user.name if self.user else "System",
            "action": self.action,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "details": self.details,
            "timestamp": self.timestamp.isoformat(),
        }
