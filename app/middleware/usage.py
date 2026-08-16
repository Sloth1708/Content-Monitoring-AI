import time
import uuid
from datetime import datetime, timezone
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.services.usage_tracker import get_usage_tracker

EXCLUDE_PATHS = {"/docs", "/redoc", "/openapi.json", "/favicon.ico"}

class ApiUsageMiddleware(BaseHTTPMiddleware):
    """
    Middleware that captures request metadata, execution time, and status code,
    persisting them to api_usage_history.json.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        path = request.url.path
        if path in EXCLUDE_PATHS or path.startswith("/history"):
            # Avoid recursive logging of history endpoints and documentation
            return await call_next(request)

        # Generate or capture request_id
        request_id = getattr(request.state, "request_id", f"req_{uuid.uuid4().hex}")
        request.state.request_id = request_id

        start_time = time.perf_counter()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
            return response
        except Exception as exc:
            status_code = 500
            raise exc
        finally:
            execution_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
            timestamp = datetime.now(timezone.utc).isoformat()
            client_ip = request.client.host if request.client else "unknown"
            
            # Fetch custom usage details attached by endpoint handlers (if any)
            details = getattr(request.state, "usage_details", {})

            entry = {
                "id": request_id,
                "timestamp": timestamp,
                "endpoint": path,
                "method": request.method,
                "status_code": status_code,
                "execution_time_ms": execution_time_ms,
                "client_ip": client_ip,
                "details": details,
            }

            # Asynchronously record to history JSON file
            try:
                tracker = get_usage_tracker()
                await tracker.record_request(entry)
            except Exception as e:
                # Middleware should never crash the application on log failure
                print(f"[ApiUsageMiddleware Error] Failed to log request history: {e}")
