"""File-based storage for sessions, jobs, and photos."""
import json
import os
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from core.models import UserSession, PhotoJob


class Storage:
    """Thread-safe file-based storage.
    
    Stores sessions, jobs, and photo files on local filesystem.
    MVP implementation - can be swapped for S3/Redis later.
    """
    
    def __init__(self, base_dir: str = "./data"):
        """Initialize storage directories.
        
        Args:
            base_dir: Root directory for all stored data.
        """
        self.base_dir = Path(base_dir)
        self.photos_dir = self.base_dir / "photos"
        self.sessions_dir = self.base_dir / "sessions"
        self.jobs_dir = self.base_dir / "jobs"
        self.limits_dir = self.base_dir / "limits"
        
        # Create directories
        for d in [self.photos_dir, self.sessions_dir, self.jobs_dir, self.limits_dir]:
            d.mkdir(parents=True, exist_ok=True)
        
        self._lock = threading.Lock()
    
    def save_session(self, session: UserSession) -> None:
        """Save user session to JSON file."""
        with self._lock:
            session.updated_at = datetime.utcnow()
            path = self.sessions_dir / f"{session.user_id}.json"
            with open(path, "w", encoding="utf-8") as f:
                json.dump(session.model_dump(mode="json"), f, ensure_ascii=False, indent=2)
    
    def get_session(self, user_id: int) -> Optional[UserSession]:
        """Load user session from JSON file.
        
        Returns:
            UserSession or None if not found.
        """
        path = self.sessions_dir / f"{user_id}.json"
        if not path.exists():
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Convert string lang/state back to enums
            from core.models import BotLanguage, SessionState
            data["lang"] = BotLanguage(data.get("lang", "ru"))
            data["state"] = SessionState(data.get("state", "start"))
            return UserSession(**data)
        except (json.JSONDecodeError, ValueError, KeyError):
            return None
    
    def save_job(self, job: PhotoJob) -> None:
        """Save photo job to JSON file."""
        with self._lock:
            path = self.jobs_dir / f"{job.job_id}.json"
            with open(path, "w", encoding="utf-8") as f:
                json.dump(job.model_dump(mode="json"), f, ensure_ascii=False, indent=2, default=str)
    
    def get_job(self, job_id: str) -> Optional[PhotoJob]:
        """Load photo job from JSON file.
        
        Returns:
            PhotoJob or None if not found.
        """
        path = self.jobs_dir / f"{job_id}.json"
        if not path.exists():
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            from core.models import BotLanguage
            data["lang"] = BotLanguage(data.get("lang", "ru"))
            return PhotoJob(**data)
        except (json.JSONDecodeError, ValueError, KeyError):
            return None
    
    def save_file(self, job_id: str, filename: str, data: bytes) -> str:
        """Save binary file for a job.
        
        Args:
            job_id: Job ID for directory organization.
            filename: Name of the file.
            data: Binary file content.
            
        Returns:
            Absolute path to saved file.
        """
        with self._lock:
            job_dir = self.photos_dir / job_id
            job_dir.mkdir(parents=True, exist_ok=True)
            path = job_dir / filename
            with open(path, "wb") as f:
                f.write(data)
            return str(path.absolute())
    
    def get_file_path(self, job_id: str, filename: str) -> str:
        """Get absolute path to a job file."""
        return str((self.photos_dir / job_id / filename).absolute())
    
    def file_exists(self, job_id: str, filename: str) -> bool:
        """Check if a job file exists."""
        return (self.photos_dir / job_id / filename).exists()
    
    def read_file(self, job_id: str, filename: str) -> Optional[bytes]:
        """Read binary file for a job.
        
        Returns:
            File bytes or None if not found.
        """
        path = self.photos_dir / job_id / filename
        if not path.exists():
            return None
        with open(path, "rb") as f:
            return f.read()
    
    def delete_old_files(self, max_age_hours: int = 24) -> int:
        """Delete files older than specified hours.
        
        Args:
            max_age_hours: Maximum age in hours.
            
        Returns:
            Number of deleted files.
        """
        cutoff = datetime.utcnow() - timedelta(hours=max_age_hours)
        deleted = 0
        
        with self._lock:
            # Clean old photo files
            if self.photos_dir.exists():
                for job_dir in self.photos_dir.iterdir():
                    if job_dir.is_dir():
                        for f in job_dir.iterdir():
                            try:
                                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                                if mtime < cutoff:
                                    f.unlink()
                                    deleted += 1
                            except OSError:
                                pass
                        # Remove empty directories
                        try:
                            job_dir.rmdir()
                        except OSError:
                            pass
            
            # Clean old sessions
            if self.sessions_dir.exists():
                for f in self.sessions_dir.iterdir():
                    try:
                        mtime = datetime.fromtimestamp(f.stat().st_mtime)
                        if mtime < cutoff:
                            f.unlink()
                            deleted += 1
                    except OSError:
                        pass
            
            # Clean old jobs
            if self.jobs_dir.exists():
                for f in self.jobs_dir.iterdir():
                    try:
                        mtime = datetime.fromtimestamp(f.stat().st_mtime)
                        if mtime < cutoff:
                            f.unlink()
                            deleted += 1
                    except OSError:
                        pass
        
        return deleted
