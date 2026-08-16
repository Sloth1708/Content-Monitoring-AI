from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class UsageEntry(BaseModel):
    id: str = Field(..., description="Unique request identifier")
    timestamp: str = Field(..., description="ISO-8601 UTC timestamp of request")
    endpoint: str = Field(..., description="Requested API endpoint path")
    method: str = Field(..., description="HTTP request method")
    status_code: int = Field(..., description="HTTP status code returned")
    execution_time_ms: float = Field(..., description="Response latency in milliseconds")
    client_ip: Optional[str] = Field(None, description="Client IP address")
    details: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional endpoint specific metrics/metadata")

class UsageStats(BaseModel):
    total_requests: int = Field(0, description="Total API requests logged")
    successful_requests: int = Field(0, description="Requests returning 2xx status code")
    failed_requests: int = Field(0, description="Requests returning non-2xx status code")
    average_latency_ms: float = Field(0.0, description="Average response latency across all requests")
    label_counts: Dict[str, int] = Field(default_factory=dict, description="Frequency count of predicted classification labels")
    last_updated: Optional[str] = Field(None, description="ISO-8601 UTC timestamp of last persistent update")

class HistoryResponse(BaseModel):
    success: bool = True
    total: int
    limit: int
    offset: int
    history: List[UsageEntry]

class StatsResponse(BaseModel):
    success: bool = True
    stats: UsageStats
