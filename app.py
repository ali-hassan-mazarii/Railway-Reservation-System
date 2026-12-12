"""
app.py
------
Railway Reservation System - WEB version (Flask + HTML + CSS).
Run:  python app.py      then open  http://127.0.0.1:5000
"""

from datetime import datetime
from flask import Flask, render_template, request, redirect, flash, session

import trains
import booking
import payments
import users
import admin

app = Flask(__name__)
app.secret_key = "railway-demo-secret-key"      # needed for flash messages and admin login

# Make the class list available inside every HTML template
app.jinja_env.globals["CLASS_NAMES"] = trains.CLASS_NAMES


def today_text():
    """Today's date as YYYY-MM-DD (used as the minimum in date boxes)."""
    return datetime.now().strftime("%Y-%m-%d")


# ----------------------------------------------------------------------
# PUBLIC PAGES
# ----------------------------------------------------------------------

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/trains")
def view_trains():
    data = trains.load_data()
    return render_template("trains.html", trains=data["trains"])


@app.route("/search")
def search():
    data = trains.load_data()
    text = request.args.get("q", "")
    searched = text.strip() != ""
    found = trains.search_trains(data, text)
    return render_template("search.html", text=text, searched=searched, found=found)


# ----------------------------------------------------------------------
# BOOKING  (3 steps: trip -> seat + passenger -> payment)
# ----------------------------------------------------------------------

def read_trip(data, form):
    """Check train, date and class. Returns (train, date, class_name, errors)."""
    errors = []
    train = trains.find_train(data, form.get("train", ""))
    if train is None:
        errors.append("Please select a train.")
    date, error = users.check_date(form.get("date", ""))
    if error:
        errors.append(error)
    class_name = form.get("class_name", "")
    if class_name not in trains.CLASS_NAMES:
        errors.append("Please select a class.")
    return train, date, class_name, errors


def read_booking_form(data, form):
    """Check the trip, seat and passenger details. Returns (details, errors)."""
    train, date, class_name, errors = read_trip(data, form)
    if len(errors) > 0:
        return None, errors

    # seat
    seat, error = users.check_number(form.get("seat", ""), 1, 100, "Seat")
    if error:
        errors.append("Please choose a seat.")
    elif seat not in trains.get_available_seats(data, train, date, class_name):
        errors.append("Seat {} is not available.".format(seat))

    # passenger
    name, error = users.check_name(form.get("name", ""))
    if error:
        errors.append(error)
    cnic, error = users.check_cnic(form.get("cnic", ""))
    if error:
        errors.append(error)
    phone, error = users.check_phone(form.get("phone", ""))
    if error:
        errors.append(error)

    if len(errors) > 0:
        return None, errors
    details = {"train": train, "date": date, "class_name": class_name, "seat": seat,
               "name": name, "cnic": cnic, "phone": phone,
               "fare": train["fares"][class_name]}
    return details, []


def seat_list(data, train, date, class_name):
    """List of all seats, each marked taken or free."""
    booked = trains.get_booked_seats(data, train["number"], date, class_name)
    seats = []
    for number in range(1, train["seats"][class_name] + 1):
        seats.append({"number": number, "taken": number in booked})
    return seats


@app.route("/book")
def book():
    """Step 1 = choose train/date/class. Step 2 = choose seat and passenger details."""
    data = trains.load_data()
    form = request.args
    if form.get("train", "") == "":
        return render_template("book_step1.html", trains=data["trains"], form={}, today=today_text())

    train, date, class_name, errors = read_trip(data, form)
    if len(errors) == 0 and len(trains.get_available_seats(data, train, date, class_name)) == 0:
        errors.append("Sorry, {} Class is FULL on {}. Please choose another class or date.".format(class_name, date))
    if len(errors) > 0:
        for error in errors:
            flash(error, "error")
        return render_template("book_step1.html", trains=data["trains"], form=form, today=today_text())

    return render_template("book_step2.html", train=train, date=date, class_name=class_name,
                           fare=train["fares"][class_name], form={},
                           seats=seat_list(data, train, date, class_name))


@app.route("/book/payment", methods=["POST"])
def book_payment():
    """Step 3: check seat + passenger, then show the payment page."""
    data = trains.load_data()
    details, errors = read_booking_form(data, request.form)
    if details is None:
        for error in errors:
            flash(error, "error")
        train, date, class_name, trip_errors = read_trip(data, request.form)
        if len(trip_errors) > 0:
            return redirect("/book")
        return render_template("book_step2.html", train=train, date=date, class_name=class_name,
                               fare=train["fares"][class_name], form=request.form,
                               seats=seat_list(data, train, date, class_name))
    return render_template("book_payment.html", d=details)


@app.route("/book/confirm", methods=["POST"])
def book_confirm():
    """Final step: pay (or cancel the payment) and save the booking."""
    data = trains.load_data()

    # The user pressed "Cancel payment" - no booking is created
    if request.form.get("action") == "cancel":
        flash("Payment cancelled. No booking was created.", "info")
        return redirect("/")

    details, errors = read_booking_form(data, request.form)
    if details is None:
        for error in errors:
            flash(error, "error")
        return redirect("/book")

    pay_info, error = payments.make_payment_info(request.form.get("method", ""),
                                                 request.form.get("card", ""))
    if error:
        flash(error, "error")
        return render_template("book_payment.html", d=details)

    new_booking = booking.create_booking(data, details, pay_info)
    trains.save_data(data)
    return render_template("tickets.html", title="Booking Successful", tickets=[new_booking],
                           message="Your ticket is confirmed. Please save your Booking ID.",
                           message_type="success")


# ----------------------------------------------------------------------
# CANCEL, RESERVATIONS, TICKET DETAILS
# ----------------------------------------------------------------------

@app.route("/cancel", methods=["GET", "POST"])
def cancel():
    ticket = None
    if request.method == "POST":
        data = trains.load_data()
        booking_id = request.form.get("booking_id", "").strip()
        found = booking.find_booking(data, booking_id)
        if booking_id == "":
            flash("Please enter a Booking ID.", "error")
        elif found is None:
            flash("No booking found with ID '{}'.".format(booking_id), "error")
        elif found["status"] != "Confirmed":
            flash("This ticket is already cancelled. Only confirmed bookings can be cancelled.", "error")
        else:
            ticket = found
    return render_template("cancel.html", ticket=ticket)


@app.route("/cancel/confirm", methods=["POST"])
def cancel_confirm():
    data = trains.load_data()
    found = booking.find_booking(data, request.form.get("booking_id", "").strip())
    if found is None or found["status"] != "Confirmed":
        flash("This ticket cannot be cancelled.", "error")
        return redirect("/cancel")
    booking.cancel_booking(data, found)
    trains.save_data(data)
    message = "Ticket {} cancelled. Seat {} ({} Class) is free again.".format(
        found["booking_id"], found["seat_number"], found["class"])
    return render_template("tickets.html", title="Ticket Cancelled", tickets=[found],
                           message=message, message_type="success")


@app.route("/reservations")
def reservations():
    data = trains.load_data()
    tickets = booking.confirmed_bookings(data)
    return render_template("tickets.html", title="All Reservations", tickets=tickets,
                           message="Total confirmed reservations: {}".format(len(tickets)),
                           message_type="info", empty_text="No confirmed reservations yet.")


@app.route("/ticket")
def ticket_lookup():
    data = trains.load_data()
    by = request.args.get("by", "id")
    query = request.args.get("q", "").strip()
    tickets = []
    searched = query != ""
    if searched and by == "phone":
        phone, error = users.check_phone(query)
        if error:
            flash(error, "error")
            searched = False
        else:
            tickets = booking.find_by_phone(data, phone)
    elif searched:
        found = booking.find_booking(data, query)
        if found is not None:
            tickets = [found]
    return render_template("ticket_lookup.html", by=by, query=query, searched=searched, tickets=tickets)


# ----------------------------------------------------------------------
# ADMIN PANEL
# ----------------------------------------------------------------------

def admin_only():
    """True if the admin is logged in."""
    return session.get("admin") is True


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if admin.check_login(request.form.get("username", ""), request.form.get("password", "")):
            session["admin"] = True
            flash("Login successful. Welcome, Admin!", "success")
            return redirect("/admin")
        flash("Wrong username or password. Please try again.", "error")
    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    flash("Logged out safely.", "info")
    return redirect("/")


@app.route("/admin")
def admin_dashboard():
    if not admin_only():
        return redirect("/admin/login")
    data = trains.load_data()
    stats = {
        "trains": len(data["trains"]),
        "confirmed": len(booking.confirmed_bookings(data)),
        "cancelled": len(data["bookings"]) - len(booking.confirmed_bookings(data)),
        "payments": len(data["payments"]),
    }
    return render_template("admin_dashboard.html", stats=stats)


@app.route("/admin/trains")
def admin_trains():
    if not admin_only():
        return redirect("/admin/login")
    data = trains.load_data()
    counts = {}
    for train in data["trains"]:
        counts[train["number"]] = trains.count_confirmed(data, train["number"])
    return render_template("admin_trains.html", trains=data["trains"], counts=counts)


@app.route("/admin/train/<number>")
def admin_edit_train(number):
    if not admin_only():
        return redirect("/admin/login")
    data = trains.load_data()
    train = trains.find_train(data, number)
    if train is None:
        flash("Train not found.", "error")
        return redirect("/admin/trains")
    minimum = {}
    for class_name in trains.CLASS_NAMES:
        minimum[class_name] = max(1, trains.highest_active_seat(data, number, class_name))
    return render_template("admin_edit.html", train=train, minimum=minimum)


@app.route("/admin/train/<number>/details", methods=["POST"])
def admin_save_details(number):
    if not admin_only():
        return redirect("/admin/login")
    data = trains.load_data()
    train = trains.find_train(data, number)
    if train is None:
        return redirect("/admin/trains")
    error = admin.update_details(train, request.form)
    if error:
        flash(error, "error")
    else:
        trains.save_data(data)
        flash("Train details updated.", "success")
    return redirect("/admin/train/" + number)


@app.route("/admin/train/<number>/fare", methods=["POST"])
def admin_save_fare(number):
    if not admin_only():
        return redirect("/admin/login")
    data = trains.load_data()
    train = trains.find_train(data, number)
    if train is None:
        return redirect("/admin/trains")
    class_name = request.form.get("class_name", "")
    error = admin.update_fare(train, class_name, request.form.get("fare", ""))
    if error:
        flash(error, "error")
    else:
        trains.save_data(data)
        flash("{} Class fare updated.".format(class_name), "success")
    return redirect("/admin/train/" + number)


@app.route("/admin/train/<number>/seats", methods=["POST"])
def admin_save_seats(number):
    if not admin_only():
        return redirect("/admin/login")
    data = trains.load_data()
    train = trains.find_train(data, number)
    if train is None:
        return redirect("/admin/trains")
    class_name = request.form.get("class_name", "")
    error = admin.update_seats(data, train, class_name, request.form.get("seats", ""))
    if error:
        flash(error, "error")
    else:
        trains.save_data(data)
        flash("{} Class seats updated.".format(class_name), "success")
    return redirect("/admin/train/" + number)


@app.route("/admin/add", methods=["GET", "POST"])
def admin_add_train():
    if not admin_only():
        return redirect("/admin/login")
    form = {}
    if request.method == "POST":
        data = trains.load_data()
        new_train, error = admin.add_train(data, request.form)
        if error:
            flash(error, "error")
            form = request.form
        else:
            trains.save_data(data)
            flash("New train '{}' added (10 seats in each class).".format(new_train["name"]), "success")
            return redirect("/admin/trains")
    return render_template("admin_add.html", form=form)


@app.route("/admin/delete/<number>", methods=["POST"])
def admin_delete_train(number):
    if not admin_only():
        return redirect("/admin/login")
    data = trains.load_data()
    train = trains.find_train(data, number)
    if train is None:
        flash("Train not found.", "error")
    else:
        error = admin.delete_train(data, train)
        if error:
            flash(error, "error")
        else:
            trains.save_data(data)
            flash("Train deleted. (Old cancelled bookings stay in the history.)", "success")
    return redirect("/admin/trains")


@app.route("/admin/reservations")
def admin_reservations():
    if not admin_only():
        return redirect("/admin/login")
    data = trains.load_data()
    tickets = booking.confirmed_bookings(data)
    return render_template("tickets.html", title="Confirmed Reservations (Admin)", tickets=tickets,
                           message="Total confirmed reservations: {}".format(len(tickets)),
                           message_type="info", empty_text="No confirmed reservations yet.",
                           back_to_admin=True)


@app.route("/admin/payments")
def admin_payments():
    if not admin_only():
        return redirect("/admin/login")
    data = trains.load_data()
    return render_template("admin_payments.html", payments=data["payments"])


if __name__ == "__main__":
    print("Open this link in your browser:  http://127.0.0.1:5000")
    app.run(debug=True)
