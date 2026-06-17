"""Tests for the AeroX web application."""

from __future__ import annotations

import pytest

from aerox.app import create_app
from aerox.web.config import Config
from aerox.web.database import Airplane, Booking, Flight, User, db


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test-secret"
    GOOGLE_CLIENT_ID = ""
    GOOGLE_CLIENT_SECRET = ""


@pytest.fixture
def app():
    application = create_app(TestConfig)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def demo_user(app):
    user = User(email="test@aerox.local", name="Test User", role="admin")
    db.session.add(user)
    db.session.commit()
    return user


def _login(client, user_id: int):
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user_id)


# ── Public Routes ────────────────────────────────────────────────────────


class TestPublicRoutes:
    def test_index(self, client) -> None:
        resp = client.get("/")
        assert resp.status_code == 200
        assert b"AeroX" in resp.data or b"AEROX" in resp.data

    def test_flights_list(self, client) -> None:
        resp = client.get("/flights")
        assert resp.status_code == 200

    def test_flights_search(self, client) -> None:
        resp = client.get("/flights?origin=JFK&destination=LAX&date=2026-12-01")
        assert resp.status_code == 200

    def test_flights_bad_date(self, client) -> None:
        resp = client.get("/flights?date=invalid")
        assert resp.status_code == 200

    def test_404(self, client) -> None:
        resp = client.get("/nonexistent")
        assert resp.status_code == 404


# ── Auth Routes ──────────────────────────────────────────────────────────


class TestAuth:
    def test_login_redirects_to_demo(self, client) -> None:
        resp = client.get("/auth/login")
        assert resp.status_code == 302
        assert "demo" in resp.headers["Location"]

    def test_demo_login(self, client) -> None:
        resp = client.get("/auth/login/demo", follow_redirects=True)
        assert resp.status_code == 200
        assert b"Demo User" in resp.data or b"dashboard" in resp.data.lower()

    def test_logout(self, client, demo_user) -> None:
        _login(client, demo_user.id)
        resp = client.get("/auth/logout", follow_redirects=True)
        assert resp.status_code == 200


# ── Dashboard ────────────────────────────────────────────────────────────


class TestDashboard:
    def test_dashboard_requires_login(self, client) -> None:
        resp = client.get("/dashboard")
        assert resp.status_code == 302

    def test_dashboard_logged_in(self, client, demo_user) -> None:
        _login(client, demo_user.id)
        resp = client.get("/dashboard")
        assert resp.status_code == 200


# ── Booking Flow ─────────────────────────────────────────────────────────


def _create_flight(app) -> Flight:
    airplane = Airplane(
        registration="N12345", model="737", manufacturer="Boeing",
        capacity=180, range_km=5000,
    )
    db.session.add(airplane)
    db.session.flush()
    from datetime import datetime
    flight = Flight(
        flight_number="AX100", origin="JFK", destination="LAX",
        departure_time=datetime(2026, 12, 1, 8, 0),
        arrival_time=datetime(2026, 12, 1, 13, 0),
        airplane_id=airplane.id, capacity=180, base_price=200.0,
    )
    db.session.add(flight)
    db.session.commit()
    return flight


class TestBookingFlow:
    def test_book_page_requires_login(self, client, app) -> None:
        flight = _create_flight(app)
        resp = client.get(f"/book/{flight.id}")
        assert resp.status_code == 302

    def test_book_flight_get(self, client, app, demo_user) -> None:
        flight = _create_flight(app)
        _login(client, demo_user.id)
        resp = client.get(f"/book/{flight.id}")
        assert resp.status_code == 200
        assert b"AX100" in resp.data

    def test_book_flight_post(self, client, app, demo_user) -> None:
        flight = _create_flight(app)
        _login(client, demo_user.id)
        resp = client.post(f"/book/{flight.id}", data={
            "seat_class": "economy",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"AX-" in resp.data
        assert Booking.query.count() == 1

    def test_book_business_class(self, client, app, demo_user) -> None:
        flight = _create_flight(app)
        _login(client, demo_user.id)
        resp = client.post(f"/book/{flight.id}", data={
            "seat_class": "business",
        }, follow_redirects=True)
        assert resp.status_code == 200
        booking = Booking.query.first()
        assert booking.total_price == 500.0  # 200 * 2.5

    def test_view_booking(self, client, app, demo_user) -> None:
        flight = _create_flight(app)
        _login(client, demo_user.id)
        client.post(f"/book/{flight.id}", data={"seat_class": "economy"})
        booking = Booking.query.first()
        resp = client.get(f"/bookings/{booking.id}")
        assert resp.status_code == 200

    def test_cancel_booking(self, client, app, demo_user) -> None:
        flight = _create_flight(app)
        _login(client, demo_user.id)
        client.post(f"/book/{flight.id}", data={"seat_class": "economy"})
        booking = Booking.query.first()
        resp = client.post(f"/bookings/{booking.id}/cancel", follow_redirects=True)
        assert resp.status_code == 200
        assert Booking.query.first().status == "cancelled"

    def test_check_in(self, client, app, demo_user) -> None:
        flight = _create_flight(app)
        _login(client, demo_user.id)
        client.post(f"/book/{flight.id}", data={"seat_class": "economy"})
        booking = Booking.query.first()
        resp = client.post(f"/bookings/{booking.id}/checkin", data={
            "seat_number": "12A",
        }, follow_redirects=True)
        assert resp.status_code == 200
        updated = Booking.query.first()
        assert updated.checked_in is True
        assert updated.seat_number == "12A"

    def test_check_in_no_seat(self, client, app, demo_user) -> None:
        flight = _create_flight(app)
        _login(client, demo_user.id)
        client.post(f"/book/{flight.id}", data={"seat_class": "economy"})
        booking = Booking.query.first()
        resp = client.post(f"/bookings/{booking.id}/checkin", data={
            "seat_number": "",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert Booking.query.first().checked_in is False

    def test_my_bookings(self, client, app, demo_user) -> None:
        _login(client, demo_user.id)
        resp = client.get("/bookings")
        assert resp.status_code == 200


# ── Admin ────────────────────────────────────────────────────────────────


class TestAdmin:
    def test_admin_requires_login(self, client) -> None:
        resp = client.get("/admin")
        assert resp.status_code == 302

    def test_admin_panel(self, client, demo_user) -> None:
        _login(client, demo_user.id)
        resp = client.get("/admin")
        assert resp.status_code == 200

    def test_admin_non_admin_forbidden(self, client, app) -> None:
        user = User(email="pax@aerox.local", name="Passenger", role="passenger")
        db.session.add(user)
        db.session.commit()
        _login(client, user.id)
        resp = client.get("/admin")
        assert resp.status_code == 403

    def test_add_airplane(self, client, demo_user) -> None:
        _login(client, demo_user.id)
        resp = client.post("/admin/airplanes/add", data={
            "registration": "N99999",
            "model": "A320",
            "manufacturer": "Airbus",
            "capacity": "180",
            "range_km": "6000",
            "year": "2022",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert Airplane.query.count() == 1

    def test_add_flight(self, client, app, demo_user) -> None:
        airplane = Airplane(
            registration="N12345", model="737", manufacturer="Boeing",
            capacity=180, range_km=5000,
        )
        db.session.add(airplane)
        db.session.commit()
        _login(client, demo_user.id)
        resp = client.post("/admin/flights/add", data={
            "flight_number": "AX200",
            "origin": "SFO",
            "destination": "ORD",
            "airplane_id": str(airplane.id),
            "departure_time": "2026-12-02T10:00",
            "arrival_time": "2026-12-02T14:00",
            "base_price": "150",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert Flight.query.count() == 1

    def test_add_flight_bad_date(self, client, app, demo_user) -> None:
        airplane = Airplane(
            registration="N12345", model="737", manufacturer="Boeing",
            capacity=180, range_km=5000,
        )
        db.session.add(airplane)
        db.session.commit()
        _login(client, demo_user.id)
        resp = client.post("/admin/flights/add", data={
            "flight_number": "AX200",
            "origin": "SFO",
            "destination": "ORD",
            "airplane_id": str(airplane.id),
            "departure_time": "2026-12-02T14:00",
            "arrival_time": "2026-12-02T10:00",
            "base_price": "150",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert Flight.query.count() == 0  # rejected

    def test_cancel_flight(self, client, app, demo_user) -> None:
        flight = _create_flight(app)
        _login(client, demo_user.id)
        resp = client.post(f"/admin/flights/{flight.id}/cancel", follow_redirects=True)
        assert resp.status_code == 200
        assert Flight.query.first().status == "cancelled"

    def test_admin_activity(self, client, demo_user) -> None:
        _login(client, demo_user.id)
        resp = client.get("/admin/activity")
        assert resp.status_code == 200

    def test_admin_airplanes_list(self, client, demo_user) -> None:
        _login(client, demo_user.id)
        resp = client.get("/admin/airplanes")
        assert resp.status_code == 200

    def test_admin_flights_list(self, client, demo_user) -> None:
        _login(client, demo_user.id)
        resp = client.get("/admin/flights")
        assert resp.status_code == 200


# ── API ──────────────────────────────────────────────────────────────────


class TestAPI:
    def test_api_flights(self, client) -> None:
        resp = client.get("/api/flights")
        assert resp.status_code == 200
        assert resp.json == []

    def test_api_flight_detail(self, client, app) -> None:
        flight = _create_flight(app)
        resp = client.get(f"/api/flights/{flight.id}")
        assert resp.status_code == 200
        assert resp.json["flight_number"] == "AX100"

    def test_api_flight_not_found(self, client) -> None:
        resp = client.get("/api/flights/999")
        assert resp.status_code == 404

    def test_api_bookings_requires_login(self, client) -> None:
        resp = client.get("/api/bookings")
        assert resp.status_code == 302

    def test_api_bookings(self, client, demo_user) -> None:
        _login(client, demo_user.id)
        resp = client.get("/api/bookings")
        assert resp.status_code == 200
        assert resp.json == []

    def test_api_stats(self, client, demo_user) -> None:
        _login(client, demo_user.id)
        resp = client.get("/api/stats")
        assert resp.status_code == 200
        assert "airplanes" in resp.json


# ── Database Models ──────────────────────────────────────────────────────


class TestModels:
    def test_airplane_to_dict(self, app) -> None:
        a = Airplane(
            registration="N123", model="737", manufacturer="Boeing",
            capacity=180, range_km=5000,
        )
        db.session.add(a)
        db.session.commit()
        d = a.to_dict()
        assert d["registration"] == "N123"
        assert d["capacity"] == 180

    def test_flight_properties(self, app) -> None:
        flight = _create_flight(app)
        assert flight.available_seats == 180
        assert flight.is_full is False

    def test_booking_to_dict(self, app, demo_user) -> None:
        flight = _create_flight(app)
        b = Booking(
            booking_ref="AX-TEST01", user_id=demo_user.id,
            flight_id=flight.id, total_price=200.0,
        )
        db.session.add(b)
        db.session.commit()
        d = b.to_dict()
        assert d["booking_ref"] == "AX-TEST01"
        assert d["flight_number"] == "AX100"


# ── Error Handlers ───────────────────────────────────────────────────────


class TestErrors:
    def test_404_html(self, client) -> None:
        resp = client.get("/nonexistent")
        assert resp.status_code == 404
        assert b"404" in resp.data

    def test_404_json(self, client) -> None:
        resp = client.get("/nonexistent", headers={"Accept": "application/json"})
        assert resp.status_code == 404
        assert resp.json["error"] == "Not found"

    def test_403_html(self, client, app) -> None:
        user = User(email="pax@aerox.local", name="Pax", role="passenger")
        db.session.add(user)
        db.session.commit()
        _login(client, user.id)
        resp = client.get("/admin")
        assert resp.status_code == 403
