"""Pydantic helper model for MongoDB documents."""

from pydantic import BaseModel, ConfigDict, Field


class HelperModel(BaseModel):
    """Helper document model."""

    model_config = ConfigDict(populate_by_name=True, str_strip_whitespace=True)

    id: str | None = Field(default=None, alias="_id")
    name: str
    skills: list[str]
    languages: list[str]
    availability: str
    location: str
    rating: float = 0
    verified: bool = False
