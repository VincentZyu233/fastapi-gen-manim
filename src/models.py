from pydantic import BaseModel
from typing import Optional

class RenderRequest(BaseModel):
    code: str
    format: Optional[str] = "gif" # Default to gif as requested
    quality: Optional[str] = "medium"

class RenderResponse(BaseModel):
    task_id: str
    status: str
    url: Optional[str] = None
    message: Optional[str] = None

class StatusResponse(BaseModel):
    task_id: str
    status: str  # processing, completed, failed
    progress: Optional[int] = None
    error: Optional[str] = None
    url: Optional[str] = None
