"""Main application routes for AeroX."""

from __future__ import annotations

import uuid
from datetime import datetime

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from aerox.web.database import ActivityLog, Airplane, Booking, Flight, User, db

main_bp = Blueprint("main", __name__)


# ── Helpers ──────────────────────────────────────────────────────────────


def _log(action: str, entity_type: str, entity_id: str | None, details: str) -> None:
    uid = current_user.id if current_user.is_authenticated else None
    log = ActivityLog(
        user_id=uid, action=action, entity_type=entity_type,
        entity_id=entity_id, details=details,
    )
    db.session.add(log)


def _admin_required(f):
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != "admin":
            abort(403)
        return f(*args, **kwargs)
    return decorated


def _gen_ref() -> str:
    return f"AX-{uuid.uuid4().hex[:8].upper()}"


# ── Public pages ─────────────────────────────────────────────────────────


@main_bp.route("/")
def index():
    flights = Flight.query.filter(
        Flight.status.in_(["scheduled", "delayed"]),
        Flight.departure_time > datetime.utcnow(),
    ).order_by(Flight.departure_time).limit(10).all()
    return render_template("index.html", flights=flights)


@main_bp.route("/flights")
def flights_list():
    origin = request.args.get("origin", "").upper().strip()
    destination = request.args.get("destination", "").upper().strip()
    date_str = request.args.get("date", "")

    query = Flight.query.filter(Flight.status.in_(["scheduled", "delayed"]))
    if origin:
        query = query.filter(Flight.origin == origin)
    if destination:
        query = query.filter(Flight.destination == destination)
    if date_str:
        try:
            search_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            query = query.filter(db.func.date(Flight.departure_time) == search_date)
        except ValueError:
            flash("Invalid date format. Use YYYY-MM-DD.", "error")

    flights = query.order_by(Flight.departure_time).all()
    return render_template("flights.html", flights=flights,
                           origin=origin, destination=destination, date=date_str)


@main_bp.route("/flights/<int:flight_id>")
def flight_detail(flight_id: int):
    flight = Flight.query.get_or_404(flight_id)
    return render_template("flight_detail.html", flight=flight)


# ── Booking ──────────────────────────────────────────────────────────────


@main_bp.route("/book/<int:flight_id>", methods=["GET", "POST"])
@login_required
def book_flight(flight_id: int):
    flight = Flight.query.get_or_404(flight_id)

    if flight.status == "cancelled":
        flash("This flight has been cancelled.", "error")
        return redirect(url_for("main.flight_detail", flight_id=flight_id))

    if flight.is_full:
        flash("This flight is fully booked.", "error")
        return redirect(url_for("main.flight_detail", flight_id=flight_id))

    if request.method == "POST":
        seat_class = request.form.get("seat_class", "economy")
        multiplier = {"economy": 1.0, "business": 2.5, "first": 5.0}.get(seat_class, 1.0)
        total_price = round(flight.base_price * multiplier, 2)

        booking = Booking(
            booking_ref=_gen_ref(),
            user_id=current_user.id,
            flight_id=flight.id,
            seat_class=seat_class,
            total_price=total_price,
        )
        flight.booked_seats += 1
        db.session.add(booking)
        _log("book", "booking", booking.booking_ref,
             f"Booked flight {flight.flight_number} ({seat_class})")
        db.session.commit()
        flash(f"Booking confirmed! Ref: {booking.booking_ref}", "success")
        return redirect(url_for("main.booking_detail", booking_id=booking.id))

    return render_template("book.html", flight=flight)


@main_bp.route("/bookings")
@login_required
def my_bookings():
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(
        Booking.created_at.desc()
    ).all()
    return render_template("bookings.html", bookings=bookings)


@main_bp.route("/bookings/<int:booking_id>")
@login_required
def booking_detail(booking_id: int):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id and current_user.role != "admin":
        abort(403)
    return render_template("booking_detail.html", booking=booking)


@main_bp.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id: int):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id and current_user.role != "admin":
        abort(403)

    if booking.status != "confirmed":
        flash("Only confirmed bookings can be cancelled.", "error")
        return redirect(url_for("main.booking_detail", booking_id=booking_id))

    booking.status = "cancelled"
    flight = Flight.query.get(booking.flight_id)
    if flight and flight.booked_seats > 0:
        flight.booked_seats -= 1
    _log("cancel", "booking", booking.booking_ref,
         f"Cancelled booking for flight {flight.flight_number if flight else '?'}")
    db.session.commit()
    flash(f"Booking {booking.booking_ref} cancelled. Refund: ${booking.total_price:.2f}", "success")
    return redirect(url_for("main.my_bookings"))


@main_bp.route("/bookings/<int:booking_id>/checkin", methods=["POST"])
@login_required
def check_in(booking_id: int):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id and current_user.role != "admin":
        abort(403)

    if booking.status != "confirmed":
        flash("Only confirmed bookings can check in.", "error")
        return redirect(url_for("main.booking_detail", booking_id=booking_id))

    seat = request.form.get("seat_number", "")
    if not seat:
        flash("Seat number is required.", "error")
        return redirect(url_for("main.booking_detail", booking_id=booking_id))

    booking.checked_in = True
    booking.seat_number = seat
    booking.status = "checked_in"
    _log("checkin", "booking", booking.booking_ref, f"Checked in seat {seat}")
    db.session.commit()
    flash(f"Checked in to seat {seat}!", "success")
    return redirect(url_for("main.booking_detail", booking_id=booking_id))


# ── Dashboard (logged in) ───────────────────────────────────────────────


@main_bp.route("/dashboard")
@login_required
def dashboard():
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(
        Booking.created_at.desc()
    ).limit(5).all()
    upcoming = Flight.query.join(Booking).filter(
        Booking.user_id == current_user.id,
        Booking.status.in_(["confirmed", "checked_in"]),
        Flight.departure_time > datetime.utcnow(),
    ).order_by(Flight.departure_time).limit(5).all()
    return render_template("dashboard.html", bookings=bookings, upcoming=upcoming)


# ── Admin pages ──────────────────────────────────────────────────────────


@main_bp.route("/admin")
@login_required
@_admin_required
def admin_panel():
    stats = {
        "airplanes": Airplane.query.count(),
        "flights": Flight.query.count(),
        "bookings": Booking.query.count(),
        "users": User.query.count(),
        "active_flights": Flight.query.filter(
            Flight.status.in_(["scheduled", "delayed", "boarding"])
        ).count(),
        "revenue": db.session.query(
            db.func.coalesce(db.func.sum(Booking.total_price), 0)
        ).filter(Booking.status != "cancelled").scalar(),
    }
    recent_activity = ActivityLog.query.order_by(
        ActivityLog.timestamp.desc()
    ).limit(20).all()
    return render_template("admin/panel.html", stats=stats, activity=recent_activity)


@main_bp.route("/admin/airplanes")
@login_required
@_admin_required
def admin_airplanes():
    airplanes = Airplane.query.all()
    return render_template("admin/airplanes.html", airplanes=airplanes)


@main_bp.route("/admin/airplanes/add", methods=["GET", "POST"])
@login_required
@_admin_required
def admin_add_airplane():
    if request.method == "POST":
        try:
            airplane = Airplane(
                registration=request.form["registration"].strip().upper(),
                model=request.form["model"].strip(),
                manufacturer=request.form["manufacturer"].strip(),
                capacity=int(request.form["capacity"]),
                range_km=float(request.form["range_km"]),
                year_manufactured=int(request.form.get("year", 0)) or None,
            )
            db.session.add(airplane)
            _log("create", "airplane", airplane.registration,
                 f"Registered {airplane.manufacturer} {airplane.model}")
            db.session.commit()
            flash(f"Airplane {airplane.registration} registered!", "success")
            return redirect(url_for("main.admin_airplanes"))
        except (ValueError, KeyError) as exc:
            flash(f"Invalid input: {exc}", "error")
        except Exception as exc:
            db.session.rollback()
            flash(f"Error: {exc}", "error")

    return render_template("admin/airplane_form.html")


@main_bp.route("/admin/flights")
@login_required
@_admin_required
def admin_flights():
    flights = Flight.query.order_by(Flight.departure_time.desc()).all()
    return render_template("admin/flights.html", flights=flights)


@main_bp.route("/admin/flights/add", methods=["GET", "POST"])
@login_required
@_admin_required
def admin_add_flight():
    airplanes = Airplane.query.filter_by(status="active").all()

    if request.method == "POST":
        try:
            dep = datetime.strptime(request.form["departure_time"], "%Y-%m-%dT%H:%M")
            arr = datetime.strptime(request.form["arrival_time"], "%Y-%m-%dT%H:%M")
            if arr <= dep:
                raise ValueError("Arrival must be after departure")

            airplane = Airplane.query.get(int(request.form["airplane_id"]))
            if not airplane:
                raise ValueError("Airplane not found")

            flight = Flight(
                flight_number=request.form["flight_number"].strip().upper(),
                origin=request.form["origin"].strip().upper(),
                destination=request.form["destination"].strip().upper(),
                departure_time=dep,
                arrival_time=arr,
                airplane_id=airplane.id,
                capacity=airplane.capacity,
                base_price=float(request.form.get("base_price", 100)),
            )
            db.session.add(flight)
            _log("create", "flight", flight.flight_number,
                 f"{flight.origin} → {flight.destination}")
            db.session.commit()
            flash(f"Flight {flight.flight_number} scheduled!", "success")
            return redirect(url_for("main.admin_flights"))
        except (ValueError, KeyError) as exc:
            flash(f"Invalid input: {exc}", "error")
        except Exception as exc:
            db.session.rollback()
            flash(f"Error: {exc}", "error")

    return render_template("admin/flight_form.html", airplanes=airplanes)


@main_bp.route("/admin/flights/<int:flight_id>/cancel", methods=["POST"])
@login_required
@_admin_required
def admin_cancel_flight(flight_id: int):
    flight = Flight.query.get_or_404(flight_id)
    flight.status = "cancelled"
    _log("cancel", "flight", flight.flight_number, "Flight cancelled by admin")
    db.session.commit()
    flash(f"Flight {flight.flight_number} cancelled.", "success")
    return redirect(url_for("main.admin_flights"))


@main_bp.route("/admin/activity")
@login_required
@_admin_required
def admin_activity():
    page = request.args.get("page", 1, type=int)
    logs = ActivityLog.query.order_by(
        ActivityLog.timestamp.desc()
    ).paginate(page=page, per_page=50, error_out=False)
    return render_template("admin/activity.html", logs=logs)


# ── API endpoints ────────────────────────────────────────────────────────


@main_bp.route("/api/flights")
def api_flights():
    flights = Flight.query.filter(
        Flight.status.in_(["scheduled", "delayed"]),
        Flight.departure_time > datetime.utcnow(),
    ).order_by(Flight.departure_time).all()
    return jsonify([f.to_dict() for f in flights])


@main_bp.route("/api/flights/<int:flight_id>")
def api_flight_detail(flight_id: int):
    flight = Flight.query.get_or_404(flight_id)
    return jsonify(flight.to_dict())


@main_bp.route("/api/bookings")
@login_required
def api_bookings():
    bookings = Booking.query.filter_by(user_id=current_user.id).all()
    return jsonify([b.to_dict() for b in bookings])


@main_bp.route("/api/stats")
@login_required
@_admin_required
def api_stats():
    return jsonify({
        "airplanes": Airplane.query.count(),
        "flights": Flight.query.count(),
        "bookings": Booking.query.count(),
        "users": User.query.count(),
        "revenue": db.session.query(
            db.func.coalesce(db.func.sum(Booking.total_price), 0)
        ).filter(Booking.status != "cancelled").scalar(),
    })
