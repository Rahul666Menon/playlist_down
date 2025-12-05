from pydantic import BaseModel
from typing import Optional

class PlaylistRequest(BaseModel):
    url: str

class JobResponse(BaseModel):
    task_id: str

class JobStatus(BaseModel):
    task_id: str
    status: str
    progress: int
    total: int
    current_song: Optional[str] = None
    download_url: Optional[str] = None
    error: Optional[str] = None