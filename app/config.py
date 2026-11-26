"""
Configuration module for application settings.

Loads configuration from environment variables with sensible defaults.
Uses python-dotenv to load .env file in development.

Security settings:
- SECRET_KEY: Used for session token signing (must be strong in production)
- CSRF_SECRET: Used for CSRF token generation
- SESSION_TIMEOUT_DAYS: How long sessions remain valid
"""

import os
from dotenv import load_dotenv
import secrets

# Load .env file if it exists (development)
load_dotenv()


class Config:
    """
    Application configuration loaded from environment variables.
    
    Attributes:
        DATABASE_URL: PostgreSQL connection string (None = use SQLite)
        SECRET_KEY: Secret for session signing (auto-generated if not set)
        CSRF_SECRET: Secret for CSRF tokens (auto-generated if not set)
        SESSION_TIMEOUT_DAYS: Session validity period (default 7 days)
        RATE_LIMIT_LOGIN: Login attempts per minute per IP
        RATE_LIMIT_REGISTER: Registration attempts per minute per IP
        ENVIRONMENT: development or production
    """
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL")
    
    # Security - Generate random secrets if not provided (development only)
    SECRET_KEY = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        SECRET_KEY = secrets.token_urlsafe(32)
        if os.getenv("ENVIRONMENT") == "production":
            raise ValueError("SECRET_KEY must be set in production")
    
    CSRF_SECRET = os.getenv("CSRF_SECRET")
    if not CSRF_SECRET:
        CSRF_SECRET = secrets.token_urlsafe(32)
        if os.getenv("ENVIRONMENT") == "production":
            raise ValueError("CSRF_SECRET must be set in production")
    
    # Session configuration
    SESSION_TIMEOUT_DAYS = int(os.getenv("SESSION_TIMEOUT_DAYS", "7"))
    
    # Rate limiting
    RATE_LIMIT_LOGIN = int(os.getenv("RATE_LIMIT_LOGIN", "5"))
    RATE_LIMIT_REGISTER = int(os.getenv("RATE_LIMIT_REGISTER", "3"))
    # Forgot-password, reset-password, verify-email and resend-verification
    RATE_LIMIT_ACCOUNT_EMAIL = int(os.getenv("RATE_LIMIT_ACCOUNT_EMAIL", "5"))

    # Environment
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

    # Public address used to build links in emails. Never taken from the
    # request's Host header: an attacker could otherwise point reset links
    # at their own site.
    APP_BASE_URL = (
        os.getenv("APP_BASE_URL")
        or os.getenv("RENDER_EXTERNAL_URL")
        or "http://localhost:8000"
    ).rstrip("/")

    # Email links stay valid for this long
    PASSWORD_RESET_TOKEN_MINUTES = int(os.getenv("PASSWORD_RESET_TOKEN_MINUTES", "30"))
    EMAIL_VERIFICATION_TOKEN_HOURS = int(os.getenv("EMAIL_VERIFICATION_TOKEN_HOURS", "24"))

    # Outgoing email (SMTP). With no SMTP_HOST, development prints emails to
    # the console and production logs a warning without sending.
    SMTP_HOST = os.getenv("SMTP_HOST")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
    SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() != "false"
    EMAIL_FROM = os.getenv("EMAIL_FROM", "Calibr <no-reply@localhost>")
    
    @classmethod
    def is_production(cls) -> bool:
        """Check if running in production mode."""
        return cls.ENVIRONMENT == "production"
    
    @classmethod
    def is_development(cls) -> bool:
        """Check if running in development mode."""
        return cls.ENVIRONMENT == "development"


# Export config instance
config = Config()
