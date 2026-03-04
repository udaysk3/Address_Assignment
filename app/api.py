import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from . import crud
from .config import get_settings
from .db import get_session
from .geoutils import addresses_within_radius_km
from .models import Address
from .schemas import (
    AddressCreate,
    AddressRead,
    AddressUpdate,
    NearbyAddress,
    NearbySearchRequest,
)

logger = logging.getLogger(__name__)
router = APIRouter(tags=["addresses"], prefix="/addresses")


@router.post(
    "",
    response_model=AddressRead,
    status_code=status.HTTP_201_CREATED,
)
def create_address(
    payload: AddressCreate,
    session: Session = Depends(get_session),
) -> AddressRead:
    """Create a new address entry."""
    # Avoid using reserved LogRecord attribute names such as "name" in `extra`.
    logger.info(
        "Creating address",
        extra={"address_name": payload.name, "address_city": payload.city},
    )

    address = Address(
        name=payload.name,
        street=payload.street,
        city=payload.city,
        state=payload.state,
        country=payload.country,
        postal_code=payload.postal_code,
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    created = crud.create_address(session, address)
    logger.debug("Created address with id %s", created.id)
    return created


@router.get("", response_model=List[AddressRead])
def list_addresses(
    session: Session = Depends(get_session),
) -> list[AddressRead]:
    """Return all stored addresses."""

    addresses = crud.list_addresses(session)
    logger.info("Listed %d addresses", len(addresses))
    return addresses


@router.get("/{address_id}", response_model=AddressRead)
def get_address(
    address_id: int,
    session: Session = Depends(get_session),
) -> AddressRead:
    """Return a single address by id."""

    address = crud.get_address(session, address_id)
    if not address:
        logger.warning("Address not found", extra={"address_id": address_id})
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found",
        )
    return address


@router.patch("/{address_id}", response_model=AddressRead)
def update_address(
    address_id: int,
    payload: AddressUpdate,
    session: Session = Depends(get_session),
) -> AddressRead:
    """Partially update an existing address."""

    address = crud.get_address(session, address_id)
    if not address:
        logger.warning("Address not found for update", extra={"address_id": address_id})
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found",
        )

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(address, field, value)

    logger.info(
        "Updating address",
        extra={"address_id": address_id, "address_updated_fields": list(updates.keys())},
    )
    updated = crud.update_address(session, address)
    return updated


@router.delete(
    "/{address_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_address(
    address_id: int,
    session: Session = Depends(get_session),
) -> None:
    """Delete an address."""

    address = crud.get_address(session, address_id)
    if not address:
        logger.warning("Address not found for delete", extra={"address_id": address_id})
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found",
        )

    logger.info("Deleting address", extra={"address_id": address_id})
    crud.delete_address(session, address)


@router.post(
    "/nearby",
    response_model=List[NearbyAddress],
    summary="Find addresses within a given radius from coordinates",
)
def search_nearby_addresses(
    payload: NearbySearchRequest,
    session: Session = Depends(get_session),
) -> list[NearbyAddress]:
    """Return addresses within `radius_km` of the given coordinates."""

    settings = get_settings()

    radius_km = payload.radius_km or settings.default_search_radius_km
    logger.info(
        "Searching for addresses within %skm of (%s, %s)",
        radius_km,
        payload.latitude,
        payload.longitude,
    )

    all_addresses = crud.list_addresses(session)
    matches = addresses_within_radius_km(
        addresses=all_addresses,
        origin_latitude=payload.latitude,
        origin_longitude=payload.longitude,
        radius_km=radius_km,
    )
    logger.info("Found %d nearby addresses", len(matches))
    return matches


