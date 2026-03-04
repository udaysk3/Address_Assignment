from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class Coordinates(BaseModel):
    latitude: float = Field(
        description="Latitude in WGS84 degrees, between -90 and 90.",
    )
    longitude: float = Field(
        description="Longitude in WGS84 degrees, between -180 and 180.",
    )

    @field_validator("latitude")
    @classmethod
    def validate_latitude(cls, value: float) -> float:
        if not -90 <= value <= 90:
            raise ValueError("latitude must be between -90 and 90 degrees")
        return value

    @field_validator("longitude")
    @classmethod
    def validate_longitude(cls, value: float) -> float:
        if not -180 <= value <= 180:
            raise ValueError("longitude must be between -180 and 180 degrees")
        return value


class AddressBase(Coordinates):
    name: str = Field(
        description="Short label for the address (e.g. 'Home', 'Office').",
        min_length=1,
        max_length=100,
    )
    street: str = Field(min_length=1, max_length=255)
    city: str = Field(min_length=1, max_length=100)
    state: Optional[str] = Field(default=None, max_length=100)
    country: str = Field(min_length=1, max_length=100)
    postal_code: Optional[str] = Field(default=None, max_length=20)


class AddressCreate(AddressBase):
    """Schema used when creating a new address."""


class AddressUpdate(BaseModel):
    """Schema for partial updates.

    All fields are optional; only the provided ones will be updated.
    """

    name: Optional[str] = Field(default=None, max_length=100)
    street: Optional[str] = Field(default=None, max_length=255)
    city: Optional[str] = Field(default=None, max_length=100)
    state: Optional[str] = Field(default=None, max_length=100)
    country: Optional[str] = Field(default=None, max_length=100)
    postal_code: Optional[str] = Field(default=None, max_length=20)
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    @field_validator("latitude")
    @classmethod
    def validate_latitude(cls, value: Optional[float]) -> Optional[float]:
        if value is None:
            return value
        if not -90 <= value <= 90:
            raise ValueError("latitude must be between -90 and 90 degrees")
        return value

    @field_validator("longitude")
    @classmethod
    def validate_longitude(cls, value: Optional[float]) -> Optional[float]:
        if value is None:
            return value
        if not -180 <= value <= 180:
            raise ValueError("longitude must be between -180 and 180 degrees")
        return value


class AddressRead(AddressBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class NearbySearchRequest(Coordinates):
    radius_km: float = Field(
        gt=0,
        description="Search radius in kilometers.",
    )


class NearbyAddress(AddressRead):
    distance_km: float = Field(
        description="Distance from the search origin in kilometers.",
    )


