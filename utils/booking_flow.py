import re
from typing import Dict, List

from config.config import BOOKING_TYPES


RE_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
RE_PHONE = re.compile(r"^[0-9+\-\s]{7,20}$")
RE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RE_TIME = re.compile(r"^\d{2}:\d{2}$")


REQUIRED_FIELDS = ["name", "email", "phone", "booking_type", "date", "time"]


def detect_booking_intent(text: str) -> bool:
    text = text.lower()
    keywords = ["book", "booking", "reservation", "appointment", "schedule"]
    return any(k in text for k in keywords)


def extract_known_fields(text: str) -> Dict[str, str]:
    """
    Very simple regex-based extraction.
    Fills email / phone / date / time if patterns exist.
    """
    data: Dict[str, str] = {}
    if match := re.search(RE_EMAIL, text):
        data["email"] = match.group(0)
    if match := re.search(RE_PHONE, text.replace(" ", "")):
        data["phone"] = match.group(0)
    if match := re.search(RE_DATE, text):
        data["date"] = match.group(0)
    if match := re.search(RE_TIME, text):
        data["time"] = match.group(0)
    # booking type: look for any known type words
    low = text.lower()
    for t in BOOKING_TYPES:
        if t.lower() in low:
            data["booking_type"] = t
            break
    return data


def validate_field(field: str, value: str) -> str:
    """
    Returns "" if ok, otherwise error message.
    """
    if field == "email" and not RE_EMAIL.match(value):
        return "Please enter a valid email like user@example.com"
    if field == "phone" and not RE_PHONE.match(value.replace(" ", "")):
        return "Please enter a valid phone number (digits, + or - allowed)"
    if field == "date" and not RE_DATE.match(value):
        return "Please enter date as YYYY-MM-DD, e.g. 2026-01-15"
    if field == "time" and not RE_TIME.match(value):
        return "Please enter time as HH:MM, e.g. 14:30"
    if field == "booking_type" and value not in BOOKING_TYPES:
        return f"Please choose a valid service from: {', '.join(BOOKING_TYPES)}"
    if not value.strip():
        return f"{field} cannot be empty."
    return ""


def get_missing_fields(data: Dict[str, str]) -> List[str]:
    return [f for f in REQUIRED_FIELDS if not data.get(f)]


def next_question(missing_fields: List[str]) -> str:
    if not missing_fields:
        return ""
    f = missing_fields[0]
    if f == "name":
        return "Great, let's make a booking. What is your name?"
    if f == "email":
        return "What is your email address? (format: user@example.com)"
    if f == "phone":
        return "What is your phone number?"
    if f == "booking_type":
        return (
            "What type of service would you like to book? "
            f"Available options: {', '.join(BOOKING_TYPES)}"
        )
    if f == "date":
        return "On which date would you like to come? (YYYY-MM-DD)"
    if f == "time":
        return "At what time? (HH:MM, 24-hour format)"
    return "Please provide more details."