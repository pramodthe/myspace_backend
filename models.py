from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Request models
class AudioGenerationRequest(BaseModel):
    lyrics: str
    prompt: str
    model: Optional[str] = "minimax/music-1.5"

class LyricsGenerationRequest(BaseModel):
    topic: str  # Song name or main topic
    description: Optional[str] = ""  # Additional description or context

# Response models
class AudioResponse(BaseModel):
    success: bool
    message: str
    audio_url: Optional[str] = None
    file_id: Optional[str] = None
    audio_data: Optional['AudioGenerationData'] = None

class AudioGenerationData(BaseModel):
    id: int
    file_id: str
    lyrics: str
    prompt: str
    model: str
    file_size: Optional[int] = None
    status: str
    created_at: datetime
    downloaded_count: int
    
    class Config:
        from_attributes = True

class AudioListResponse(BaseModel):
    success: bool
    message: str
    total: int
    audio_files: List[AudioGenerationData]

class AudioStatsResponse(BaseModel):
    success: bool
    total_generations: int
    total_downloads: int
    storage_used_mb: float
    recent_generations: List[AudioGenerationData]

class LyricsResponse(BaseModel):
    success: bool
    message: str
    lyrics: Optional[str] = None
    word_count: Optional[int] = None
    character_count: Optional[int] = None

class LyricsThemesResponse(BaseModel):
    success: bool
    message: str
    themes: List[str]