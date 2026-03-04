## Address Book API (FastAPI)

This is a small address book service built with FastAPI and SQLite.
It exposes a JSON API that lets you create, update, delete, and search addresses by distance from a given coordinate.

The project is intentionally kept compact and readable so a reviewer can follow the flow without jumping through too many layers.

### 1. Requirements

- Python 3.11+ (3.10 will also work)
- `pip` available on your PATH

All other dependencies are listed in `requirements.txt`.

### 2. Setup (local, no Docker)

From the project root:

```powershell
cd C:\_My_Files\Development\python_workspace\Eastvantage_FastAPI_assignment
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

This will install FastAPI, Uvicorn, SQLModel, geopy, and the small set of other libraries used in the code.

### 3. Running the application

From the same virtual environment:

```powershell
cd C:\_My_Files\Development\python_workspace\Eastvantage_FastAPI_assignment
uvicorn app.main:app --reload
```

By default Uvicorn will listen on `http://127.0.0.1:8000`.

- Open the automatic documentation at `http://127.0.0.1:8000/docs`
- Or the alternative docs at `http://127.0.0.1:8000/redoc`

The base health endpoint:

- `GET /` → simple JSON message confirming that the API is running

All versioned endpoints are under `/api/v1`.

### 4. Data model and validation

Each address stores:

- basic fields such as `name`, `street`, `city`, `country`
- optional fields such as `state`, `postal_code`
- coordinates: `latitude`, `longitude`

Validation is performed at the Pydantic schema level:

- latitude must be between -90 and 90
- longitude must be between -180 and 180
- strings like `name`, `street`, `city`, `country` must be non-empty

The ORM model lives in `app/models.py`, the request/response schemas in `app/schemas.py`.

### 5. Available endpoints

Base prefix: `/api/v1/addresses`

- **Create address**
  - **Method**: `POST /api/v1/addresses`
  - **Body**:

    ```json
    {
      "name": "Home",
      "street": "24th floor, Fort Legend Tower, 3rd Avenue cor. 31st Street",
      "city": "Taguig City",
      "state": "Metro Manila",
      "country": "Philippines",
      "postal_code": "1634",
      "latitude": 14.5534,
      "longitude": 121.0490
    }
    ```

- **List all addresses**
  - **Method**: `GET /api/v1/addresses`

- **Get single address**
  - **Method**: `GET /api/v1/addresses/{id}`

- **Update address (partial)**
  - **Method**: `PATCH /api/v1/addresses/{id}`
  - **Body**: any subset of the fields used in create

- **Delete address**
  - **Method**: `DELETE /api/v1/addresses/{id}`

- **Search nearby addresses**
  - **Method**: `POST /api/v1/addresses/nearby`
  - **Body**:

    ```json
    {
      "latitude": 14.5534,
      "longitude": 121.0490,
      "radius_km": 2.0
    }
    ```

  - **Response**: list of addresses within the radius, each including a `distance_km` field (sorted nearest first).

All "not found" situations return HTTP 404 with a small JSON error body.
Input that fails validation returns HTTP 422 with details.

### 6. Logging and configuration

Logging is configured once in `app/main.py` using the standard library:

- every HTTP request is logged with method, path, and status code
- validation errors are logged with the associated endpoint
- address operations log basic information such as ids and updated fields

Configuration is managed via `app/config.py` using `pydantic-settings`:

- default SQLite file: `address_book.sqlite3` in the project root
- base API prefix: `/api/v1`
- default search radius (if the caller does not provide one) can be controlled via an environment variable:

  ```powershell
  # Optional override
  setx APP_DEFAULT_SEARCH_RADIUS_KM 10
  ```

You can also create a `.env` file in the project root if you prefer:

```env
APP_SQLITE_DB_PATH=address_book.sqlite3
APP_DEFAULT_SEARCH_RADIUS_KM=5
```

### 7. Running the tests

Tests use `pytest` and FastAPI's test client.

From the virtual environment:

```powershell
cd C:\_My_Files\Development\python_workspace\Eastvantage_FastAPI_assignment
pytest
```

The tests are intentionally light but cover the happy path for creating and querying addresses.

