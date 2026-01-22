import smtplib
from email.mime.text import MIMEText

from config.config import (
    SMTP_HOST,
    SMTP_PORT,
    SMTP_USERNAME,
    SMTP_PASSWORD,
    FROM_EMAIL,
)


def send_booking_email(to_email: str, booking_id: int, data: dict) -> str:
    """
    Sends a simple booking confirmation email.
    Returns message string describing result.
    """
    if not (SMTP_USERNAME and SMTP_PASSWORD):
        return "Email not configured; booking saved but email was not sent."

    subject = f"Your Booking Confirmation #{booking_id}"
    body = f"""
Hello {data['name']},

Your booking is confirmed.

Booking ID: {booking_id}
Service: {data['booking_type']}
Date: {data['date']}
Time: {data['time']}
Phone: {data['phone']}

Thank you!
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = FROM_EMAIL
    msg["To"] = to_email

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            server.send_message(msg)
        return "Confirmation email sent successfully."
    except Exception as e:
        return f"Email could not be sent, but booking was saved. Error: {e}"
