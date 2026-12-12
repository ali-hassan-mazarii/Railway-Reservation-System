"""
payments.py
-----------
Cash and Card (DEMO) payments + payment records.
Card payment is only a SIMULATION. No real money is used.
"""

from datetime import datetime
import users

# Change the text here if you want a different label everywhere
PAID_TEXT = "Paid (Demo)"
CASH_TEXT = "Pay at Counter"


def make_payment_info(method, card_text):
    """
    Check the chosen payment method.
    Returns (payment_info, error_message).
    """
    if method == "Cash":
        return {"method": "Cash", "status": CASH_TEXT, "card_last4": ""}, None
    if method == "Card":
        card, error = users.check_card(card_text)
        if error:
            return None, error
        return {"method": "Card", "status": PAID_TEXT, "card_last4": card[-4:]}, None
    return None, "Please choose a payment method."


def add_payment_record(data, booking_id, train_number, amount, pay_info):
    """Save a payment record."""
    data["payments"].append({
        "booking_id": booking_id,
        "train_number": train_number,
        "amount": amount,
        "method": pay_info["method"],
        "status": pay_info["status"],
        "card_last4": pay_info["card_last4"],
        "date_time": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
    })


def mark_payment_cancelled(data, booking_id):
    """When a ticket is cancelled, update the payment status."""
    for record in data["payments"]:
        if record["booking_id"] == booking_id:
            if record["method"] == "Card":
                record["status"] = "Refunded (Demo)"
            else:
                record["status"] = "Cancelled"
