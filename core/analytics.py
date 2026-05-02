"""Simple analytics tracking via JSON Lines file."""
import json
import threading
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional

from core.storage import Storage


class Analytics:
    """Analytics tracker using JSON Lines format.
    
    Logs events to a .jsonl file and provides aggregation methods.
    """
    
    def __init__(self, storage: Storage):
        """Initialize analytics.
        
        Args:
            storage: Storage instance for file paths.
        """
        self.storage = storage
        self.log_path = Path(storage.base_dir) / "analytics.jsonl"
        self._lock = threading.Lock()
    
    def log_event(self, event_type: str, user_id: int, metadata: Optional[Dict] = None) -> None:
        """Log an analytics event.
        
        Args:
            event_type: Event type (upload, processing_start, processing_complete, payment, error).
            user_id: Telegram user ID.
            metadata: Optional additional data.
        """
        event = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "user_id": user_id,
            "metadata": metadata or {},
        }
        with self._lock:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(event, ensure_ascii=False) + "\n")
    
    def get_stats(self, period_hours: Optional[int] = None) -> Dict:
        """Get aggregated statistics.
        
        Args:
            period_hours: If set, only include events from last N hours.
            
        Returns:
            Dict with total_uploads, total_payments, total_errors, conversion_rate, avg_processing_seconds.
        """
        if not self.log_path.exists():
            return {
                "total_uploads": 0,
                "total_payments": 0,
                "total_errors": 0,
                "conversion_rate": 0.0,
                "avg_processing_seconds": 0.0,
            }
        
        cutoff = None
        if period_hours:
            cutoff = datetime.utcnow() - timedelta(hours=period_hours)
        
        uploads = 0
        payments = 0
        errors = 0
        processing_times = []
        
        try:
            with open(self.log_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    
                    # Time filter
                    if cutoff:
                        try:
                            ts = datetime.fromisoformat(event.get("timestamp", ""))
                            if ts < cutoff:
                                continue
                        except (ValueError, TypeError):
                            continue
                    
                    etype = event.get("event_type", "")
                    if etype == "upload":
                        uploads += 1
                    elif etype == "payment":
                        payments += 1
                    elif etype == "error":
                        errors += 1
                    elif etype == "processing_complete":
                        meta = event.get("metadata", {})
                        pt = meta.get("processing_time_seconds")
                        if pt is not None:
                            processing_times.append(float(pt))
        except OSError:
            pass
        
        conversion_rate = (payments / uploads * 100) if uploads > 0 else 0.0
        avg_processing = sum(processing_times) / len(processing_times) if processing_times else 0.0
        
        return {
            "total_uploads": uploads,
            "total_payments": payments,
            "total_errors": errors,
            "conversion_rate": round(conversion_rate, 2),
            "avg_processing_seconds": round(avg_processing, 2),
        }
