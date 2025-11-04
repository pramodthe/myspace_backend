from sqlalchemy.orm import Session
from database import AudioGeneration
from models import AudioGenerationData
import os
import uuid
import tempfile
import requests
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

class AudioService:
    
    @staticmethod
    def create_audio_record(db: Session, lyrics: str, prompt: str, model: str, 
                          replicate_url: str, file_path: str, file_size: int) -> AudioGeneration:
        """Create a new audio generation record"""
        file_id = str(uuid.uuid4())
        
        audio_record = AudioGeneration(
            file_id=file_id,
            lyrics=lyrics,
            prompt=prompt,
            model=model,
            file_path=file_path,
            file_size=file_size,
            replicate_url=replicate_url,
            status="completed"
        )
        
        db.add(audio_record)
        db.commit()
        db.refresh(audio_record)
        
        return audio_record
    
    @staticmethod
    def get_audio_by_file_id(db: Session, file_id: str) -> Optional[AudioGeneration]:
        """Get audio record by file_id"""
        return db.query(AudioGeneration).filter(
            AudioGeneration.file_id == file_id,
            AudioGeneration.is_active == True
        ).first()
    
    @staticmethod
    def get_all_audio_files(db: Session, skip: int = 0, limit: int = 50) -> List[AudioGeneration]:
        """Get all audio files with pagination"""
        return db.query(AudioGeneration).filter(
            AudioGeneration.is_active == True
        ).order_by(AudioGeneration.created_at.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_audio_count(db: Session) -> int:
        """Get total count of audio files"""
        return db.query(AudioGeneration).filter(AudioGeneration.is_active == True).count()
    
    @staticmethod
    def increment_download_count(db: Session, file_id: str):
        """Increment download count for an audio file"""
        audio_record = AudioService.get_audio_by_file_id(db, file_id)
        if audio_record:
            audio_record.downloaded_count += 1
            db.commit()
    
    @staticmethod
    def delete_audio_file(db: Session, file_id: str) -> bool:
        """Soft delete an audio file"""
        audio_record = AudioService.get_audio_by_file_id(db, file_id)
        if audio_record:
            audio_record.is_active = False
            db.commit()
            
            # Also delete the physical file
            if os.path.exists(audio_record.file_path):
                try:
                    os.unlink(audio_record.file_path)
                    logger.info(f"Deleted physical file: {audio_record.file_path}")
                except Exception as e:
                    logger.error(f"Error deleting physical file: {e}")
            
            return True
        return False
    
    @staticmethod
    def get_storage_stats(db: Session) -> dict:
        """Get storage statistics"""
        total_generations = db.query(AudioGeneration).filter(AudioGeneration.is_active == True).count()
        total_downloads = db.query(AudioGeneration.downloaded_count).filter(AudioGeneration.is_active == True).scalar() or 0
        
        # Calculate total storage used
        total_size = db.query(AudioGeneration.file_size).filter(
            AudioGeneration.is_active == True,
            AudioGeneration.file_size.isnot(None)
        ).all()
        
        storage_used_bytes = sum([size[0] for size in total_size if size[0]])
        storage_used_mb = storage_used_bytes / (1024 * 1024)
        
        # Get recent generations
        recent_generations = db.query(AudioGeneration).filter(
            AudioGeneration.is_active == True
        ).order_by(AudioGeneration.created_at.desc()).limit(5).all()
        
        return {
            "total_generations": total_generations,
            "total_downloads": total_downloads,
            "storage_used_mb": round(storage_used_mb, 2),
            "recent_generations": recent_generations
        }
    
    @staticmethod
    def download_and_save_audio(replicate_url: str) -> tuple[str, int]:
        """Download audio from Replicate and save locally"""
        # Download audio file
        response = requests.get(replicate_url)
        response.raise_for_status()
        
        # Create audio directory if it doesn't exist
        audio_dir = "audio_files"
        os.makedirs(audio_dir, exist_ok=True)
        
        # Save to permanent file
        file_id = str(uuid.uuid4())
        file_path = os.path.join(audio_dir, f"audio_{file_id}.mp3")
        
        with open(file_path, "wb") as f:
            f.write(response.content)
        
        file_size = len(response.content)
        logger.info(f"Saved audio file: {file_path} ({file_size} bytes)")
        
        return file_path, file_size