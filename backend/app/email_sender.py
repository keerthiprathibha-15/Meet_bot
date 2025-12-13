import smtplib
from email.message import EmailMessage
import os

def send_email(recipients, subject, body):
    """A general-purpose function to send emails."""
    host_email = os.environ.get("HOST_EMAIL")
    host_password = os.environ.get("HOST_EMAIL_APP_PASSWORD")

    if not host_email or not host_password:
        print("!!! EMAIL ERROR: HOST_EMAIL or HOST_EMAIL_APP_PASSWORD not set in .env file. !!!")
        return

    if not recipients:
        print("EMAIL: No recipients to send to.")
        return

    try:
        msg = EmailMessage()
        msg.set_content(body)
        msg['Subject'] = subject
        msg['From'] = host_email
        msg['To'] = ", ".join(recipients)

        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(host_email, host_password)
        server.send_message(msg)
        server.quit()
        print(f"SUCCESS: Email with subject '{subject}' sent to: {', '.join(recipients)}")
    except Exception as e:
        print(f"!!! EMAIL ERROR: Failed to send. Error: {e} !!!")

def send_reminder_email(recipients, meeting_title, reminder_body):
    """Sends a pre-formatted reminder email."""
    send_email(recipients, f"Reminder: {meeting_title}", reminder_body)

def send_summary_to_host(summary_text):
    """Sends the meeting summary only to the host."""
    host_email = os.environ.get("HOST_EMAIL")
    if host_email:
        subject = "Your Meeting Summary is Ready"
        body = "Here is the summary of your recently recorded meeting:\n\n---\n\n" + summary_text
        send_email([host_email], subject, body)

import smtplib
from email.message import EmailMessage
import os

def send_email(recipients, subject, body):
    """A general-purpose function to send emails."""
    host_email = os.environ.get("HOST_EMAIL")
    host_password = os.environ.get("HOST_EMAIL_APP_PASSWORD")

    if not host_email or not host_password:
        print("!!! EMAIL ERROR: HOST_EMAIL or HOST_EMAIL_APP_PASSWORD not set in .env file. !!!")
        return

    if not recipients:
        print("EMAIL: No recipients to send to.")
        return

    try:
        msg = EmailMessage()
        msg.set_content(body)
        msg['Subject'] = subject
        msg['From'] = host_email
        msg['To'] = ", ".join(recipients)

        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(host_email, host_password)
        server.send_message(msg)
        server.quit()
        print(f"SUCCESS: Email with subject '{subject}' sent to: {', '.join(recipients)}")
    except Exception as e:
        print(f"!!! EMAIL ERROR: Failed to send. Error: {e} !!!")

def send_reminder_email(recipients, meeting_title, reminder_body):
    """Sends a pre-formatted reminder email."""
    send_email(recipients, f"Reminder: {meeting_title}", reminder_body)

def send_summary_to_host(summary_text):
    """Sends the meeting summary only to the host."""
    host_email = os.environ.get("HOST_EMAIL")
    if host_email:
        subject = "Your Meeting Summary is Ready"
        body = "Here is the summary of your recently recorded meeting:\n\n---\n\n" + summary_text
        send_email([host_email], subject, body)

