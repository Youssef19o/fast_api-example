# FastAPI Campaigns API

A small REST API built with **FastAPI** and **SQLModel**, demonstrating CRUD operations and offset/limit pagination on a `Campaign` resource.

Built as a hands-on practice project for backend/integration engineering — covering REST API design, pagination, and clean endpoint structure.

## Features

- Full CRUD for campaigns (`Create`, `Read`, `Update`, `Delete`)
- Offset/limit pagination with computed `next` and `previous` links
- Response models using generics (`Response[T]`, `ResponseList[T]`) for consistent API shapes
- SQLite database via SQLModel (auto-created on startup, seeded with sample data)
- Auto-generated interactive docs via FastAPI's built-in Swagger UI

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLModel](https://sqlmodel.tiangolo.com/) (SQLAlchemy + Pydantic)
- SQLite
- Uvicorn (ASGI server)

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/Youssef19o/fast_api-example.git
cd fast_api-example
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the development server

```bash
fastapi dev main.py
```

The API will be available at `http://127.0.0.1:8000`, with interactive docs at `http://127.0.0.1:8000/api/v1/docs` (adjust for your `root_path` if changed).

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/campaigns` | List campaigns (paginated) |
| GET | `/campaigns/{id}` | Get a single campaign by ID |
| POST | `/campaigns` | Create a new campaign |
| PUT | `/campaigns/{id}` | Update an existing campaign |
| DELETE | `/campaigns/{id}` | Delete a campaign |

### Pagination

`GET /campaigns` supports `page` and `page_size` query parameters:

```
GET /api/v1/campaigns?page=2&page_size=5
```

Example response:

```json
{
  "count": 48,
  "next": "http://127.0.0.1:8000/api/v1/campaigns?page=3&page_size=5",
  "previous": "http://127.0.0.1:8000/api/v1/campaigns?page=1&page_size=5",
  "campaigns": [
    {
      "name": "white friday",
      "due_date": "2026-07-04T21:20:00.408000",
      "campaign_id": 7,
      "created_at": "2026-07-04T21:20:43.035398"
    }
  ]
}
```

## Roadmap / Next Steps

- [ ] Add pytest-based test suite for endpoints and pagination edge cases
- [ ] Add rate limiting / retry handling for outbound requests
- [ ] Add OAuth2 client flow example for authenticated integrations
- [ ] Add SCIM 2.0 example endpoint (identity provisioning)

## License

This project is for learning/demonstration purposes.
