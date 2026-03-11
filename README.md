# UdaTracker — Order Management System

An Order Tracking service built with **Flask** and **Test-Driven Development (TDD)** for the Udacity AI-Powered Software Engineer Nanodegree.

## Features Implemented
* **CRUD API**: Full support for creating, retrieving, updating status, and deleting orders (`POST`, `GET`, `PUT`, `DELETE`).
* **Advanced Filtering**: Ability to list multiple orders and apply simultaneous filters via query parameters (`?status=` and `?customer_id=`).
* **OpenAPI Documentation**: Interactive API visual documentation available at `/apidocs` automatically generated using Flasgger.
* **Production-Ready Docker**: Project deployment containerized with `Dockerfile` and `compose.yaml` using **Gunicorn** with multiple workers to handle concurrent requests.
* **Rigorous Testing**: 35 unit and integration tests passing successfully, covering happy paths to edge cases (expected errors, duplicate IDs, malformed payloads), with standardized enum handling using `http.HTTPStatus` in Flask.

## Application Structure

```
.
├── backend
│   ├── __init__.py
│   ├── app.py                  # Flask API endpoints
│   ├── in_memory_storage.py    # In-memory data store
│   ├── order_tracker.py        # Core business logic
│   ├── requirements.txt
│   └── tests
│       ├── __init__.py
│       ├── test_api.py             # Integration tests (provided)
│       └── test_order_tracker.py   # Unit tests (authored)
├── frontend
│   ├── css/style.css
│   ├── index.html
│   └── js/script.js
├── pytest.ini
└── README.md
```

## Running the Application

There are two ways to run the application. The fastest and recommended way is using Docker Compose.

### Method 1: Docker Compose (Fastest)

Ensure you have Docker and Docker Compose installed. To start the application with a production-ready Gunicorn server:

```bash
# Build the image and start the container in background
docker compose up -d --build
```

Then open [http://localhost:3200](http://localhost:3200) in your browser. 
You can also view the interactive OpenAPI (Swagger) documentation at [http://localhost:3200/apidocs](http://localhost:3200/apidocs).

To stop the application, run `docker compose down`.

### Method 2: Manual Python Environment

It is recommended to isolate your dependencies using a Virtual Environment.

```bash
# Create a virtual environment
python -m venv .venv

# Activate it (Mac/Linux)
source .venv/bin/activate
# Activate it (Windows)
# .venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt

# Run tests (choose one)
python -m pytest -v               # Run all tests
python -m pytest -m unit          # Run only unit tests
python -m pytest -m integration   # Run only integration tests

# Start the development server
python -m backend.app
```
Then open [http://localhost:3200](http://localhost:3200).

## Reflection

- **Separation of concerns**: Keeping the `OrderTracker` class independent from Flask made it easy to unit-test all business logic with mocks, without needing HTTP fixtures. This clean boundary also means I could swap `InMemoryStorage` for a database-backed implementation without touching the API layer.
- **Validation-first design**: Every public method in `OrderTracker` validates its inputs before doing any work (empty IDs, invalid status, non-positive quantities). This "fail fast" approach caught bugs early — for example, the integration test that sends a custom `status` in the POST body only passed once `add_order` explicitly accepted and validated the optional `status` parameter.
- **Testing insight**: While writing the duplicate-ID unit test I initially forgot to configure `mock_storage.get_order` to return an existing order, so the test was passing for the wrong reason. This reinforced the importance of making tests fail first (Red phase) to confirm they're actually testing the right behavior.
- **Next-step improvements**: While basic validation is manually handled in the core logic, introducing a library like Pydantic or Marshmallow would enforce strict request body schemas systematically at the API level. Beyond that, switching from `InMemoryStorage` to SQLite or PostgreSQL with SQLAlchemy would make order data persistent across restarts, which is essential for any real deployment.
