# FastAPI Campaigns API

A small REST API built with **FastAPI** and **SQLModel**, demonstrating CRUD operations and cursor-based pagination on a `Campaign` resource.

Built as a hands-on practice project for backend/integration engineering — covering REST API design, pagination strategies, and clean endpoint structure.

## Features

- Full CRUD for campaigns (`Create`, `Read`, `Update`, `Delete`)
- **Cursor-based pagination** using a base64-encoded, opaque cursor (rather than offset/limit), which scales better for large or frequently-changing datasets
- Graceful handling of invalid/malformed cursors (returns `400 Bad Request` instead of crashing)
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
| GET | `/campaigns` | List campaigns (cursor-paginated) |
| GET | `/campaigns/{id}` | Get a single campaign by ID |
| POST | `/campaigns` | Create a new campaign |
| PUT | `/campaigns/{id}` | Update an existing campaign |
| DELETE | `/campaigns/{id}` | Delete a campaign |

### Pagination

`GET /campaigns` supports `cursor` and `limit` query parameters:

```
GET /api/v1/campaigns?limit=20
```

The response includes a `next` field — a ready-to-use URL containing an encoded cursor pointing to the next page. Clients should not construct cursors manually; they should follow the `next` link returned by the API. When there are no more results, `next` is `null`.

Example response:

```json
{
  "next": "http://127.0.0.1:8000/api/v1/campaigns?cursor=eyJpZCI6IDIwfQ%3D%3D&limit=20",
  "campaigns": [
    {
      "campaign_id": 1,
      "name": "summer launch",
      "due_date": "2026-07-04T21:20:00.408000",
      "created_at": "2026-07-04T21:20:43.035398"
    }
  ]
}
```

**How the cursor works:** each cursor is a base64-encoded JSON object (`{"id": <campaign_id>}`) representing the last item on the current page. The next request fetches records with an ID greater than that cursor. If an invalid or tampered cursor is provided, the API returns a `400 Bad Request` rather than failing with a server error.

**Known limitation:** this implementation supports forward (`next`) pagination only. Backward (`previous`) pagination is not yet implemented, since reversing a cursor-based approach requires additional bookkeeping (e.g. storing both boundaries or using a doubly-encoded cursor).

## Roadmap / Next Steps

- [ ] Add `previous` cursor support for backward pagination
- [ ] Add pytest-based test suite for endpoints and pagination edge cases (including invalid cursor, empty page, last page)
- [ ] Add rate limiting / retry handling for outbound requests
- [ ] Add OAuth2 client flow example for authenticated integrations
- [ ] Add SCIM 2.0 example endpoint (identity provisioning)

## License

This project is for learning/demonstration purposes.
