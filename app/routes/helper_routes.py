"""Helper routes."""

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, HTTPException, status

from app.database import Database
from app.models.helper_model import HelperModel


router = APIRouter(prefix="/api/helpers", tags=["Helpers"])


def _serialize_helper(document: dict) -> HelperModel:
    """Convert a MongoDB helper document into an API model."""

    helper_data = document.copy()
    helper_data["id"] = str(helper_data.pop("_id"))
    return HelperModel.model_validate(helper_data)


@router.get("", response_model=list[HelperModel], response_model_by_alias=False)
async def get_helpers() -> list[HelperModel]:
    """Return all helpers."""

    db = Database.get_db()
    helpers_collection = db["helpers"]

    documents = await helpers_collection.find().to_list(length=None)
    return [_serialize_helper(document) for document in documents]


@router.post(
    "",
    response_model=HelperModel,
    response_model_by_alias=False,
    status_code=status.HTTP_201_CREATED,
)
async def create_helper(payload: HelperModel) -> HelperModel:
    """Create a new helper."""

    db = Database.get_db()
    helpers_collection = db["helpers"]

    helper_data = payload.model_dump(by_alias=True, exclude={"id"})
    result = await helpers_collection.insert_one(helper_data)

    created_helper = await helpers_collection.find_one({"_id": result.inserted_id})
    if created_helper is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create helper",
        )

    return _serialize_helper(created_helper)


@router.get("/{id}", response_model=HelperModel, response_model_by_alias=False)
async def get_helper(id: str) -> HelperModel:
    """Return helper details by ID."""

    db = Database.get_db()
    helpers_collection = db["helpers"]

    try:
        object_id = ObjectId(id)
    except InvalidId as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid helper ID",
        ) from exc

    helper = await helpers_collection.find_one({"_id": object_id})
    if helper is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Helper not found",
        )

    return _serialize_helper(helper)
