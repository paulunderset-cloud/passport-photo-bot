"""Core data models for the Passport Photo Bot."""
from datetime import datetime
from enum import Enum
from typing import Optional, Literal
from uuid import uuid4

from pydantic import BaseModel, Field


class BotLanguage(str, Enum):
    """Supported bot languages."""
    RU = "ru"
    EN = "en"


class SessionState(str, Enum):
    """User session states in the bot flow."""
    START = "start"
    INSTRUCTION = "instruction"
    SELECT_COUNTRY = "select_country"
    SELECT_DOCUMENT = "select_document"
    CONFIRM = "confirm"
    AWAIT_PHOTO = "await_photo"
    PROCESSING = "processing"
    PREVIEW = "preview"
    PAID = "paid"
    ERROR = "error"


class UserSession(BaseModel):
    """User session tracking the current state and selections."""
    
    user_id: int
    chat_id: int
    lang: BotLanguage = BotLanguage.RU
    state: SessionState = SessionState.START
    selected_country: Optional[str] = None
    selected_format: Optional[str] = None
    photos_uploaded: int = 0
    photos_paid: int = 0
    current_job_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    def update_state(self, new_state: SessionState) -> None:
        """Update session state and timestamp."""
        self.state = new_state
        self.updated_at = datetime.utcnow()


class PhotoJob(BaseModel):
    """A photo processing job."""
    
    job_id: str = Field(default_factory=lambda: str(uuid4()))
    user_id: int
    chat_id: int
    lang: BotLanguage = BotLanguage.RU
    status: Literal["pending", "processing", "completed", "failed"] = "pending"
    input_path: Optional[str] = None
    preview_path: Optional[str] = None
    final_path: Optional[str] = None
    pdf_path: Optional[str] = None
    format_key: str = ""
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    paid: bool = False
    
    def mark_completed(self) -> None:
        """Mark job as completed."""
        self.status = "completed"
        self.completed_at = datetime.utcnow()
    
    def mark_failed(self, error: str) -> None:
        """Mark job as failed with error message."""
        self.status = "failed"
        self.error_message = error
        self.completed_at = datetime.utcnow()
    
    def mark_paid(self) -> None:
        """Mark job as paid."""
        self.paid = True
