import os
import json
import asyncio
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from functools import lru_cache

HISTORY_FILE_PATH = os.getenv("API_USAGE_FILE", "api_usage_history.json")

class UsageTrackerService:
    """
    Thread-safe service for persiting API usage history and calculating summary metrics in a JSON file.
    """

    def __init__(self, file_path: str = HISTORY_FILE_PATH):
        self.file_path = file_path
        self._lock = asyncio.Lock()
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self.file_path):
            initial_data = {
                "stats": {
                    "total_requests": 0,
                    "successful_requests": 0,
                    "failed_requests": 0,
                    "average_latency_ms": 0.0,
                    "label_counts": {},
                    "last_updated": None
                },
                "history": []
            }
            dir_name = os.path.dirname(self.file_path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(initial_data, f, indent=2)

    def _read_data(self) -> Dict[str, Any]:
        self._ensure_file_exists()
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, dict):
                    raise ValueError("Invalid format")
                if "history" not in data:
                    data["history"] = []
                if "stats" not in data:
                    data["stats"] = {}
                return data
        except (json.JSONDecodeError, ValueError, OSError):
            return {
                "stats": {
                    "total_requests": 0,
                    "successful_requests": 0,
                    "failed_requests": 0,
                    "average_latency_ms": 0.0,
                    "label_counts": {},
                    "last_updated": None
                },
                "history": []
            }

    def _recalculate_stats(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        total = len(history)
        if total == 0:
            return {
                "total_requests": 0,
                "successful_requests": 0,
                "failed_requests": 0,
                "average_latency_ms": 0.0,
                "label_counts": {},
                "last_updated": datetime.now(timezone.utc).isoformat()
            }

        successful = sum(1 for entry in history if 200 <= entry.get("status_code", 0) < 300)
        failed = total - successful
        total_latency = sum(entry.get("execution_time_ms", 0.0) for entry in history)
        avg_latency = round(total_latency / total, 2)

        label_counts = {}
        for entry in history:
            details = entry.get("details", {})
            if isinstance(details, dict) and "label" in details:
                label = details["label"]
                label_counts[label] = label_counts.get(label, 0) + 1

        last_updated = datetime.now(timezone.utc).isoformat()

        return {
            "total_requests": total,
            "successful_requests": successful,
            "failed_requests": failed,
            "average_latency_ms": avg_latency,
            "label_counts": label_counts,
            "last_updated": last_updated
        }

    async def record_request(self, entry: Dict[str, Any]) -> None:
        async with self._lock:
            data = self._read_data()
            data["history"].append(entry)
            data["stats"] = self._recalculate_stats(data["history"])

            # Write back to JSON file
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

    async def get_history(self, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        async with self._lock:
            data = self._read_data()
            history = data.get("history", [])
            # Return standard reverse chronological (newest first)
            reversed_history = list(reversed(history))
            paginated = reversed_history[offset : offset + limit]
            return {
                "total": len(history),
                "limit": limit,
                "offset": offset,
                "history": paginated
            }

    async def get_stats(self) -> Dict[str, Any]:
        async with self._lock:
            data = self._read_data()
            stats = data.get("stats", {})
            # Ensure label_counts field exists
            if "label_counts" not in stats:
                stats["label_counts"] = {}
            return stats

    async def clear_history(self) -> None:
        async with self._lock:
            data = {
                "stats": {
                    "total_requests": 0,
                    "successful_requests": 0,
                    "failed_requests": 0,
                    "average_latency_ms": 0.0,
                    "label_counts": {},
                    "last_updated": datetime.now(timezone.utc).isoformat()
                },
                "history": []
            }
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

@lru_cache(maxsize=1)
def get_usage_tracker() -> UsageTrackerService:
    return UsageTrackerService()
