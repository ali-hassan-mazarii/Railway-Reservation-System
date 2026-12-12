"""
users.py
--------
Checking (validating) form input and saving passenger records.
Every check_... function returns TWO things: (clean_value, error_message).
If the input is good, error_message is None.
If the input is bad, clean_value is None and error_message explains the problem.
"""

from datetime import datetime, timedelta


def clean_text(text):
    """Lowercase + remove extra spaces (used for searching)."""
    return " ".join(text.lower().split())


def only_digits(text):
    """Remove dashes and spaces."""
    return text.replace("-", "").replace(" ", "")


def is_digits(text):
    """True only if text is not empty and has only 0-9."""
    return text != "" and text.isascii() and text.isdigit()


def check_name(text):
    """Passenger name: letters and spaces only, at least 3 characters."""
    name = " ".join(text.split())
    if len(name) < 3:
        return None, "Name must have at least 3 characters."
    if not name.replace(" ", "").isalpha():
        return None, "Name can only contain letters and spaces."
    return name.title(), None


def check_cnic(text):
    """CNIC: exactly 13 digits (dashes allowed)."""
    cnic = only_digits(text.strip())
    if not is_digits(cnic):
        return None, "CNIC must contain digits only."
    if len(cnic) != 13:
        return None, "CNIC must be exactly 13 digits (you entered {}).".format(len(cnic))
    return cnic, None


def check_phone(text):
    """Phone: 11 digits starting with 0."""
    phone = only_digits(text.strip())
    if not is_digits(phone):
        return None, "Phone number must contain digits only."
    if len(phone) != 11 or not phone.startswith("0"):
        return None, "Phone number must be 11 digits and start with 0 (example: 03001234567)."
    return phone, None


def check_card(text):
    """Demo card number: exactly 16 digits."""
    card = only_digits(text.strip())
    if not is_digits(card) or len(card) != 16:
        return None, "Card number must be exactly 16 digits."
    return card, None


def check_date(text):
    """
    Journey date. The HTML date box sends YYYY-MM-DD.
    We save it as DD-MM-YYYY. Past dates are not allowed.
    """
    text = text.strip()
    the_date = None
    for date_format in ("%Y-%m-%d", "%d-%m-%Y"):
        try:
            the_date = datetime.strptime(text, date_format).date()
            break
        except ValueError:
            pass
    if the_date is None:
        return None, "Please choose a valid journey date."
    today = datetime.now().date()
    if the_date < today:
        return None, "The journey date cannot be in the past."
    if the_date > today + timedelta(days=365):
        return None, "Tickets can only be booked up to one year ahead."
    return the_date.strftime("%d-%m-%Y"), None


def check_words(text, label, allow_digits):
    """Train name / city name. allow_digits=True for train names."""
    text = " ".join(text.split())
    check = text.replace(" ", "")
    if len(text) < 2:
        return None, "{} must have at least 2 characters.".format(label)
    if allow_digits:
        if not check.isalnum() or not any(c.isalpha() for c in check):
            return None, "{} can use letters, numbers and spaces (at least one letter).".format(label)
    elif not check.isalpha():
        return None, "{} can only contain letters and spaces.".format(label)
    return text.title(), None


def check_time(text, label, allow_next_day):
    """Time like 08:00 AM. Arrival may end with (Next Day)."""
    text = " ".join(text.upper().split())
    next_day = False
    if text.endswith("(NEXT DAY)"):
        if not allow_next_day:
            return None, "{} cannot use (Next Day).".format(label)
        next_day = True
        text = text[:-len("(NEXT DAY)")].strip()
    try:
        the_time = datetime.strptime(text, "%I:%M %p")
    except ValueError:
        return None, "{} must look like 08:00 AM or 06:30 PM.".format(label)
    result = the_time.strftime("%I:%M %p")
    if next_day:
        result = result + " (Next Day)"
    return result, None


def check_number(text, low, high, label):
    """A whole number between low and high."""
    text = text.strip()
    if not is_digits(text):
        return None, "{} must be a whole number.".format(label)
    number = int(text)
    if number < low or number > high:
        return None, "{} must be between {} and {}.".format(label, low, high)
    return number, None


def save_passenger(data, name, cnic, phone):
    """Save passenger record (update it if the CNIC already exists)."""
    for passenger in data["passengers"]:
        if passenger["cnic"] == cnic:
            passenger["name"] = name
            passenger["phone"] = phone
            return
    data["passengers"].append({"name": name, "cnic": cnic, "phone": phone})
