"""
Tests for password reset and email verification.

Endpoints:
- POST /api/auth/forgot-password
- POST /api/auth/reset-password
- POST /api/auth/verify-email
- POST /api/auth/resend-verification

Outgoing email is captured by replacing app.mailer.send_email.
"""

import os
import re
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

PASSWORD = "SecurePass123!"
NEW_PASSWORD = "BrandNewPass456?"


@pytest.fixture
def outbox(monkeypatch):
    """Collect sent emails as dicts with to, subject, body."""
    from app import mailer
    sent = []
    monkeypatch.setattr(mailer, "send_email",
                        lambda to, subject, body: sent.append({"to": to, "subject": subject, "body": body}))
    return sent


@pytest.fixture
def client(outbox):
    if os.path.exists("test_account_emails.db"):
        os.remove("test_account_emails.db")

    from app import db
    original_path, original_url = db.DATABASE_PATH, db.DATABASE_URL
    db.DATABASE_PATH = "test_account_emails.db"
    db.DATABASE_URL = None

    from app.main import app
    db.init_db()

    from app.auth import _rate_limit_store
    _rate_limit_store.clear()

    yield TestClient(app)

    db.DATABASE_PATH, db.DATABASE_URL = original_path, original_url
    if os.path.exists("test_account_emails.db"):
        os.remove("test_account_emails.db")


def token_from(email, kind):
    """Pull the token out of a link like .../#reset-password?token=XYZ"""
    match = re.search(rf"/#{kind}\?token=([A-Za-z0-9_\-]+)", email["body"])
    assert match, email["body"]
    return match.group(1)


def register(client, email="user@example.com", password=PASSWORD):
    response = client.post("/api/auth/register", json={"email": email, "password": password})
    assert response.status_code == 201
    return response


def login(client, email="user@example.com", password=PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


# --------------------------------------------------------------------------
# Forgot password
# --------------------------------------------------------------------------

def test_forgot_password_emails_reset_link(client, outbox):
    register(client)
    outbox.clear()

    response = client.post("/api/auth/forgot-password", json={"email": "USER@example.com"})

    assert response.status_code == 200
    assert len(outbox) == 1
    assert outbox[0]["to"] == "user@example.com"
    assert "reset" in outbox[0]["subject"].lower()
    token_from(outbox[0], "reset-password")


def test_forgot_password_same_response_for_unknown_email(client, outbox):
    register(client)
    outbox.clear()

    known = client.post("/api/auth/forgot-password", json={"email": "user@example.com"})
    unknown = client.post("/api/auth/forgot-password", json={"email": "nobody@example.com"})

    assert known.status_code == unknown.status_code == 200
    assert known.json() == unknown.json()
    assert [m["to"] for m in outbox] == ["user@example.com"]


def test_forgot_password_rejects_invalid_email(client):
    response = client.post("/api/auth/forgot-password", json={"email": "not-an-email"})
    assert response.status_code == 422


def test_forgot_password_rate_limited(client):
    from app.config import config
    for _ in range(config.RATE_LIMIT_ACCOUNT_EMAIL):
        assert client.post("/api/auth/forgot-password", json={"email": "a@example.com"}).status_code == 200
    response = client.post("/api/auth/forgot-password", json={"email": "a@example.com"})
    assert response.status_code == 429


# --------------------------------------------------------------------------
# Reset password
# --------------------------------------------------------------------------

def request_reset_token(client, outbox, email="user@example.com"):
    outbox.clear()
    client.post("/api/auth/forgot-password", json={"email": email})
    return token_from(outbox[-1], "reset-password")


def test_reset_password_changes_password(client, outbox):
    register(client)
    token = request_reset_token(client, outbox)

    response = client.post("/api/auth/reset-password", json={"token": token, "password": NEW_PASSWORD})

    assert response.status_code == 200
    assert login(client, password=PASSWORD).status_code == 401
    assert login(client, password=NEW_PASSWORD).status_code == 200


def test_reset_token_works_only_once(client, outbox):
    register(client)
    token = request_reset_token(client, outbox)

    first = client.post("/api/auth/reset-password", json={"token": token, "password": NEW_PASSWORD})
    second = client.post("/api/auth/reset-password", json={"token": token, "password": "AnotherPass789#"})

    assert first.status_code == 200
    assert second.status_code == 400
    assert login(client, password=NEW_PASSWORD).status_code == 200


def test_reset_with_invalid_token(client):
    register(client)
    response = client.post("/api/auth/reset-password", json={"token": "made-up", "password": NEW_PASSWORD})
    assert response.status_code == 400
    assert "invalid or has expired" in response.json()["detail"]


def test_reset_with_expired_token(client, outbox):
    from app import db
    register(client)
    token = request_reset_token(client, outbox)
    with db.get_db() as conn:
        conn.execute("UPDATE auth_tokens SET expires_at = ?",
                     ((datetime.now() - timedelta(minutes=1)).isoformat(),))

    response = client.post("/api/auth/reset-password", json={"token": token, "password": NEW_PASSWORD})

    assert response.status_code == 400
    assert login(client, password=PASSWORD).status_code == 200


def test_reset_weak_password_keeps_token_usable(client, outbox):
    register(client)
    token = request_reset_token(client, outbox)

    weak = client.post("/api/auth/reset-password", json={"token": token, "password": "weak"})
    assert weak.status_code == 422

    strong = client.post("/api/auth/reset-password", json={"token": token, "password": NEW_PASSWORD})
    assert strong.status_code == 200


def test_new_reset_request_cancels_older_link(client, outbox):
    register(client)
    old_token = request_reset_token(client, outbox)
    new_token = request_reset_token(client, outbox)

    assert client.post("/api/auth/reset-password",
                       json={"token": old_token, "password": NEW_PASSWORD}).status_code == 400
    assert client.post("/api/auth/reset-password",
                       json={"token": new_token, "password": NEW_PASSWORD}).status_code == 200


def test_reset_token_cannot_verify_email(client, outbox):
    register(client)
    token = request_reset_token(client, outbox)
    assert client.post("/api/auth/verify-email", json={"token": token}).status_code == 400


def test_reset_logs_out_all_sessions(client, outbox):
    register(client)
    assert login(client).status_code == 200
    assert client.get("/api/auth/me").status_code == 200

    token = request_reset_token(client, outbox)
    client.post("/api/auth/reset-password", json={"token": token, "password": NEW_PASSWORD})

    assert client.get("/api/auth/me").status_code == 401


def test_reset_marks_email_verified(client, outbox):
    register(client)
    token = request_reset_token(client, outbox)
    client.post("/api/auth/reset-password", json={"token": token, "password": NEW_PASSWORD})

    assert login(client, password=NEW_PASSWORD).json()["user"]["email_verified"] is True


def test_reset_token_stored_hashed(client, outbox):
    from app import db
    register(client)
    token = request_reset_token(client, outbox)
    with db.get_db() as conn:
        hashes = [row[0] for row in conn.execute("SELECT token_hash FROM auth_tokens")]
    assert token not in hashes


# --------------------------------------------------------------------------
# Email verification
# --------------------------------------------------------------------------

def test_register_sends_verification_email(client, outbox):
    register(client, email="New.User@Example.com")

    assert len(outbox) == 1
    assert outbox[0]["to"] == "new.user@example.com"
    token_from(outbox[0], "verify-email")


def test_verify_email(client, outbox):
    register(client)
    token = token_from(outbox[0], "verify-email")
    assert login(client).json()["user"]["email_verified"] is False

    response = client.post("/api/auth/verify-email", json={"token": token})

    assert response.status_code == 200
    assert client.get("/api/auth/me").json()["email_verified"] is True


def test_verify_email_works_logged_out(client, outbox):
    register(client)
    token = token_from(outbox[0], "verify-email")

    assert client.post("/api/auth/verify-email", json={"token": token}).status_code == 200
    assert login(client).json()["user"]["email_verified"] is True


def test_verify_token_works_only_once(client, outbox):
    register(client)
    token = token_from(outbox[0], "verify-email")
    assert client.post("/api/auth/verify-email", json={"token": token}).status_code == 200
    assert client.post("/api/auth/verify-email", json={"token": token}).status_code == 400


def test_verify_with_invalid_token(client):
    response = client.post("/api/auth/verify-email", json={"token": "made-up"})
    assert response.status_code == 400


def test_verify_token_cannot_reset_password(client, outbox):
    register(client)
    token = token_from(outbox[0], "verify-email")
    response = client.post("/api/auth/reset-password", json={"token": token, "password": NEW_PASSWORD})
    assert response.status_code == 400


def test_resend_verification_requires_login(client):
    assert client.post("/api/auth/resend-verification").status_code == 401


def test_resend_verification_requires_csrf(client):
    register(client)
    login(client)
    assert client.post("/api/auth/resend-verification").status_code == 403


def test_resend_verification_sends_new_link_and_cancels_old(client, outbox):
    register(client)
    old_token = token_from(outbox[0], "verify-email")
    csrf = login(client).json()["csrf_token"]
    outbox.clear()

    response = client.post("/api/auth/resend-verification", headers={"X-CSRF-Token": csrf})

    assert response.status_code == 200
    assert len(outbox) == 1
    new_token = token_from(outbox[0], "verify-email")
    assert client.post("/api/auth/verify-email", json={"token": old_token}).status_code == 400
    assert client.post("/api/auth/verify-email", json={"token": new_token}).status_code == 200


def test_resend_verification_when_already_verified(client, outbox):
    register(client)
    client.post("/api/auth/verify-email", json={"token": token_from(outbox[0], "verify-email")})
    csrf = login(client).json()["csrf_token"]
    outbox.clear()

    response = client.post("/api/auth/resend-verification", headers={"X-CSRF-Token": csrf})

    assert response.status_code == 200
    assert "already verified" in response.json()["message"]
    assert outbox == []


# --------------------------------------------------------------------------
# Mailer
# --------------------------------------------------------------------------

def test_links_use_configured_base_url_and_fragment(monkeypatch):
    from app import mailer
    monkeypatch.setattr(mailer.config, "APP_BASE_URL", "https://calibr.example.org")
    assert mailer.password_reset_link("abc") == "https://calibr.example.org/#reset-password?token=abc"
    assert mailer.email_verification_link("abc") == "https://calibr.example.org/#verify-email?token=abc"


def test_mailer_prints_in_development_without_smtp(monkeypatch, capsys):
    from app import mailer
    monkeypatch.setattr(mailer.config, "SMTP_HOST", None)
    monkeypatch.setattr(type(mailer.config), "ENVIRONMENT", "development")
    mailer.send_email("a@example.com", "Subject", "secret-link")
    assert "secret-link" in capsys.readouterr().out


def test_mailer_never_logs_body_in_production_without_smtp(monkeypatch, capsys, caplog):
    from app import mailer
    monkeypatch.setattr(mailer.config, "SMTP_HOST", None)
    monkeypatch.setattr(type(mailer.config), "ENVIRONMENT", "production")
    mailer.send_email("a@example.com", "Subject", "secret-link")
    assert "secret-link" not in capsys.readouterr().out
    assert "secret-link" not in caplog.text


def test_mailer_sends_over_smtp(monkeypatch):
    from app import mailer
    sent = []

    class FakeSMTP:
        def __init__(self, host, port, timeout):
            sent.append(("connect", host, port))
        def __enter__(self): return self
        def __exit__(self, *exc): return False
        def starttls(self, context): sent.append(("starttls",))
        def login(self, user, password): sent.append(("login", user))
        def send_message(self, msg): sent.append(("send", msg["To"], msg["Subject"]))

    monkeypatch.setattr(mailer.smtplib, "SMTP", FakeSMTP)
    monkeypatch.setattr(mailer.config, "SMTP_HOST", "smtp.example.com")
    monkeypatch.setattr(mailer.config, "SMTP_PORT", 587)
    monkeypatch.setattr(mailer.config, "SMTP_USE_TLS", True)
    monkeypatch.setattr(mailer.config, "SMTP_USERNAME", "mailuser")

    mailer.send_email("a@example.com", "Hello", "body")

    assert sent == [("connect", "smtp.example.com", 587), ("starttls",),
                    ("login", "mailuser"), ("send", "a@example.com", "Hello")]


def test_mailer_swallows_smtp_errors(monkeypatch):
    from app import mailer

    def broken(*args, **kwargs):
        raise OSError("connection refused")

    monkeypatch.setattr(mailer.smtplib, "SMTP", broken)
    monkeypatch.setattr(mailer.config, "SMTP_HOST", "smtp.example.com")
    monkeypatch.setattr(mailer.config, "SMTP_PORT", 587)
    mailer.send_email("a@example.com", "Hello", "body")  # must not raise
