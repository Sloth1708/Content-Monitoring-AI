from pydantic import BaseModel, Field

class ModerationResult(BaseModel):
    label: str = Field(..., description="Predicted model category.")

class ModerationResponse(BaseModel):
    success: bool
    request_id: str
    result: ModerationResult
