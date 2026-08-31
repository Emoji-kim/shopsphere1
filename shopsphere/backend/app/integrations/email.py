import logging

from flask import current_app
from flask_mail import Message

from app.extensions import mail

app_logger = logging.getLogger("shopsphere.app")


class EmailService:
    """
    Real Flask-Mail wiring, but Phase 1 doesn't require a live SMTP server —
    if MAIL_USERNAME isn't configured, sends are logged instead of attempted,
    so password-reset/order-confirmation flows are fully testable without
    external dependencies. Swap in real SMTP/SES credentials in .env whenever
    you're ready; no call sites need to change.
    """

    @staticmethod
    def _mail_configured() -> bool:
        return bool(current_app.config.get("MAIL_USERNAME"))

    @staticmethod
    def send(to: str, subject: str, body: str):
        if not EmailService._mail_configured():
            app_logger.info("[EmailService] (not configured, logging only) to=%s subject=%s", to, subject)
            return

        message = Message(subject=subject, recipients=[to], body=body)
        mail.send(message)

    @staticmethod
    def send_password_reset(to: str, reset_token: str):
        EmailService.send(
            to=to,
            subject="Reset your ShopSphere password",
            body=f"Use this token to reset your password: {reset_token}\nThis expires in 1 hour.",
        )

    @staticmethod
    def send_welcome(to: str, name: str):
        EmailService.send(to=to, subject="Welcome to ShopSphere", body=f"Hi {name}, your account is ready.")
