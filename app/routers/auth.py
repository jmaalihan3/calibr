"""
Authentication API endpoints.

Endpoints:
- POST /api/auth/register: Create new user account
- POST /api/auth/login: Authenticate and create session
- POST /api/auth/logout: Revoke session
- GET /api/auth/me: Get current user profile
- GET /api/auth/csrf-token: Get CSRF token for authenticated requests
- POST /api/auth/forgot-password: Email a password reset link
- POST /api/auth/reset-password: Set a new password with an emailed token
- POST /api/auth/verify-email: Confirm an email address with an emailed token
- POST /api/auth/resend-verification: Email a new verification link

Security:
- Passwords hashed with Argon2id
- Sessions via Secure, HttpOnly, SameSite cookies
- CSRF protection with Synchronizer Token Pattern
- Rate limiting on auth endpoints
"""

from fastapi import APIRouter, HTTPException, status, Response, Depends, Request, Cookie, BackgroundTasks
from typing import Optional, Dict
from datetime import datetime, timedelta

from app.models import (
    RegisterRequest, 
    LoginRequest, 
    UserResponse, 
    LoginResponse, 
    MessageResponse,
    CSRFTokenResponse,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    VerifyEmailRequest
)
from app.auth import (
    hash_password,
    verify_password,
    generate_session_token,
    hash_token,
    generate_csrf_token,
    rate_limit,
    get_current_user,
    get_current_user_optional,
    verify_csrf
)
from app.config import config
from app import db, mailer


router = APIRouter(prefix="/api/auth", tags=["authentication"])

PASSWORD_RESET = "password_reset"
EMAIL_VERIFICATION = "email_verification"


def _issue_token(user_id: str, purpose: str, lifetime: timedelta) -> str:
    """Create a one-time email token, store its hash, and return the raw token."""
    token = generate_session_token()
    db.create_auth_token(user_id, hash_token(token), purpose, datetime.now() + lifetime)
    return token


def _queue_verification_email(background_tasks: BackgroundTasks, user_id: str, email: str):
    token = _issue_token(
        user_id, EMAIL_VERIFICATION, timedelta(hours=config.EMAIL_VERIFICATION_TOKEN_HOURS)
    )
    background_tasks.add_task(mailer.send_verification_email, email, token)


@router.post(
    "/register",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit("register", config.RATE_LIMIT_REGISTER))]
)
async def register(request: RegisterRequest, background_tasks: BackgroundTasks):
    """
    Register a new user account.
    
    Request body:
        {
            "email": "user@example.com",
            "password": "SecurePass123!"
        }
    
    Password requirements:
    - At least 8 characters
    - Contains uppercase letter
    - Contains lowercase letter
    - Contains digit
    - Contains special character
    
    Response:
        {
            "message": "Registration successful",
            "detail": "Please log in with your credentials"
        }
    
    Status codes:
        201: Registration successful
        400: Invalid input or email already registered
        429: Rate limit exceeded
    
    Security:
    - Password is hashed with Argon2id before storage
    - Email uniqueness checked (case-insensitive)
    - Error message doesn't reveal if email exists
    """
    try:
        # Hash password
        password_hash = hash_password(request.password)
        
        # Create user
        user_id = db.create_user(request.email, password_hash)
        
        # Email a link to confirm the address (sent after the response).
        # The account already exists, so a failure here must not fail the
        # request: the user can ask for a new link after logging in.
        try:
            _queue_verification_email(background_tasks, user_id, request.email.lower())
        except Exception as e:
            print(f"Could not create verification email: {e}")
        
        return MessageResponse(
            message="Registration successful",
            detail="We sent a link to confirm your email. Please log in with your credentials"
        )
    
    except ValueError as e:
        # Email already registered
        # Use generic error to avoid revealing user existence
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration failed. Please check your information and try again."
        )
    except Exception as e:
        # Log error for debugging (in production, use proper logging)
        print(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed. Please try again later."
        )


@router.post(
    "/login",
    response_model=LoginResponse,
    dependencies=[Depends(rate_limit("login", config.RATE_LIMIT_LOGIN))]
)
async def login(request: LoginRequest, response: Response):
    """
    Authenticate user and create session.
    
    Request body:
        {
            "email": "user@example.com",
            "password": "SecurePass123!"
        }
    
    Response:
        {
            "user": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "email": "user@example.com",
                "created_at": "2026-11-09T17:30:00",
                "email_verified": false
            },
            "csrf_token": "session_id:timestamp:signature",
            "message": "Login successful"
        }
    
    Status codes:
        200: Login successful
        401: Invalid credentials
        429: Rate limit exceeded
    
    Security:
    - Session cookie set as Secure, HttpOnly, SameSite
    - CSRF token returned in response body
    - Generic error message doesn't reveal if email exists
    - Rate limited to prevent brute force
    """
    # Get user by email
    user = db.get_user_by_email(request.email)
    
    # Verify password
    if not user or not verify_password(request.password, user['password_hash']):
        # Generic error message to avoid revealing user existence
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check if user is active
    if not user.get('is_active', True):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is inactive"
        )
    
    # Generate session token
    token = generate_session_token()
    token_hash_value = hash_token(token)
    
    # Calculate expiration
    expires_at = datetime.now() + timedelta(days=config.SESSION_TIMEOUT_DAYS)
    
    # Create session in database
    session_id = db.create_session(user['id'], token_hash_value, expires_at)
    
    # Generate CSRF token
    csrf_token = generate_csrf_token(session_id)
    
    # Set session cookie
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,  # Prevents JavaScript access
        secure=config.is_production(),  # HTTPS only in production
        samesite="lax",  # CSRF protection
        max_age=config.SESSION_TIMEOUT_DAYS * 24 * 60 * 60,  # Seconds
        path="/"
    )
    
    # Return user data and CSRF token
    user_response = UserResponse(
        id=str(user['id']),
        email=user['email'],
        created_at=user['created_at'] if isinstance(user['created_at'], datetime) else datetime.fromisoformat(user['created_at']),
        email_verified=user.get('email_verified', False)
    )
    
    return LoginResponse(
        user=user_response,
        csrf_token=csrf_token,
        message="Login successful"
    )


@router.post(
    "/logout",
    response_model=MessageResponse,
    dependencies=[Depends(verify_csrf)]
)
async def logout(
    response: Response,
    session_token: Optional[str] = Cookie(None, alias="session_token")
):
    """
    Logout user and revoke session.
    
    Request:
        - Requires session cookie
        - Requires CSRF token in X-CSRF-Token header
    
    Response:
        {
            "message": "Logout successful"
        }
    
    Status codes:
        200: Logout successful
        401: Not authenticated
        403: Invalid CSRF token
    
    Security:
    - CSRF protected (requires valid token)
    - Revokes session in database
    - Clears session cookie
    """
    if session_token:
        # Revoke session
        db.revoke_session(session_token)
    
    # Clear session cookie
    response.delete_cookie(
        key="session_token",
        path="/"
    )
    
    return MessageResponse(message="Logout successful")


@router.get(
    "/me",
    response_model=UserResponse
)
async def get_me(user: Dict = Depends(get_current_user)):
    """
    Get current user profile.
    
    Request:
        - Requires session cookie
    
    Response:
        {
            "id": "123e4567-e89b-12d3-a456-426614174000",
            "email": "user@example.com",
            "created_at": "2026-11-09T17:30:00",
            "email_verified": false
        }
    
    Status codes:
        200: Success
        401: Not authenticated
    
    Used by: Frontend to restore authentication state on page load
    """
    return UserResponse(
        id=str(user['id']),
        email=user['email'],
        created_at=user['created_at'] if isinstance(user['created_at'], datetime) else datetime.fromisoformat(str(user['created_at'])),
        email_verified=user.get('email_verified', False)
    )


@router.get(
    "/csrf-token",
    response_model=CSRFTokenResponse
)
async def get_csrf_token(
    session_token: Optional[str] = Cookie(None, alias="session_token")
):
    """
    Get CSRF token for authenticated requests.
    
    Request:
        - Requires session cookie
    
    Response:
        {
            "csrf_token": "session_id:timestamp:signature"
        }
    
    Status codes:
        200: Success
        401: Not authenticated
    
    Used by: Frontend to obtain CSRF token after page load
    """
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    # Get session
    session = db.get_session_by_token(session_token)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session"
        )
    
    # Generate CSRF token
    csrf_token = generate_csrf_token(session['id'])
    
    return CSRFTokenResponse(csrf_token=csrf_token)


# ============================================================================
# Password reset
# ============================================================================

FORGOT_PASSWORD_MESSAGE = (
    "If an account exists for that email, we've sent a link to reset the password."
)


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    dependencies=[Depends(rate_limit("forgot-password", config.RATE_LIMIT_ACCOUNT_EMAIL))]
)
async def forgot_password(request: ForgotPasswordRequest, background_tasks: BackgroundTasks):
    """
    Email a password reset link.

    Request body:
        {"email": "user@example.com"}

    Always returns the same 200 response, whether or not the email has an
    account, so the endpoint can't be used to find out who is registered.
    The email is sent after the response.

    The link holds a one-time token valid for PASSWORD_RESET_TOKEN_MINUTES.
    Asking again cancels the earlier link.
    """
    user = db.get_user_by_email(request.email)
    if user and user.get('is_active', True):
        token = _issue_token(
            str(user['id']), PASSWORD_RESET,
            timedelta(minutes=config.PASSWORD_RESET_TOKEN_MINUTES)
        )
        background_tasks.add_task(mailer.send_password_reset_email, user['email'], token)

    return MessageResponse(message=FORGOT_PASSWORD_MESSAGE)


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    dependencies=[Depends(rate_limit("reset-password", config.RATE_LIMIT_ACCOUNT_EMAIL))]
)
async def reset_password(request: ResetPasswordRequest):
    """
    Set a new password using the token from a reset email.

    Request body:
        {"token": "...", "password": "NewSecurePass123!"}

    On success:
    - The password is replaced (same strength rules as registration)
    - The token and any other outstanding reset links stop working
    - Every session for the account is logged out
    - The email counts as verified, since the user just proved they read it

    Status codes:
        200: Password changed
        400: Token invalid, expired or already used
        422: Password too weak
        429: Rate limit exceeded
    """
    user_id = db.consume_auth_token(hash_token(request.token), PASSWORD_RESET)
    user = db.get_user_by_id(user_id) if user_id else None
    if not user or not user.get('is_active', True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This reset link is invalid or has expired. Please request a new one."
        )

    db.update_user_password(user_id, hash_password(request.password))
    db.invalidate_auth_tokens(user_id, PASSWORD_RESET)
    db.revoke_all_user_sessions(user_id)
    db.mark_email_verified(user_id)

    return MessageResponse(
        message="Password reset successful",
        detail="Please log in with your new password"
    )


# ============================================================================
# Email verification
# ============================================================================

@router.post(
    "/verify-email",
    response_model=MessageResponse,
    dependencies=[Depends(rate_limit("verify-email", config.RATE_LIMIT_ACCOUNT_EMAIL))]
)
async def verify_email(request: VerifyEmailRequest):
    """
    Confirm an email address using the token from a verification email.

    Request body:
        {"token": "..."}

    Works whether or not the user is logged in: the token itself proves
    they received the email.

    Status codes:
        200: Email verified
        400: Token invalid, expired or already used
        429: Rate limit exceeded
    """
    user_id = db.consume_auth_token(hash_token(request.token), EMAIL_VERIFICATION)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This verification link is invalid or has expired. "
                   "Log in to send a new one."
        )

    db.mark_email_verified(user_id)
    return MessageResponse(message="Email verified")


@router.post(
    "/resend-verification",
    response_model=MessageResponse,
    dependencies=[
        Depends(verify_csrf),
        Depends(rate_limit("resend-verification", config.RATE_LIMIT_ACCOUNT_EMAIL))
    ]
)
async def resend_verification(
    background_tasks: BackgroundTasks,
    user: Dict = Depends(get_current_user)
):
    """
    Email a new verification link to the logged-in user.

    Requires the session cookie and the X-CSRF-Token header.
    The new link cancels earlier ones.

    Status codes:
        200: Link sent, or the email was already verified
        401: Not authenticated
        403: Invalid CSRF token
        429: Rate limit exceeded
    """
    if user.get('email_verified'):
        return MessageResponse(message="Your email is already verified")

    _queue_verification_email(background_tasks, str(user['id']), user['email'])
    return MessageResponse(message=f"We sent a new verification link to {user['email']}")

