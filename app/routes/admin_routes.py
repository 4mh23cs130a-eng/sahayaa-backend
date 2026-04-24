"""Admin routes."""

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, ConfigDict

from app.database import Database
from app.models.helper_model import HelperModel
from app.models.user_model import UserRole


router = APIRouter(prefix="/api/admin", tags=["Admin"])


class AdminUserResponse(BaseModel):
    """Safe user payload for admin listing responses."""

    model_config = ConfigDict(str_strip_whitespace=True)

    id: str
    name: str
    email: str
    phone: str
    role: UserRole
    location: str


def _serialize_user(document: dict) -> AdminUserResponse:
    """Convert a MongoDB user document into an API model."""

    user_data = document.copy()
    user_data["id"] = str(user_data.pop("_id"))
    user_data.pop("password", None)
    return AdminUserResponse.model_validate(user_data)


def _serialize_helper(document: dict) -> HelperModel:
    """Convert a MongoDB helper document into an API model."""

    helper_data = document.copy()
    helper_data["id"] = str(helper_data.pop("_id"))
    return HelperModel.model_validate(helper_data)


@router.get("/users", response_model=list[AdminUserResponse])
async def get_users() -> list[AdminUserResponse]:
    """Return all users without password hashes."""

    db = Database.get_db()
    users_collection = db["users"]

    documents = await users_collection.find().to_list(length=None)
    return [_serialize_user(document) for document in documents]


@router.put(
    "/verify/{helper_id}",
    response_model=HelperModel,
    response_model_by_alias=False,
)
async def verify_helper(helper_id: str) -> HelperModel:
    """Mark a helper as verified."""

    db = Database.get_db()
    helpers_collection = db["helpers"]

    try:
        object_id = ObjectId(helper_id)
    except InvalidId as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid helper ID",
        ) from exc

    result = await helpers_collection.update_one(
        {"_id": object_id},
        {"$set": {"verified": True}},
    )
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Helper not found",
        )

    helper = await helpers_collection.find_one({"_id": object_id})
    if helper is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify helper",
        )

    return _serialize_helper(helper)
