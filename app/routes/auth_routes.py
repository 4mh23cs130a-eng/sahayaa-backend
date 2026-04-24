"""Authentication routes."""

from re import compile as re_compile

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, ConfigDict, field_validator

from app.database import Database
from app.models.user_model import UserModel
from app.utils.hashing import hash_password, verify_password
from app.utils.token import create_access_token


EMAIL_PATTERN = re_compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
)

router = APIRouter(prefix="/api/auth", tags=["Auth"])


class RegisterRequest(BaseModel):
    """Request body for user registration."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str
    email: str
    password: str
    phone: str
    location: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        email = value.lower()
        if not EMAIL_PATTERN.match(email):
            raise ValueError("Invalid email address")
        return email


class LoginRequest(BaseModel):
    """Request body for user login."""

    model_config = ConfigDict(str_strip_whitespace=True)

    email: str
    password: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        email = value.lower()
        if not EMAIL_PATTERN.match(email):
            raise ValueError("Invalid email address")
        return email


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(payload: RegisterRequest) -> dict[str, str]:
    """Register a new user."""

    db = Database.get_db()
    users_collection = db["users"]

    existing_user = await users_collection.find_one({"email": payload.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists",
        )

    user = UserModel(
        name=payload.name,
        email=payload.email,
        password=hash_password(payload.password),
        phone=payload.phone,
        location=payload.location,
    )

    await users_collection.insert_one(user.model_dump(by_alias=True, exclude={"id"}))

    return {"message": "User registered successfully"}


@router.post("/login")
async def login_user(payload: LoginRequest) -> dict[str, str]:
    """Authenticate a user and return an access token."""

    db = Database.get_db()
    users_collection = db["users"]

    user = await users_collection.find_one({"email": payload.email})
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not verify_password(payload.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token = create_access_token(
        {
            "sub": str(user["_id"]),
            "email": user["email"],
            "role": user.get("role", "user"),
        }
    )

    return {"access_token": token, "token_type": "bearer"}
