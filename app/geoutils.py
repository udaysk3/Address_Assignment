from typing import Iterable, List

from geopy.distance import geodesic

from .models import Address
from .schemas import NearbyAddress


def addresses_within_radius_km(
    *,
    addresses: Iterable[Address],
    origin_latitude: float,
    origin_longitude: float,
    radius_km: float,
) -> List[NearbyAddress]:
    """Return addresses that lie within the given radius from the origin.

    The result also includes the computed distance for convenience.
    """

    origin = (origin_latitude, origin_longitude)
    matches: list[NearbyAddress] = []

    for addr in addresses:
        distance_km = geodesic(origin, (addr.latitude, addr.longitude)).km
        if distance_km <= radius_km:
            matches.append(
                NearbyAddress(
                    id=addr.id,
                    name=addr.name,
                    street=addr.street,
                    city=addr.city,
                    state=addr.state,
                    country=addr.country,
                    postal_code=addr.postal_code,
                    latitude=addr.latitude,
                    longitude=addr.longitude,
                    created_at=addr.created_at,
                    updated_at=addr.updated_at,
                    distance_km=round(distance_km, 4),
                )
            )

    # Sort to make the API response predictable: closest first.
    matches.sort(key=lambda a: a.distance_km)
    return matches


