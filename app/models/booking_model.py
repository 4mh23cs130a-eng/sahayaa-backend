"""Pydantic booking model for MongoDB documents."""

from datetime import date, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


BookingStatus = Literal["pending", "accepted", "completed"]


class BookingModel(BaseModel):
    """Booking document model."""

    model_config = ConfigDict(populate_by_name=True, str_strip_whitespace=True)

    id: str | None = Field(default=None, alias="_id")
    user_id: str
    helper_id: str
    service_type: str
    date: date
    time: time
    status: BookingStatus
