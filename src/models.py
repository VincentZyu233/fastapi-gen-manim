from pydantic import BaseModel, Field
from typing import Optional, Literal

class RenderRequest(BaseModel):
    code: str
    format: Literal["gif", "mp4", "png"] = "gif"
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
