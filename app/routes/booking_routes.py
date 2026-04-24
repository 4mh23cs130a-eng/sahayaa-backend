"""Booking routes."""

from datetime import date, time

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, ConfigDict

from app.database import Database
from app.models.booking_model import BookingModel, BookingStatus


router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


class CreateBookingRequest(BaseModel):
    """Request body for booking creation."""

    model_config = ConfigDict(str_strip_whitespace=True)

    user_id: str
    helper_id: str
    service_type: str
    date: date
    time: time


class UpdateBookingStatusRequest(BaseModel):
    """Request body for booking status updates."""

    model_config = ConfigDict(str_strip_whitespace=True)

    status: BookingStatus


def _serialize_booking(document: dict) -> BookingModel:
    """Convert a MongoDB booking document into an API model."""

    booking_data = document.copy()
    booking_data["id"] = str(booking_data.pop("_id"))
    return BookingModel.model_validate(booking_data)


@router.post(
    "",
    response_model=BookingModel,
    response_model_by_alias=False,
    status_code=status.HTTP_201_CREATED,
)
async def create_booking(payload: CreateBookingRequest) -> BookingModel:
    """Create a new booking."""

    db = Database.get_db()
    bookings_collection = db["bookings"]

    booking = BookingModel(
        user_id=payload.user_id,
        helper_id=payload.helper_id,
        service_type=payload.service_type,
        date=payload.date,
        time=payload.time,
        status="pending",
    )

    result = await bookings_collection.insert_one(
        booking.model_dump(by_alias=True, exclude={"id"})
    )

    created_booking = await bookings_collection.find_one({"_id": result.inserted_id})
    if created_booking is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create booking",
        )

    return _serialize_booking(created_booking)


@router.get("", response_model=list[BookingModel], response_model_by_alias=False)
async def get_bookings() -> list[BookingModel]:
    """Return all bookings."""

    db = Database.get_db()
    bookings_collection = db["bookings"]

    documents = await bookings_collection.find().to_list(length=None)
    return [_serialize_booking(document) for document in documents]


@router.put("/{id}", response_model=BookingModel, response_model_by_alias=False)
async def update_booking_status(
    id: str, payload: UpdateBookingStatusRequest
) -> BookingModel:
    """Update a booking status."""

    db = Database.get_db()
    bookings_collection = db["bookings"]

    try:
        object_id = ObjectId(id)
    except InvalidId as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid booking ID",
        ) from exc

    result = await bookings_collection.update_one(
        {"_id": object_id},
        {"$set": {"status": payload.status}},
    )
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )

    updated_booking = await bookings_collection.find_one({"_id": object_id})
    if updated_booking is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update booking",
        )

    return _serialize_booking(updated_booking)
