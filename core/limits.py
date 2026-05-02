"""Limit manager for free previews and paid users."""
import json
import os
import threading
from pathlib import Path
from typing import Dict

from core.storage import Storage


class LimitManager:
    """Manages user limits for free previews.
    
    Each user gets FREE_PREVIEWS free attempts before requiring payment.
    """
    
    def __init__(self, storage: Storage, free_previews: int = 1):
        """Initialize limit manager.
        
        Args:
            storage: Storage instance.
            free_previews: Number of free previews allowed.
        """
        self.storage = storage
        self.limits_dir = storage.limits_dir
        self.free_previews = free_previews
        self._lock = threading.Lock()
    
    def _get_limit_file(self, user_id: int) -> Path:
        """Get path to user's limit file."""
        return self.limits_dir / f"{user_id}.json"
    
    def _read_limit_data(self, user_id: int) -> Dict:
        """Read limit data for a user."""
        path = self._get_limit_file(user_id)
        if not path.exists():
            return {"used_previews": 0, "has_paid": False}
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {"used_previews": 0, "has_paid": False}
    
    def _write_limit_data(self, user_id: int, data: Dict) -> None:
        """Write limit data for a user."""
        path = self._get_limit_file(user_id)
        with self._lock:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
    
    def can_use_free_preview(self, user_id: int) -> bool:
        """Check if user has free previews remaining.
        
        Returns:
            True if user can use a free preview.
        """
        if self.is_paid_user(user_id):
            return True
        data = self._read_limit_data(user_id)
        return data.get("used_previews", 0) < self.free_previews
    
    def use_free_preview(self, user_id: int) -> None:
        """Record usage of a free preview."""
        data = self._read_limit_data(user_id)
        data["used_previews"] = data.get("used_previews", 0) + 1
        self._write_limit_data(user_id, data)
    
    def is_paid_user(self, user_id: int) -> bool:
        """Check if user has made at least one payment.
        
        Returns:
            True if user has paid.
        """
        data = self._read_limit_data(user_id)
        return data.get("has_paid", False)
    
    def mark_paid(self, user_id: int) -> None:
        """Mark user as having completed a payment."""
        data = self._read_limit_data(user_id)
        data["has_paid"] = True
        self._write_limit_data(user_id, data)
    
    def get_remaining_previews(self, user_id: int) -> int:
        """Get number of remaining free previews.
        
        Returns:
            Number of free previews left (0+).
        """
        if self.is_paid_user(user_id):
            return 999  # Unlimited for paid users
        data = self._read_limit_data(user_id)
        used = data.get("used_previews", 0)
        return max(0, self.free_previews - used)
