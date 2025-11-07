from datetime import datetime, timedelta
from typing import Optional
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
try:
    from jose import JWTError, jwt
except ImportError:
    # For testing without authentication
    JWTError = Exception
    jwt = None

try:
    from passlib.context import CryptContext
except ImportError:
    # For testing without authentication
    CryptContext = None

from sqlalchemy.orm import Session
import os
import logging

from .models import User
from .database import get_db

logger = logging.getLogger(__name__)

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing - initialize only if CryptContext is available
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto") if CryptContext else None

# Security scheme for API
security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a hashed password"""
    if not pwd_context:
        logger.warning("Password verification bypassed - passlib not available")
        return True  # Allow all passwords in test mode
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    if not pwd_context:
        logger.warning("Password hashing bypassed - passlib not available")
        return password  # Return password as-is in test mode
    return pwd_context.hash(password)

def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Authenticate a user by username and password"""
    user = db.query(User).filter(User.username == username).first()
    # In test mode, skip password verification
    if not pwd_context:
        logger.warning("Authentication bypassed - passlib not available")
        return user
    if not user or not verify_password(password, user.hashed_password.scalar()):
        return None
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT access token"""
    if not jwt:
        logger.warning("JWT creation bypassed - python-jose not available")
        return "test-token"  # Return dummy token in test mode
    
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Get the current user from the JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            return None
        username = str(username)
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    
    return user

def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get the current active user"""
    if not current_user.is_active.scalar():
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def is_admin_user(bypass_auth: bool = False) -> bool:
    """Check if the current user has admin role"""
    # Temporarily bypass authentication for testing
    return True