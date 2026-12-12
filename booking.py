"""
booking.py
----------
Create bookings, cancel bookings and find tickets.
"""

from datetime import datetime
import trains
import users
import payments


def make_booking_id(data, train_number):
    """
    New Booking ID like 11028_0001. Each train has its own counter.
    The counter only goes up, so cancelled IDs are never used again.
    """
    if train_number not in data["counters"]:
        data["counters"][train_number] = 0
    data["counters"][train_number] = data["counters"][train_number] + 1
    return "{}_{:04d}".format(train_number, data["counters"][train_number])


def create_booking(data, details, pay_info):
    """Save a confirmed booking. 'details' is a dictionary from app.py."""
    train = details["train"]
    booking_id = make_booking_id(data, train["number"])
    new_booking = {
        "booking_id": booking_id,
        "train_number": train["number"],
        "train_name": train["name"],
        "source": train["source"],
        "destination": train["destination"],
        "departure": train["departure"],
        "arrival": train["arrival"],
        "passenger_name": details["name"],
        "cnic": details["cnic"],
        "phone": details["phone"],
        "journey_date": details["date"],
        "class": details["class_name"],
        "seat_number": details["seat"],
        "fare": details["fare"],
        "status": "Confirmed",
        "payment_method": pay_info["method"],
        "payment_status": pay_info["status"],
        "booked_on": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
        "cancelled_on": "",
    }
    data["bookings"].append(new_booking)
    users.save_passenger(data, details["name"], details["cnic"], details["phone"])
    payments.add_payment_record(data, booking_id, train["number"], details["fare"], pay_info)
    return new_booking


def find_booking(data, booking_id):
    """Return the booking with this ID or None."""
    for b in data["bookings"]:
        if b["booking_id"] == booking_id:
            return b
    return None


def cancel_booking(data, booking):
    """Mark a booking as Cancelled. Its seat becomes free immediately."""
    booking["status"] = "Cancelled"
    booking["cancelled_on"] = datetime.now().strftime("%d-%m-%Y %I:%M %p")
    payments.mark_payment_cancelled(data, booking["booking_id"])


def confirmed_bookings(data):
    """Only confirmed bookings (cancelled ones are hidden)."""
    result = []
    for b in data["bookings"]:
        if b["status"] == "Confirmed":
            result.append(b)
    return result


def find_by_phone(data, phone):
    """All bookings (any status) of a phone number."""
    result = []
    for b in data["bookings"]:
        if b["phone"] == phone:
            result.append(b)
    return result
