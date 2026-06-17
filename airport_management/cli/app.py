"""Main CLI application for the Airport Management System."""

from __future__ import annotations

import uuid
from datetime import datetime

from airport_management.cli.ui_helpers import (
    clear_screen,
    confirm,
    print_divider,
    print_error,
    print_field,
    print_header,
    print_info,
    print_menu,
    print_subheader,
    print_success,
    print_table,
    print_warning,
    prompt,
    prompt_choice,
    prompt_float,
    prompt_int,
)
from airport_management.exceptions import AirportManagementError
from airport_management.models.airplane import Airplane, AirplaneStatus
from airport_management.models.booking import SeatClass
from airport_management.models.flight import Flight
from airport_management.models.passenger import Passenger
from airport_management.services.booking_service import BookingService
from airport_management.services.flight_service import FlightService
from airport_management.utils.formatters import format_duration, format_price


class AirportApp:
    """Interactive terminal application."""

    def __init__(self) -> None:
        self.flight_service = FlightService()
        self.booking_service = BookingService()
        self._running = True

    # ── Main loop ────────────────────────────────────────────────────────

    def run(self) -> None:
        clear_screen()
        print_header("AIRPORT MANAGEMENT SYSTEM")
        print_info("Welcome! Type a menu number to get started.\n")

        while self._running:
            self._main_menu()

    def _main_menu(self) -> None:
        print_menu(
            "MAIN MENU",
            [
                ("1", "Airplane Management"),
                ("2", "Flight Management"),
                ("3", "Passenger Management"),
                ("4", "Booking Management"),
                ("5", "Reports & Statistics"),
                ("0", "Exit"),
            ],
        )
        choice = prompt("Select option")
        handlers = {
            "1": self._airplane_menu,
            "2": self._flight_menu,
            "3": self._passenger_menu,
            "4": self._booking_menu,
            "5": self._reports_menu,
            "0": self._exit,
        }
        handler = handlers.get(choice)
        if handler:
            handler()
        else:
            print_error("Invalid option. Please try again.")

    def _exit(self) -> None:
        if confirm("Are you sure you want to exit?"):
            print_success("Goodbye!")
            self._running = False

    # ── Airplane Management ──────────────────────────────────────────────

    def _airplane_menu(self) -> None:
        print_menu(
            "AIRPLANE MANAGEMENT",
            [
                ("1", "Register New Airplane"),
                ("2", "View All Airplanes"),
                ("3", "View Airplane Details"),
                ("4", "Change Airplane Status"),
                ("5", "Log Flight Hours"),
                ("6", "Log Maintenance Hours"),
                ("0", "Back to Main Menu"),
            ],
        )
        choice = prompt("Select option")
        handlers = {
            "1": self._register_airplane,
            "2": self._list_airplanes,
            "3": self._view_airplane,
            "4": self._change_airplane_status,
            "5": self._log_flight_hours,
            "6": self._log_maintenance_hours,
            "0": lambda: None,
        }
        handler = handlers.get(choice)
        if handler:
            handler()
        else:
            print_error("Invalid option.")

    def _register_airplane(self) -> None:
        print_subheader("Register New Airplane")
        registration = prompt("Registration (e.g. N12345)")
        model = prompt("Model (e.g. 737-800)")
        manufacturer = prompt("Manufacturer (e.g. Boeing)")
        capacity = prompt_int("Passenger capacity")
        range_km = prompt_float("Range in km")
        year = prompt_int("Year manufactured (optional)")

        if not all([registration, model, manufacturer, capacity, range_km]):
            print_error("All required fields must be filled.")
            return

        try:
            airplane = Airplane(
                registration=registration,
                model=model,
                manufacturer=manufacturer,
                capacity=capacity,  # type: ignore[arg-type]
                range_km=range_km,  # type: ignore[arg-type]
                year_manufactured=year,
            )
            self.flight_service.register_airplane(airplane)
            print_success(f"Airplane {registration} registered successfully!")
        except AirportManagementError as e:
            print_error(e.message)

    def _list_airplanes(self) -> None:
        print_subheader("All Registered Airplanes")
        planes = self.flight_service._airplanes
        if not planes:
            print_info("No airplanes registered yet.")
            return
        rows = []
        for p in planes.values():
            maint = "\u26a0 Yes" if p.needs_maintenance() else "No"
            rows.append([
                p.registration,
                p.model,
                p.manufacturer,
                str(p.capacity),
                p.status.value.upper(),
                f"{p.flight_hours:.0f}h",
                maint,
            ])
        print_table(
            ["Reg", "Model", "Mfr", "Cap", "Status", "Flt Hrs", "Maint?"],
            rows,
        )

    def _view_airplane(self) -> None:
        print_subheader("Airplane Details")
        reg = prompt("Registration")
        try:
            p = self.flight_service.get_airplane(reg)
        except AirportManagementError as e:
            print_error(e.message)
            return
        print_field("Registration", p.registration)
        print_field("Model", f"{p.manufacturer} {p.model}")
        print_field("Capacity", str(p.capacity))
        print_field("Range", f"{p.range_km:,.0f} km")
        print_field("Status", p.status.value.upper())
        print_field("Flight hours", f"{p.flight_hours:.1f}")
        print_field("Maintenance hours", f"{p.maintenance_hours:.1f}")
        print_field("Year manufactured", str(p.year_manufactured or "N/A"))
        print_field("Assigned flights", ", ".join(p.assigned_flights) or "None")
        if p.needs_maintenance():
            print_warning("This airplane needs maintenance!")

    def _change_airplane_status(self) -> None:
        print_subheader("Change Airplane Status")
        reg = prompt("Registration")
        status_str = prompt_choice(
            "New status", ["active", "maintenance", "grounded", "retired"]
        )
        if not status_str:
            return
        status_map = {s.value: s for s in AirplaneStatus}
        new_status = status_map.get(status_str)
        if not new_status:
            print_error("Invalid status.")
            return
        try:
            airplane = self.flight_service.get_airplane(reg)
            if new_status == AirplaneStatus.GROUNDED:
                affected = self.flight_service.ground_airplane(reg)
                if affected:
                    print_warning(f"Cancelled {len(affected)} flight(s): {', '.join(affected)}")
            else:
                airplane.set_status(new_status)
            print_success(f"Airplane {reg} status changed to {new_status.value.upper()}.")
        except AirportManagementError as e:
            print_error(e.message)

    def _log_flight_hours(self) -> None:
        print_subheader("Log Flight Hours")
        reg = prompt("Registration")
        hours = prompt_float("Hours to add")
        if hours is None:
            return
        try:
            airplane = self.flight_service.get_airplane(reg)
            airplane.add_flight_hours(hours)
            print_success(f"Added {hours:.1f} flight hours. Total: {airplane.flight_hours:.1f}h")
            if airplane.needs_maintenance():
                print_warning("This airplane now needs maintenance!")
        except AirportManagementError as e:
            print_error(e.message)

    def _log_maintenance_hours(self) -> None:
        print_subheader("Log Maintenance Hours")
        reg = prompt("Registration")
        hours = prompt_float("Hours to add")
        if hours is None:
            return
        try:
            airplane = self.flight_service.get_airplane(reg)
            airplane.add_maintenance_hours(hours)
            print_success(
                f"Added {hours:.1f} maintenance hours. "
                f"Total: {airplane.maintenance_hours:.1f}h"
            )
        except AirportManagementError as e:
            print_error(e.message)

    # ── Flight Management ────────────────────────────────────────────────

    def _flight_menu(self) -> None:
        print_menu(
            "FLIGHT MANAGEMENT",
            [
                ("1", "Schedule New Flight"),
                ("2", "View All Flights"),
                ("3", "View Flight Details"),
                ("4", "Cancel a Flight"),
                ("5", "Delay a Flight"),
                ("6", "Search Flights"),
                ("0", "Back to Main Menu"),
            ],
        )
        choice = prompt("Select option")
        handlers = {
            "1": self._schedule_flight,
            "2": self._list_flights,
            "3": self._view_flight,
            "4": self._cancel_flight,
            "5": self._delay_flight,
            "6": self._search_flights,
            "0": lambda: None,
        }
        handler = handlers.get(choice)
        if handler:
            handler()
        else:
            print_error("Invalid option.")

    def _schedule_flight(self) -> None:
        print_subheader("Schedule New Flight")
        flight_num = prompt("Flight number (e.g. AA100)")
        origin = prompt("Origin airport code (e.g. JFK)")
        destination = prompt("Destination airport code (e.g. LAX)")
        reg = prompt("Airplane registration")
        capacity = prompt_int("Capacity (seats)")

        dep_str = prompt("Departure (YYYY-MM-DD HH:MM)")
        arr_str = prompt("Arrival   (YYYY-MM-DD HH:MM)")

        if not all([flight_num, origin, destination, reg, capacity, dep_str, arr_str]):
            print_error("All fields are required.")
            return

        try:
            dep = datetime.strptime(dep_str, "%Y-%m-%d %H:%M")
            arr = datetime.strptime(arr_str, "%Y-%m-%d %H:%M")
        except ValueError:
            print_error("Invalid date format. Use YYYY-MM-DD HH:MM")
            return

        try:
            flight = Flight(
                flight_number=flight_num,
                origin=origin.upper(),
                destination=destination.upper(),
                departure_time=dep,
                arrival_time=arr,
                airplane_registration=reg,
                capacity=capacity,  # type: ignore[arg-type]
            )
            self.flight_service.schedule_flight(flight)
            self.booking_service.register_flight(flight)
            duration = format_duration(flight.duration)
            print_success(
                f"Flight {flight_num} scheduled: "
                f"{origin.upper()} \u2192 {destination.upper()} ({duration})"
            )
        except AirportManagementError as e:
            print_error(e.message)

    def _list_flights(self) -> None:
        print_subheader("All Flights")
        flights = self.flight_service._flights
        if not flights:
            print_info("No flights scheduled yet.")
            return
        rows = []
        for f in flights.values():
            dep = f.effective_departure.strftime("%Y-%m-%d %H:%M")
            dur = format_duration(f.duration)
            rows.append([
                f.flight_number,
                f.origin,
                f.destination,
                dep,
                dur,
                f.status.value.upper(),
                f"{f.booked_seats}/{f.capacity}",
            ])
        print_table(
            ["Flight", "From", "To", "Departure", "Duration", "Status", "Seats"],
            rows,
        )

    def _view_flight(self) -> None:
        print_subheader("Flight Details")
        num = prompt("Flight number")
        try:
            f = self.flight_service.get_flight(num)
        except AirportManagementError as e:
            print_error(e.message)
            return
        print_field("Flight", f.flight_number)
        print_field("Route", f"{f.origin} \u2192 {f.destination}")
        print_field("Airplane", f.airplane_registration)
        print_field("Departure", f.departure_time.strftime("%Y-%m-%d %H:%M"))
        print_field("Arrival", f.arrival_time.strftime("%Y-%m-%d %H:%M"))
        print_field("Duration", format_duration(f.duration))
        print_field("Status", f.status.value.upper())
        print_field("Seats", f"{f.booked_seats}/{f.capacity} booked")
        print_field("Occupancy", f"{f.occupancy_rate:.1%}")
        if f.delay_minutes:
            print_warning(f"Delayed by {f.delay_minutes} minutes")
            print_field(
                "Effective departure",
                f.effective_departure.strftime("%Y-%m-%d %H:%M"),
            )

    def _cancel_flight(self) -> None:
        print_subheader("Cancel Flight")
        num = prompt("Flight number")
        if not confirm(f"Cancel flight {num}?"):
            return
        try:
            self.flight_service.cancel_flight(num)
            print_success(f"Flight {num} cancelled.")
        except AirportManagementError as e:
            print_error(e.message)

    def _delay_flight(self) -> None:
        print_subheader("Delay Flight")
        num = prompt("Flight number")
        minutes = prompt_int("Delay in minutes")
        if minutes is None:
            return
        try:
            self.flight_service.delay_flight(num, minutes)
            flight = self.flight_service.get_flight(num)
            print_success(
                f"Flight {num} delayed by {minutes} min. "
                f"New departure: {flight.effective_departure.strftime('%H:%M')}"
            )
        except AirportManagementError as e:
            print_error(e.message)

    def _search_flights(self) -> None:
        print_subheader("Search Flights")
        origin = prompt("Origin (blank for any)") or None
        dest = prompt("Destination (blank for any)") or None
        date_str = prompt("Date YYYY-MM-DD (blank for any)")
        date = None
        if date_str:
            try:
                date = datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                print_error("Invalid date format.")
                return

        results = self.flight_service.search_flights(
            origin=origin.upper() if origin else None,
            destination=dest.upper() if dest else None,
            date=date,
        )
        if not results:
            print_info("No flights match your criteria.")
            return
        rows = []
        for f in results:
            rows.append([
                f.flight_number,
                f.origin,
                f.destination,
                f.departure_time.strftime("%m-%d %H:%M"),
                f.status.value.upper(),
                str(f.available_seats),
            ])
        print_table(["Flight", "From", "To", "Depart", "Status", "Avail"], rows)

    # ── Passenger Management ─────────────────────────────────────────────

    def _passenger_menu(self) -> None:
        print_menu(
            "PASSENGER MANAGEMENT",
            [
                ("1", "Register New Passenger"),
                ("2", "View All Passengers"),
                ("3", "View Passenger Details"),
                ("0", "Back to Main Menu"),
            ],
        )
        choice = prompt("Select option")
        handlers = {
            "1": self._register_passenger,
            "2": self._list_passengers,
            "3": self._view_passenger,
            "0": lambda: None,
        }
        handler = handlers.get(choice)
        if handler:
            handler()
        else:
            print_error("Invalid option.")

    def _register_passenger(self) -> None:
        print_subheader("Register New Passenger")
        pid = prompt("Passenger ID (or press Enter for auto)")
        if not pid:
            pid = f"P-{uuid.uuid4().hex[:8].upper()}"
            print_info(f"Generated ID: {pid}")
        first = prompt("First name")
        last = prompt("Last name")
        email = prompt("Email address")
        passport = prompt("Passport number (optional)") or None
        phone = prompt("Phone number (optional)") or None

        if not all([first, last, email]):
            print_error("First name, last name, and email are required.")
            return

        try:
            passenger = Passenger(
                passenger_id=pid,
                first_name=first,
                last_name=last,
                email=email,
                passport_number=passport,
                phone=phone,
            )
            self.booking_service.register_passenger(passenger)
            print_success(f"Passenger {passenger.full_name} ({pid}) registered!")
        except AirportManagementError as e:
            print_error(e.message)

    def _list_passengers(self) -> None:
        print_subheader("All Passengers")
        passengers = self.booking_service._passengers
        if not passengers:
            print_info("No passengers registered yet.")
            return
        rows = []
        for p in passengers.values():
            bookings = len(self.booking_service.get_bookings_for_passenger(p.passenger_id))
            rows.append([
                p.passenger_id,
                p.full_name,
                p.email,
                "Yes" if p.has_passport else "No",
                str(bookings),
            ])
        print_table(["ID", "Name", "Email", "Passport", "Bookings"], rows)

    def _view_passenger(self) -> None:
        print_subheader("Passenger Details")
        pid = prompt("Passenger ID")
        try:
            p = self.booking_service.get_passenger(pid)
        except AirportManagementError as e:
            print_error(e.message)
            return
        print_field("ID", p.passenger_id)
        print_field("Name", p.full_name)
        print_field("Email", p.email)
        print_field("Phone", p.phone or "N/A")
        print_field("Passport", p.passport_number or "N/A")
        bookings = self.booking_service.get_bookings_for_passenger(pid)
        if bookings:
            print_subheader("Bookings")
            rows = []
            for b in bookings:
                rows.append([
                    b.booking_id,
                    b.flight_number,
                    b.seat_class.value.title(),
                    format_price(b.total_price),
                    b.status.value.upper(),
                ])
            print_table(["Booking", "Flight", "Class", "Price", "Status"], rows)
        else:
            print_info("No bookings yet.")

    # ── Booking Management ───────────────────────────────────────────────

    def _booking_menu(self) -> None:
        print_menu(
            "BOOKING MANAGEMENT",
            [
                ("1", "Create New Booking"),
                ("2", "View All Bookings"),
                ("3", "View Booking Details"),
                ("4", "Cancel Booking"),
                ("5", "Check In"),
                ("0", "Back to Main Menu"),
            ],
        )
        choice = prompt("Select option")
        handlers = {
            "1": self._create_booking,
            "2": self._list_bookings,
            "3": self._view_booking,
            "4": self._cancel_booking,
            "5": self._check_in_booking,
            "0": lambda: None,
        }
        handler = handlers.get(choice)
        if handler:
            handler()
        else:
            print_error("Invalid option.")

    def _create_booking(self) -> None:
        print_subheader("Create New Booking")
        bid = prompt("Booking ID (or press Enter for auto)")
        if not bid:
            bid = f"BK-{uuid.uuid4().hex[:8].upper()}"
            print_info(f"Generated ID: {bid}")
        pid = prompt("Passenger ID")
        fnum = prompt("Flight number")
        seat_str = prompt_choice("Seat class", ["economy", "business", "first"])
        if not seat_str:
            return
        base_price = prompt_float("Base price")

        if not all([pid, fnum, base_price is not None]):
            print_error("All fields are required.")
            return

        seat_map = {s.value: s for s in SeatClass}
        seat_class = seat_map[seat_str]

        try:
            booking = self.booking_service.create_booking(
                booking_id=bid,
                passenger_id=pid,
                flight_number=fnum,
                seat_class=seat_class,
                base_price=base_price,  # type: ignore[arg-type]
            )
            print_success(
                f"Booking {bid} created! "
                f"Total price: {format_price(booking.total_price)}"
            )
        except AirportManagementError as e:
            print_error(e.message)

    def _list_bookings(self) -> None:
        print_subheader("All Bookings")
        bookings = self.booking_service._bookings
        if not bookings:
            print_info("No bookings yet.")
            return
        rows = []
        for b in bookings.values():
            rows.append([
                b.booking_id,
                b.passenger_id,
                b.flight_number,
                b.seat_class.value.title(),
                format_price(b.total_price),
                b.status.value.upper(),
            ])
        print_table(["Booking", "Passenger", "Flight", "Class", "Price", "Status"], rows)

    def _view_booking(self) -> None:
        print_subheader("Booking Details")
        bid = prompt("Booking ID")
        try:
            b = self.booking_service.get_booking(bid)
        except AirportManagementError as e:
            print_error(e.message)
            return
        print_field("Booking ID", b.booking_id)
        print_field("Passenger", b.passenger_id)
        print_field("Flight", b.flight_number)
        print_field("Class", b.seat_class.value.title())
        print_field("Base price", format_price(b.base_price))
        print_field("Total price", format_price(b.total_price))
        print_field("Status", b.status.value.upper())
        print_field("Seat", b.seat_number or "Not assigned")
        print_field("Booked at", b.created_at.strftime("%Y-%m-%d %H:%M"))
        if b.checked_in_at:
            print_field("Checked in", b.checked_in_at.strftime("%Y-%m-%d %H:%M"))
        if b.special_requests:
            print_field("Special requests", b.special_requests)

    def _cancel_booking(self) -> None:
        print_subheader("Cancel Booking")
        bid = prompt("Booking ID")
        if not confirm(f"Cancel booking {bid}?"):
            return
        try:
            refund = self.booking_service.cancel_booking(bid)
            print_success(f"Booking {bid} cancelled. Refund: {format_price(refund)}")
        except AirportManagementError as e:
            print_error(e.message)

    def _check_in_booking(self) -> None:
        print_subheader("Check In")
        bid = prompt("Booking ID")
        seat = prompt("Seat number (e.g. 12A)")
        if not seat:
            print_error("Seat number is required.")
            return
        try:
            self.booking_service.check_in(bid, seat)
            print_success(f"Booking {bid} checked in to seat {seat}.")
        except AirportManagementError as e:
            print_error(e.message)

    # ── Reports ──────────────────────────────────────────────────────────

    def _reports_menu(self) -> None:
        print_menu(
            "REPORTS & STATISTICS",
            [
                ("1", "System Overview"),
                ("2", "Revenue Report"),
                ("3", "Flight Occupancy Report"),
                ("4", "Airplane Maintenance Report"),
                ("0", "Back to Main Menu"),
            ],
        )
        choice = prompt("Select option")
        handlers = {
            "1": self._system_overview,
            "2": self._revenue_report,
            "3": self._occupancy_report,
            "4": self._maintenance_report,
            "0": lambda: None,
        }
        handler = handlers.get(choice)
        if handler:
            handler()
        else:
            print_error("Invalid option.")

    def _system_overview(self) -> None:
        print_subheader("System Overview")
        print_field("Total airplanes", str(self.flight_service.total_airplanes))
        print_field("Total flights", str(self.flight_service.total_flights))
        print_field("Total passengers", str(len(self.booking_service._passengers)))
        print_field("Total bookings", str(self.booking_service.total_bookings))
        print_field("Active bookings", str(len(self.booking_service.get_active_bookings())))
        print_field("Total revenue", format_price(self.booking_service.get_revenue()))
        print_divider()

        status_counts: dict[str, int] = {}
        for f in self.flight_service._flights.values():
            key = f.status.value.upper()
            status_counts[key] = status_counts.get(key, 0) + 1
        if status_counts:
            print_subheader("Flights by Status")
            for status, count in sorted(status_counts.items()):
                print_field(status, str(count))

    def _revenue_report(self) -> None:
        print_subheader("Revenue Report")
        total = self.booking_service.get_revenue()
        print_field("Total revenue", format_price(total))
        print_divider()
        flights = self.booking_service._flights
        if flights:
            rows = []
            for fnum, flight in flights.items():
                rev = self.booking_service.get_revenue(flight_number=fnum)
                bookings = len(self.booking_service.get_bookings_for_flight(fnum))
                rows.append([fnum, str(bookings), format_price(rev)])
            print_table(["Flight", "Bookings", "Revenue"], rows)

    def _occupancy_report(self) -> None:
        print_subheader("Flight Occupancy Report")
        flights = self.flight_service._flights
        if not flights:
            print_info("No flights to report on.")
            return
        rows = []
        for f in flights.values():
            bar_len = int(f.occupancy_rate * 20)
            bar = "\u2588" * bar_len + "\u2591" * (20 - bar_len)
            rows.append([
                f.flight_number,
                f"{f.booked_seats}/{f.capacity}",
                f"{f.occupancy_rate:.0%}",
                bar,
            ])
        print_table(["Flight", "Seats", "Rate", "Occupancy"], rows)

    def _maintenance_report(self) -> None:
        print_subheader("Airplane Maintenance Report")
        planes = self.flight_service._airplanes
        if not planes:
            print_info("No airplanes to report on.")
            return
        rows = []
        for p in planes.values():
            delta = p.flight_hours - p.maintenance_hours
            needs = "YES" if p.needs_maintenance() else "No"
            rows.append([
                p.registration,
                p.model,
                f"{p.flight_hours:.0f}h",
                f"{p.maintenance_hours:.0f}h",
                f"{delta:.0f}h",
                needs,
            ])
        print_table(
            ["Reg", "Model", "Flt Hrs", "Maint Hrs", "Since Maint", "Needs?"],
            rows,
        )


def main() -> None:
    try:
        app = AirportApp()
        app.run()
    except KeyboardInterrupt:
        print("\n")
        print_info("Interrupted. Goodbye!")


if __name__ == "__main__":
    main()
