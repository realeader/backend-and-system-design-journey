import os
import logging

import jwt

from fastapi.responses import JSONResponse

from datetime import datetime, timedelta, timezone
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    status,
    Request
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from database import Base, engine, get_db
from models import User
from schemas import (
    UserRegister,
    UserLogin,
    UserReplace,
    UserUpdate,
    UserResponse,
    TokenResponse
)
from middleware import request_logging_middleware
from exceptions import (
    UserNotFoundException,
    DuplicateEmailException,
    ForbiddenException
)
from logging_config import setup_logging, logger


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()
setup_logging()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is not configured")

password_hash = PasswordHash.recommended()

bearer_scheme = HTTPBearer(auto_error=False)


# --------------------------------------------------
# APPLICATION LIFECYCLE
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Learning convenience: creates missing tables.
    # Use Alembic migrations for production schema changes.
    Base.metadata.create_all(bind=engine)

    logger.info("User Management API started")

    yield

    logger.info("User Management API stopped")


app = FastAPI(
    title="User Management API",
    version="1.0.0",
    lifespan=lifespan
)


# --------------------------------------------------
# MIDDLEWARE
# --------------------------------------------------

app.middleware("http")(request_logging_middleware)


# --------------------------------------------------
# CUSTOM EXCEPTION HANDLERS
# --------------------------------------------------

@app.exception_handler(UserNotFoundException)
async def user_not_found_handler(request: Request, exc: UserNotFoundException):
    return JSONResponse(
        status_code=404,
        content={"detail": "User not found"}
    )


@app.exception_handler(DuplicateEmailException)
async def duplicate_email_handler(request: Request, exc: DuplicateEmailException):
    return JSONResponse(
        status_code=400,
        content={"detail": "Email is already registered"}
    )


@app.exception_handler(ForbiddenException)
async def forbidden_handler(request: Request, exc: ForbiddenException):
    return JSONResponse(
        status_code=403,
        content={"detail": "You are not allowed to perform this action"}
    )


@app.exception_handler(Exception)
async def unexpected_exception_handler(request: Request, exc: Exception):
    logger.exception(
        "Unexpected error: %s %s",
        request.method,
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
# --------------------------------------------------
# PASSWORD UTILITIES
# --------------------------------------------------

def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )


# --------------------------------------------------
# JWT UTILITIES
# --------------------------------------------------

def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expire
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db)
) -> User:

    # Missing token
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload["sub"])

    except (
        jwt.InvalidTokenError,
        KeyError,
        TypeError,
        ValueError
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user


# --------------------------------------------------
# AUTHORIZATION UTILITIES
# --------------------------------------------------

def require_admin(current_user: User):
    if not current_user.is_admin:
        raise ForbiddenException()


def get_authorized_user(
    user_id: int,
    current_user: User,
    db: Session
) -> User:

    # A normal user can only access their own record.
    # An admin can access any user's record.
    if not current_user.is_admin and current_user.id != user_id:
        raise ForbiddenException()

    user = db.get(User, user_id)

    if user is None:
        raise UserNotFoundException(user_id)

    return user


# --------------------------------------------------
# 1. REGISTER
# --------------------------------------------------

@app.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):

    existing_user = db.scalar(
        select(User).where(User.email == user_data.email)
    )

    if existing_user:
        logger.warning(
            "Registration failed: duplicate email"
        )
        raise DuplicateEmailException(user_data.email)

    new_user = User(
        name=user_data.name,
        email=str(user_data.email),
        hashed_password=hash_password(user_data.password),
        is_admin=False
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        logger.info(
            "User registered successfully: user_id=%s",
            new_user.id
        )

        return new_user

    except IntegrityError:
        db.rollback()

        # Handles concurrent registrations with the same email.
        logger.warning("Registration failed: duplicate email")
        raise DuplicateEmailException(str(user_data.email))

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error during registration")
        raise HTTPException(
            status_code=500,
            detail="Unable to register user"
        )


# --------------------------------------------------
# 2. LOGIN
# --------------------------------------------------

@app.post(
    "/login",
    response_model=TokenResponse
)
def login_user(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):

    user = db.scalar(
        select(User).where(User.email == login_data.email)
    )

    if user is None or not verify_password(
        login_data.password,
        user.hashed_password
    ):
        logger.warning("Login failed: invalid credentials")

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(user.id)

    logger.info(
        "User login successful: user_id=%s",
        user.id
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# --------------------------------------------------
# 3. GET AUTHENTICATED USER PROFILE
# --------------------------------------------------

@app.get(
    "/profile",
    response_model=UserResponse
)
def get_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


# --------------------------------------------------
# 4. GET ALL USERS - ADMIN ONLY
# --------------------------------------------------

@app.get(
    "/users",
    response_model=list[UserResponse]
)
def get_all_users(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    require_admin(current_user)

    return db.scalars(
        select(User).order_by(User.id)
    ).all()


# --------------------------------------------------
# 5. GET USER BY ID
# --------------------------------------------------

@app.get(
    "/users/{user_id}",
    response_model=UserResponse
)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return get_authorized_user(
        user_id,
        current_user,
        db
    )


# --------------------------------------------------
# 6. PUT - REPLACE USER INFORMATION
# --------------------------------------------------

@app.put(
    "/users/{user_id}",
    response_model=UserResponse
)
def replace_user(
    user_id: int,
    user_data: UserReplace,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    user = get_authorized_user(
        user_id,
        current_user,
        db
    )

    user.name = user_data.name
    user.email = str(user_data.email)

    try:
        db.commit()
        db.refresh(user)

        logger.info(
            "User information replaced: user_id=%s",
            user.id
        )

        return user

    except IntegrityError:
        db.rollback()
        raise DuplicateEmailException(str(user_data.email))

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error during user replacement")

        raise HTTPException(
            status_code=500,
            detail="Unable to update user"
        )


# --------------------------------------------------
# 7. PATCH - PARTIALLY UPDATE USER INFORMATION
# --------------------------------------------------

@app.patch(
    "/users/{user_id}",
    response_model=UserResponse
)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    user = get_authorized_user(
        user_id,
        current_user,
        db
    )

    # Only explicitly supplied fields are updated.
    updates = user_data.model_dump(exclude_unset=True)

    if any(value is None for value in updates.values()):

        raise HTTPException(
        status_code=422,
        detail="Updated fields cannot be null"
    )

    # Do not allow fields outside the schema, such as is_admin.
    if "name" in updates:
        user.name = updates["name"]

    if "email" in updates:
        user.email = str(updates["email"])

    if "password" in updates:
        user.hashed_password = hash_password(
            updates["password"]
        )

    try:
        db.commit()
        db.refresh(user)

        logger.info(
            "User information updated: user_id=%s",
            user.id
        )

        return user

    except IntegrityError:
        db.rollback()
        raise DuplicateEmailException(
            updates.get("email", "")
        )

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error during user update")

        raise HTTPException(
            status_code=500,
            detail="Unable to update user"
        )


# --------------------------------------------------
# 8. DELETE USER
# --------------------------------------------------

@app.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    user = get_authorized_user(
        user_id,
        current_user,
        db
    )

    try:
        db.delete(user)
        db.commit()

        logger.info(
            "User deleted: user_id=%s",
            user_id
        )

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error during user deletion")

        raise HTTPException(
            status_code=500,
            detail="Unable to delete user"
        )

    return None