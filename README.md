# Enterprise Content Safety API

A standalone FastAPI wrapper around the image-classification inference flow from `Enterprise Content Safety.ipynb` with automated API usage history and metrics persistence.

## Features

- **NSFW / Image Content Moderation**: Uses Hugging Face Transformers (`strangerguardhf/nsfw-image-detection`) with `AutoImageProcessor` and `AutoModelForImageClassification`.
- **API History & Usage Persistence**: Automatically records request history, execution latency, status codes, and prediction metrics to a JSON storage file (`api_usage_history.json`).
- **Usage Statistics & History API**: Provides dedicated endpoints (`GET /v1/history`, `GET /v1/history/stats`, `DELETE /v1/history`) to query and manage usage data.
- **Clean PyTest Suite**: Comprehensive automated test coverage for health, moderation, history logging, and dataset integration.

## Project Structure

```text
enterprise-content-safety-api/
├── app/
│   ├── main.py
│   ├── api/routes/
│   │   ├── health.py
│   │   ├── history.py
│   │   └── moderation.py
│   ├── middleware/
│   │   └── usage.py
│   ├── schemas/
│   │   ├── history.py
│   │   └── moderation.py
│   └── services/
│       ├── content_safety.py
│       └── usage_tracker.py
├── tests/
│   ├── test_health.py
│   ├── test_history.py
│   ├── test_dataset.py
│   └── test_moderation.py
├── api_usage_history.json
├── app.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Run Locally

Python 3.11 is recommended.

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the API server:

```bash
uvicorn app.main:app --reload
```

Interactive API documentation (Swagger UI):

```text
http://localhost:8000/docs
```

## Running Tests

Run all unit and integration tests using `pytest`:

```bash
python -m pytest
```

---

## API Endpoints

### 1. Health Check

```http
GET /health
```

Example response:

```json
{
  "status": "ok",
  "model": {
    "id": "strangerguardhf/nsfw-image-detection",
    "loaded": true,
    "device": "cpu"
  }
}
```

### 2. Moderate Image

```http
POST /v1/moderate/image
Content-Type: multipart/form-data
```

Form field: `image=<file>`

Example with curl:

```bash
curl -X POST "http://localhost:8000/v1/moderate/image" \
  -F "image=@sample.jpg"
```

Example response:

```json
{
  "success": true,
  "request_id": "req_a1b2c3d4e5f6...",
  "result": {
    "label": "neutral"
  }
}
```

### 3. API Usage History

```http
GET /v1/history?limit=100&offset=0
```

Returns paginated list of recorded API calls logged to `api_usage_history.json`.

Example response:

```json
{
  "success": true,
  "total": 12,
  "limit": 100,
  "offset": 0,
  "history": [
    {
      "id": "req_a1b2c3d4e5f6...",
      "timestamp": "2026-08-15T20:28:00+00:00",
      "endpoint": "/v1/moderate/image",
      "method": "POST",
      "status_code": 200,
      "execution_time_ms": 142.5,
      "client_ip": "127.0.0.1",
      "details": {
        "filename": "sample.jpg",
        "content_type": "image/jpeg",
        "file_size_bytes": 45201,
        "label": "neutral"
      }
    }
  ]
}
```

### 4. API Usage Statistics

```http
GET /v1/history/stats
```

Returns aggregate statistics across all API requests.

Example response:

```json
{
  "success": true,
  "stats": {
    "total_requests": 12,
    "successful_requests": 12,
    "failed_requests": 0,
    "average_latency_ms": 135.2,
    "label_counts": {
      "neutral": 8,
      "sexy": 4
    },
    "last_updated": "2026-08-15T20:28:00+00:00"
  }
}
```

### 5. Clear API History

```http
DELETE /v1/history
```

Resets the recorded history array and statistics in `api_usage_history.json`.

---

## Docker Support

Build Docker image:

```bash
docker build -t enterprise-content-safety-api .
```

Run container:

```bash
docker run --rm -p 8000:8000 enterprise-content-safety-api
```

Or using Docker Compose:

```bash
docker compose up --build
```
