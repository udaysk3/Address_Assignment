from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Address(SQLModel, table=True):
    """Database model for a single address entry."""

    id: Optional[int] = Field(default=None, primary_key=True)

    name: str = Field(
        index=True,
        description="Short label for the address (e.g. 'Home', 'Office').",
    )
    street: str = Field(description="Street and house number.")
    city: str
    state: Optional[str] = None
    country: str
    postal_code: Optional[str] = None

    latitude: float = Field(
        description="Latitude in WGS84 degrees, between -90 and 90.",
    )
    longitude: float = Field(
        description="Longitude in WGS84 degrees, between -180 and 180.",
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
    )


