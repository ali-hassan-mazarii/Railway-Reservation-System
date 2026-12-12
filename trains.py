"""
trains.py
---------
Train data, loading/saving railway_data.json, seats and searching.
"""

import json
import os
import users

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "railway_data.json")
CLASS_NAMES = ["Business", "Middle", "Third"]


def make_train(number, name, source, destination, departure, arrival, fares):
    """Create one train (10 seats in every class)."""
    return {
        "number": number,
        "name": name,
        "source": source,
        "destination": destination,
        "departure": departure,
        "arrival": arrival,
        "fares": fares,
        "seats": {"Business": 10, "Middle": 10, "Third": 10},
    }


def default_data():
    """Starting data: two trains, everything else empty."""
    chennai = make_train("11028", "Chennai Express", "Karachi", "Lahore",
                         "08:00 AM", "06:00 PM",
                         {"Business": 8200, "Middle": 6300, "Third": 4600})
    pakistan = make_train("104", "Pakistan Express", "Karachi", "Rawalpindi",
                          "10:00 AM", "08:00 AM (Next Day)",
                          {"Business": 7500, "Middle": 5500, "Third": 4000})
    return {
        "trains": [chennai, pakistan],
        "passengers": [],
        "bookings": [],
        "payments": [],
        "counters": {"11028": 0, "104": 0},
    }


def save_data(data):
    """Write everything to railway_data.json."""
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


def load_data():
    """Read railway_data.json (create it with default data if missing)."""
    if not os.path.exists(DATA_FILE):
        data = default_data()
        save_data(data)
        return data
    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)
    except (ValueError, OSError):
        # Damaged file: keep a backup and start again
        try:
            os.replace(DATA_FILE, DATA_FILE + ".bak")
        except OSError:
            pass
        data = default_data()
        save_data(data)
        return data
    for key in ("trains", "passengers", "bookings", "payments"):
        if key not in data:
            data[key] = []
    if "counters" not in data:
        data["counters"] = {}
    return data


def find_train(data, number):
    """Return the train with this number or None."""
    for train in data["trains"]:
        if train["number"] == number:
            return train
    return None


def count_confirmed(data, train_number):
    """Number of confirmed bookings of a train."""
    count = 0
    for b in data["bookings"]:
        if b["train_number"] == train_number and b["status"] == "Confirmed":
            count = count + 1
    return count


def get_booked_seats(data, train_number, date, class_name):
    """Seats taken by confirmed bookings (same train + date + class)."""
    seats = []
    for b in data["bookings"]:
        if (b["train_number"] == train_number and b["journey_date"] == date
                and b["class"] == class_name and b["status"] == "Confirmed"):
            seats.append(b["seat_number"])
    return seats


def get_available_seats(data, train, date, class_name):
    """Seat numbers that are still free."""
    booked = get_booked_seats(data, train["number"], date, class_name)
    free = []
    for seat in range(1, train["seats"][class_name] + 1):
        if seat not in booked:
            free.append(seat)
    return free


def highest_active_seat(data, train_number, class_name):
    """Highest seat number used by a confirmed booking (0 if none)."""
    highest = 0
    for b in data["bookings"]:
        if (b["train_number"] == train_number and b["class"] == class_name
                and b["status"] == "Confirmed" and b["seat_number"] > highest):
            highest = b["seat_number"]
    return highest


def search_trains(data, text):
    """Search ignores capital letters and extra spaces. Matches destination or source."""
    query = users.clean_text(text)
    found = []
    if query == "":
        return found
    for train in data["trains"]:
        if query in users.clean_text(train["destination"]) or \
           query in users.clean_text(train["source"]):
            found.append(train)
    return found
