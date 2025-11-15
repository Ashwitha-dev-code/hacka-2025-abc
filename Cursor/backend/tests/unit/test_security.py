"""
Unit Tests for Security Module
JWT tokens, OTP generation, hashing
"""

import pytest
from datetime import datetime, timedelta
import jwt

from app.core.security import (
    generate_otp,
    hash_otp,
    verify_otp,
    create_access_token,
    create_refresh_token,
    verify_token,
    generate_secure_token,
    hash_password,
    verify_password
)
from app.core.config import settings


def test_generate_otp():
    """Test OTP generation creates 6-digit code"""
    otp = generate_otp(6)
    
    assert len(otp) == 6
    assert otp.isdigit()
    assert 0 <= int(otp) <= 999999


def test_otp_hashing_and_verification():
    """Test OTP can be hashed and verified"""
    plain_otp = "123456"
    
    # Hash OTP
    hashed = hash_otp(plain_otp)
    
    assert hashed != plain_otp
    assert len(hashed) > 20  # bcrypt hash is long
    
    # Verify correct OTP
    assert verify_otp(plain_otp, hashed) is True
    
    # Verify incorrect OTP
    assert verify_otp("654321", hashed) is False


def test_create_access_token():
    """Test JWT access token creation"""
    data = {"sub": "test@example.com", "email": "test@example.com"}
    
    token = create_access_token(data)
    
    assert isinstance(token, str)
    assert len(token) > 20
    
    # Decode and verify
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )
    
    assert payload["sub"] == "test@example.com"
    assert payload["type"] == "access"
    assert "exp" in payload
    assert "iat" in payload


def test_create_refresh_token():
    """Test JWT refresh token creation"""
    data = {"sub": "test@example.com"}
    
    token = create_refresh_token(data)
    
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )
    
    assert payload["type"] == "refresh"
    
    # Verify expiry is ~7 days
    exp_time = datetime.fromtimestamp(payload["exp"])
    iat_time = datetime.fromtimestamp(payload["iat"])
    delta = exp_time - iat_time
    
    assert 6 <= delta.days <= 8  # ~7 days


def test_verify_token_valid():
    """Test token verification succeeds for valid token"""
    data = {"sub": "test@example.com"}
    token = create_access_token(data)
    
    payload = verify_token(token, token_type="access")
    
    assert payload is not None
    assert payload["sub"] == "test@example.com"


def test_verify_token_expired():
    """Test token verification fails for expired token"""
    data = {"sub": "test@example.com"}
    expires_delta = timedelta(seconds=-10)  # Expired 10 seconds ago
    
    token = create_access_token(data, expires_delta=expires_delta)
    
    payload = verify_token(token, token_type="access")
    
    assert payload is None


def test_verify_token_wrong_type():
    """Test token verification fails for wrong type"""
    data = {"sub": "test@example.com"}
    token = create_access_token(data)
    
    # Try to verify as refresh token
    payload = verify_token(token, token_type="refresh")
    
    assert payload is None


def test_generate_secure_token():
    """Test secure random token generation"""
    token1 = generate_secure_token()
    token2 = generate_secure_token()
    
    assert len(token1) > 20
    assert token1 != token2  # Should be random
    assert isinstance(token1, str)


def test_password_hashing():
    """Test password hashing and verification"""
    password = "SecurePassword123!"
    
    hashed = hash_password(password)
    
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False

