"""
Security Module
JWT token management, OTP generation, password hashing
Using Python native PyJWT (no external services)
"""

import jwt
import secrets
import hashlib
import random
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from passlib.context import CryptContext

from app.core.config import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def generate_otp(length: int = None) -> str:
    """
    Generate a random OTP (One-Time Password)
    
    Args:
        length: OTP length (defaults to settings.OTP_LENGTH)
    
    Returns:
        str: Numeric OTP string
    """
    length = length or settings.OTP_LENGTH
    otp = ''.join([str(random.randint(0, 9)) for _ in range(length)])
    return otp


def hash_otp(otp: str) -> str:
    """
    Hash OTP using SHA-256 (bcrypt has 72-byte limit, not suitable for all cases)
    
    Args:
        otp: Plain text OTP (should be short, e.g., 6 digits)
    
    Returns:
        str: Hashed OTP (SHA-256 hex digest)
    """
    # Use SHA-256 for OTP hashing (OTPs are short, don't need bcrypt's work factor)
    # Add a salt from settings for additional security
    salt = settings.JWT_SECRET_KEY.encode('utf-8')
    otp_bytes = otp.encode('utf-8')
    return hashlib.sha256(salt + otp_bytes).hexdigest()


def verify_otp(plain_otp: str, hashed_otp: str) -> bool:
    """
    Verify OTP against hash
    
    Args:
        plain_otp: Plain text OTP from user
        hashed_otp: Stored hashed OTP
    
    Returns:
        bool: True if OTP matches
    """
    # Recompute hash and compare
    salt = settings.JWT_SECRET_KEY.encode('utf-8')
    otp_bytes = plain_otp.encode('utf-8')
    computed_hash = hashlib.sha256(salt + otp_bytes).hexdigest()
    return computed_hash == hashed_otp


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create JWT access token using PyJWT
    
    Args:
        data: Payload data to encode in token
        expires_delta: Token expiration time (defaults to settings)
    
    Returns:
        str: Encoded JWT token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Create JWT refresh token with longer expiry
    
    Args:
        data: Payload data to encode in token
    
    Returns:
        str: Encoded JWT refresh token
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=7)  # 7 days for refresh
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return encoded_jwt


def verify_token(token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
    """
    Verify and decode JWT token
    
    Args:
        token: JWT token string
        token_type: Expected token type ("access" or "refresh")
    
    Returns:
        Dict: Decoded token payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        
        # Verify token type
        if payload.get("type") != token_type:
            return None
        
        return payload
        
    except jwt.ExpiredSignatureError:
        return None
    except jwt.JWTError:
        return None


def generate_secure_token() -> str:
    """
    Generate cryptographically secure random token
    Used for onboarding links
    
    Returns:
        str: Secure random token (32 bytes hex)
    """
    return secrets.token_urlsafe(32)


def hash_password(password: str) -> str:
    """
    Hash password using bcrypt
    
    Args:
        password: Plain text password
    
    Returns:
        str: Hashed password
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password against hash
    
    Args:
        plain_password: Plain text password
        hashed_password: Stored hashed password
    
    Returns:
        bool: True if password matches
    """
    return pwd_context.verify(plain_password, hashed_password)

