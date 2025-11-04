from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import replicate
import os
import logging

# Import our modules
from database import create_tables, get_db
from models import (
    AudioGenerationRequest, AudioResponse, AudioListResponse, 
    AudioStatsResponse, AudioGenerationData, LyricsGenerationRequest,
    LyricsResponse, LyricsThemesResponse
)
from audio_service import AudioService
from lyrics_service import lyrics_service
from config import settings

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
create_tables()

app = FastAPI(title=settings.API_TITLE, version=settings.API_VERSION)

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "My Space Audio API is running!"}

@app.post("/generate-audio", response_model=AudioResponse)
async def generate_audio(request: AudioGenerationRequest, db: Session = Depends(get_db)):
    """
    Generate audio using Replicate AI models and store in database
    """
    try:
        # Check if REPLICATE_API_TOKEN is set
        if not settings.REPLICATE_API_TOKEN:
            raise HTTPException(
                status_code=500, 
                detail="REPLICATE_API_TOKEN environment variable not set"
            )
        
        # Validate lyrics length for Minimax model
        if request.model == "minimax/music-1.5":
            lyrics_length = len(request.lyrics)
            if lyrics_length < 10:
                raise HTTPException(
                    status_code=400,
                    detail=f"Lyrics must be at least 10 characters long. Current length: {lyrics_length}"
                )
            if lyrics_length > 600:
                raise HTTPException(
                    status_code=400,
                    detail=f"Lyrics must be no more than 600 characters long. Current length: {lyrics_length}"
                )
        
        # Generate audio using Replicate
        logger.info(f"Generating audio with model: {request.model}")
        logger.info(f"Input - lyrics: {request.lyrics[:50]}...")
        logger.info(f"Input - prompt: {request.prompt}")
        
        output = replicate.run(
            request.model,
            input={
                "lyrics": request.lyrics,
                "prompt": request.prompt
            }
        )
        
        logger.info(f"Replicate output type: {type(output)}")
        logger.info(f"Replicate output: {output}")
        
        # Handle different output types from different models
        if isinstance(output, str):
            replicate_url = output
        elif hasattr(output, 'url'):
            if callable(getattr(output, 'url')):
                replicate_url = output.url()
            else:
                replicate_url = output.url
        else:
            replicate_url = str(output)
        
        # Download and save audio file permanently
        file_path, file_size = AudioService.download_and_save_audio(replicate_url)
        
        # Create database record
        audio_record = AudioService.create_audio_record(
            db=db,
            lyrics=request.lyrics,
            prompt=request.prompt,
            model=request.model,
            replicate_url=replicate_url,
            file_path=file_path,
            file_size=file_size
        )
        
        # Convert to response model
        audio_data = AudioGenerationData.from_orm(audio_record)
        
        return AudioResponse(
            success=True,
            message="Audio generated and saved successfully",
            audio_url=f"/download-audio/{audio_record.file_id}",
            file_id=audio_record.file_id,
            audio_data=audio_data
        )
            
    except Exception as e:
        logger.error(f"Error in generate_audio: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error generating audio: {str(e)}")

@app.get("/download-audio/{file_id}")
async def download_audio(file_id: str, db: Session = Depends(get_db)):
    """
    Download generated audio file
    """
    audio_record = AudioService.get_audio_by_file_id(db, file_id)
    
    if not audio_record:
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    if not os.path.exists(audio_record.file_path):
        raise HTTPException(status_code=404, detail="Audio file no longer exists on disk")
    
    # Increment download count
    AudioService.increment_download_count(db, file_id)
    
    return FileResponse(
        audio_record.file_path,
        media_type="audio/mpeg",
        filename=f"generated_audio_{file_id}.mp3"
    )

@app.delete("/delete-audio/{file_id}")
async def delete_audio(file_id: str, db: Session = Depends(get_db)):
    """
    Delete audio file and record
    """
    success = AudioService.delete_audio_file(db, file_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    return {"success": True, "message": "Audio file deleted successfully"}

@app.get("/audio-files", response_model=AudioListResponse)
async def get_audio_files(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """
    Get list of all audio files with pagination
    """
    audio_files = AudioService.get_all_audio_files(db, skip=skip, limit=limit)
    total = AudioService.get_audio_count(db)
    
    audio_data = [AudioGenerationData.from_orm(audio) for audio in audio_files]
    
    return AudioListResponse(
        success=True,
        message=f"Retrieved {len(audio_files)} audio files",
        total=total,
        audio_files=audio_data
    )

@app.get("/audio-stats", response_model=AudioStatsResponse)
async def get_audio_stats(db: Session = Depends(get_db)):
    """
    Get audio generation statistics
    """
    stats = AudioService.get_storage_stats(db)
    
    recent_data = [AudioGenerationData.from_orm(audio) for audio in stats["recent_generations"]]
    
    return AudioStatsResponse(
        success=True,
        total_generations=stats["total_generations"],
        total_downloads=stats["total_downloads"],
        storage_used_mb=stats["storage_used_mb"],
        recent_generations=recent_data
    )

@app.get("/audio-details/{file_id}")
async def get_audio_details(file_id: str, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific audio file
    """
    audio_record = AudioService.get_audio_by_file_id(db, file_id)
    
    if not audio_record:
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    audio_data = AudioGenerationData.from_orm(audio_record)
    
    return {
        "success": True,
        "audio_data": audio_data,
        "download_url": f"/download-audio/{file_id}",
        "file_exists": os.path.exists(audio_record.file_path)
    }

@app.post("/generate-lyrics", response_model=LyricsResponse)
async def generate_lyrics(request: LyricsGenerationRequest):
    """
    Generate song lyrics using Gemini AI
    """
    try:
        # Check if GEMINI_API_KEY is set
        if not settings.GEMINI_API_KEY:
            raise HTTPException(
                status_code=500,
                detail="GEMINI_API_KEY environment variable not set"
            )
        
        # Generate lyrics using Gemini
        logger.info(f"Generating lyrics for topic: {request.topic}")
        
        lyrics = lyrics_service.generate_lyrics(
            topic=request.topic,
            description=request.description
        )
        
        # Calculate metrics
        word_count = len(lyrics.split())
        character_count = len(lyrics)
        
        return LyricsResponse(
            success=True,
            message="Lyrics generated successfully",
            lyrics=lyrics,
            word_count=word_count,
            character_count=character_count
        )
        
    except Exception as e:
        logger.error(f"Error in generate_lyrics: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error generating lyrics: {str(e)}")

@app.get("/lyrics-themes", response_model=LyricsThemesResponse)
async def get_lyrics_themes(genre: str = ""):
    """
    Get suggested themes for lyrics generation
    """
    try:
        themes = lyrics_service.suggest_lyrics_themes(genre=genre)
        
        return LyricsThemesResponse(
            success=True,
            message=f"Retrieved {len(themes)} theme suggestions",
            themes=themes
        )
        
    except Exception as e:
        logger.error(f"Error getting lyrics themes: {str(e)}", exc_info=True)
        return LyricsThemesResponse(
            success=True,
            message="Using fallback themes",
            themes=[
                "Love and relationships",
                "Dreams and aspirations", 
                "Overcoming challenges",
                "Friendship and loyalty",
                "Adventure and exploration",
                "Self-discovery",
                "Nostalgia and memories",
                "Hope and inspiration"
            ]
        )

@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {"status": "healthy", "service": "My Space Audio API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)