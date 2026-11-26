"""
Outgoing email for account links (password reset, email verification).

Delivery:
- SMTP_HOST set → send through that SMTP server (STARTTLS unless SMTP_USE_TLS=false,
  implicit TLS on port 465).
- SMTP_HOST unset, development → print the email to the console so links can
  be clicked locally.
- SMTP_HOST unset, production → log a warning only. The body holds a live
  token, so it is never written to production logs.

send_email never raises: it runs as a background task after the response
has been sent, and a mail failure must not reveal anything to the caller.
"""

import logging
import smtplib
import ssl
from email.message import EmailMessage

from app.config import config

logger = logging.getLogger(__name__)

APP_NAME = "Calibr"


def send_email(to: str, subject: str, body: str) -> None:
    """Send a plain-text email, or print it in development when SMTP is not set up."""
    if not config.SMTP_HOST:
        if config.is_production():
            logger.warning("SMTP_HOST is not set; email %r was not sent", subject)
        else:
            print(f"\n----- Email (not sent: SMTP_HOST unset) -----\n"
                  f"To: {to}\nSubject: {subject}\n\n{body}\n"
                  f"---------------------------------------------\n")
        return

    msg = EmailMessage()
    msg["From"] = config.EMAIL_FROM
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        context = ssl.create_default_context()
        if config.SMTP_PORT == 465:
            server = smtplib.SMTP_SSL(config.SMTP_HOST, config.SMTP_PORT, timeout=15, context=context)
        else:
            server = smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=15)
        with server:
            if config.SMTP_PORT != 465 and config.SMTP_USE_TLS:
                server.starttls(context=context)
            if config.SMTP_USERNAME:
                server.login(config.SMTP_USERNAME, config.SMTP_PASSWORD or "")
            server.send_message(msg)
    except Exception:
        logger.exception("Failed to send email %r", subject)


def password_reset_link(token: str) -> str:
    # The token goes in the URL fragment, which browsers never send to the
    # server, so it stays out of access logs and Referer headers.
    return f"{config.APP_BASE_URL}/#reset-password?token={token}"


def email_verification_link(token: str) -> str:
    return f"{config.APP_BASE_URL}/#verify-email?token={token}"


def send_password_reset_email(to: str, token: str) -> None:
    minutes = config.PASSWORD_RESET_TOKEN_MINUTES
    send_email(
        to,
        f"Reset your {APP_NAME} password",
        f"Someone asked to reset the password for your {APP_NAME} account.\n\n"
        f"To choose a new password, open this link within {minutes} minutes:\n\n"
        f"{password_reset_link(token)}\n\n"
        f"The link works once. If you didn't ask for this, you can ignore this "
        f"email: your password has not changed.\n",
    )


def send_verification_email(to: str, token: str) -> None:
    hours = config.EMAIL_VERIFICATION_TOKEN_HOURS
    send_email(
        to,
        f"Confirm your email for {APP_NAME}",
        f"Welcome to {APP_NAME}!\n\n"
        f"Please confirm this is your email address by opening this link "
        f"within {hours} hours:\n\n"
        f"{email_verification_link(token)}\n\n"
        f"If you didn't create an account, you can ignore this email.\n",
    )
