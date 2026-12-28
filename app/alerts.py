
import csv
import os
import smtplib
import ssl

from datetime import datetime
from email.message import EmailMessage


DATA_DIR = "data"
LOG_FILE = os.path.join(DATA_DIR, "detection_history.csv")


def log_detection(event, details=""):
    os.makedirs(DATA_DIR, exist_ok=True)

    file_exists = os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(["Date", "Time", "Event", "Details"])

        now = datetime.now()
        writer.writerow([
            now.strftime("%Y-%m-%d"),
            now.strftime("%H:%M:%S"),
            event,
            details
        ])


def send_security_email(user_email, object_name):

    sender_email = os.getenv("VG_SENDER_EMAIL")
    sender_password = os.getenv("VG_EMAIL_PASSWORD")

    if not sender_email or not sender_password:
        return False, "Sender email configuration is missing."

    if not user_email:
        return False, "Registered user email not found."

    message = EmailMessage()
    message["Subject"] = (
        f"Vision Guard Security Alert: {object_name} detected"
    )
    message["From"] = sender_email
    message["To"] = user_email

    message.set_content(f"""
VISION GUARD SECURITY ALERT

Potentially prohibited object detected.

Object: {object_name}

Please review the CCTV footage and verify this detection.

Regards,
Vision Guard Security System
""")

    try:
        context = ssl.create_default_context()

        # Gmail SMTP using STARTTLS
        with smtplib.SMTP(
            "smtp.gmail.com",
            587,
            timeout=60
        ) as smtp:

            smtp.ehlo()
            smtp.starttls(context=context)
            smtp.ehlo()

            smtp.login(sender_email, sender_password)
            smtp.send_message(message)

        return True, "Security alert email sent successfully!"

    except smtplib.SMTPAuthenticationError:
        return False, (
            "Gmail authentication failed. Check your Gmail address "
            "and 16-character Google App Password."
        )

    except Exception as error:
        return False, f"Email sending failed: {error}"

import csv
import os
from datetime import datetime


# =====================================
# CONFIGURATION
# =====================================

DATA_DIR = "data"
LOG_FILE = os.path.join(DATA_DIR, "detection_history.csv")


# =====================================
# CREATE DATA DIRECTORY
# =====================================

def initialize_alerts():

    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(LOG_FILE):

        with open(
            LOG_FILE,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "Date",
                "Time",
                "Event",
                "Object",
                "Details",
                "Status"
            ])


# =====================================
# SAVE DETECTION HISTORY
# =====================================

def log_detection(event, details=""):

    initialize_alerts()

    now = datetime.now()

    with open(
        LOG_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            now.strftime("%Y-%m-%d"),
            now.strftime("%H:%M:%S"),
            event,
            event,
            details,
            "Detected"
        ])

    return True


# =====================================
# GENERATE SECURITY ALERT
# =====================================

def generate_security_alert(object_name, confidence=0):

    alert_message = (
        f"SECURITY ALERT: {object_name} detected!"
    )

    details = (
        f"Object: {object_name} | "
        f"Confidence: {confidence:.2f}"
    )

    log_detection(
        event="Security Alert",
        details=details
    )

    return alert_message


# =====================================
# GET DETECTION HISTORY
# =====================================

def get_detection_history():

    initialize_alerts()

    records = []

    with open(
        LOG_FILE,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            records.append(row)

    return records


# =====================================
# CLEAR DETECTION HISTORY
# =====================================

def clear_detection_history():

    with open(
        LOG_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Date",
            "Time",
            "Event",
            "Object",
            "Details",
            "Status"
        ])

    return True
