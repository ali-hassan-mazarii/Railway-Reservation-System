"""
admin.py
--------
Admin logic: login check and train management.
Functions return an error message (text) or None when everything is OK.
"""

import trains
import users

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Admin@123"
PROTECTED_TRAIN = "11028"      # Chennai Express can never be deleted


def check_login(username, password):
    """True if username and password are correct."""
    return username.strip() == ADMIN_USERNAME and password == ADMIN_PASSWORD


def update_details(train, form):
    """Update name, source, destination and timings."""
    name, error = users.check_words(form.get("name", ""), "Train name", True)
    if error:
        return error
    source, error = users.check_words(form.get("source", ""), "Source", False)
    if error:
        return error
    destination, error = users.check_words(form.get("destination", ""), "Destination", False)
    if error:
        return error
    departure, error = users.check_time(form.get("departure", ""), "Departure", False)
    if error:
        return error
    arrival, error = users.check_time(form.get("arrival", ""), "Arrival", True)
    if error:
        return error
    train["name"] = name
    train["source"] = source
    train["destination"] = destination
    train["departure"] = departure
    train["arrival"] = arrival
    return None


def update_fare(train, class_name, text):
    """Change the fare of ONE class."""
    if class_name not in trains.CLASS_NAMES:
        return "Unknown class."
    fare, error = users.check_number(text, 1, 1000000, "Fare")
    if error:
        return error
    train["fares"][class_name] = fare
    return None


def update_seats(data, train, class_name, text):
    """Change the seat capacity of ONE class (not below active bookings)."""
    if class_name not in trains.CLASS_NAMES:
        return "Unknown class."
    lowest = trains.highest_active_seat(data, train["number"], class_name)
    if lowest < 1:
        lowest = 1
    seats, error = users.check_number(text, lowest, 100, "Seats")
    if error:
        return error
    train["seats"][class_name] = seats
    return None


def add_train(data, form):
    """Add a new train. Returns (new_train, error_message)."""
    number = form.get("number", "").strip()
    if not users.is_digits(number) or len(number) > 6 or number.startswith("0"):
        return None, "Train number must be 1 to 6 digits and cannot start with 0."
    if trains.find_train(data, number) is not None:
        return None, "A train with number {} already exists.".format(number)
    name, error = users.check_words(form.get("name", ""), "Train name", True)
    if error:
        return None, error
    source, error = users.check_words(form.get("source", ""), "Source", False)
    if error:
        return None, error
    destination, error = users.check_words(form.get("destination", ""), "Destination", False)
    if error:
        return None, error
    departure, error = users.check_time(form.get("departure", ""), "Departure", False)
    if error:
        return None, error
    arrival, error = users.check_time(form.get("arrival", ""), "Arrival", True)
    if error:
        return None, error
    fares = {}
    for class_name in trains.CLASS_NAMES:
        fare, error = users.check_number(form.get("fare_" + class_name, ""), 1, 1000000,
                                         class_name + " fare")
        if error:
            return None, error
        fares[class_name] = fare
    new_train = trains.make_train(number, name, source, destination, departure, arrival, fares)
    data["trains"].append(new_train)
    # keep an old counter if this number was used before (IDs are never reused)
    if number not in data["counters"]:
        data["counters"][number] = 0
    return new_train, None


def delete_train(data, train):
    """Delete a train (only if it is allowed)."""
    if train["number"] == PROTECTED_TRAIN:
        return "Chennai Express is a protected default train and cannot be deleted."
    count = trains.count_confirmed(data, train["number"])
    if count > 0:
        return "Cannot delete: this train has {} confirmed reservation(s).".format(count)
    data["trains"].remove(train)
    return None
