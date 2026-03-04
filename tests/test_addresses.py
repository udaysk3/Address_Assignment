from fastapi.testclient import TestClient

from app.main import create_app


def get_client() -> TestClient:
    app = create_app()
    return TestClient(app)


def test_create_and_get_address() -> None:
    client = get_client()

    payload = {
        "name": "Office",
        "street": "24th floor, Fort Legend Tower, 3rd Avenue cor. 31st Street",
        "city": "Taguig City",
        "state": "Metro Manila",
        "country": "Philippines",
        "postal_code": "1634",
        "latitude": 14.5534,
        "longitude": 121.0490,
    }

    create_resp = client.post("/api/v1/addresses", json=payload)
    assert create_resp.status_code == 201
    created = create_resp.json()

    get_resp = client.get(f"/api/v1/addresses/{created['id']}")
    assert get_resp.status_code == 200
    fetched = get_resp.json()
    assert fetched["name"] == "Office"
    assert fetched["city"] == "Taguig City"


def test_search_nearby_returns_distance() -> None:
    client = get_client()

    payload = {
        "name": "Nearby point",
        "street": "3rd Avenue",
        "city": "Taguig City",
        "state": "Metro Manila",
        "country": "Philippines",
        "postal_code": "1634",
        "latitude": 14.5534,
        "longitude": 121.0490,
    }
    create_resp = client.post("/api/v1/addresses", json=payload)
    assert create_resp.status_code == 201

    search_body = {
        "latitude": 14.5534,
        "longitude": 121.0490,
        "radius_km": 1.0,
    }
    search_resp = client.post("/api/v1/addresses/nearby", json=search_body)
    assert search_resp.status_code == 200
    items = search_resp.json()
    assert len(items) >= 1
    assert "distance_km" in items[0]

