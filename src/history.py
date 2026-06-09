"""
Query history manager with persistent storage.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional


class QueryHistory:
    """Manages query execution history with file-based persistence."""

    HISTORY_DIR = os.path.expanduser("~/.dbpilot")
    HISTORY_FILE = os.path.join(HISTORY_DIR, "history.json")
    MAX_ENTRIES = 1000

    def __init__(self):
        self._entries: List[Dict[str, Any]] = []
        self._ensure_dir()
        self._load()

    def _ensure_dir(self):
        """Ensure history directory exists."""
        if not os.path.exists(self.HISTORY_DIR):
            os.makedirs(self.HISTORY_DIR, exist_ok=True)

    def _load(self):
        """Load history from disk."""
        if os.path.exists(self.HISTORY_FILE):
            try:
                with open(self.HISTORY_FILE, "r", encoding="utf-8") as f:
                    self._entries = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._entries = []

    def _save(self):
        """Save history to disk."""
        try:
            with open(self.HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self._entries[-self.MAX_ENTRIES:], f, indent=2, ensure_ascii=False)
        except IOError:
            pass

    def add(
        self,
        sql: str,
        database: str,
        status: str = "ok",
        row_count: int = 0,
        duration_ms: float = 0,
        source: str = "manual",
    ):
        """Add a new history entry."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "sql": sql,
            "database": database,
            "status": status,
            "row_count": row_count,
            "duration_ms": round(duration_ms, 2),
            "source": source,
        }
        self._entries.append(entry)
        if len(self._entries) > self.MAX_ENTRIES:
            self._entries = self._entries[-self.MAX_ENTRIES:]
        self._save()

    def get_recent(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent history entries."""
        return self._entries[-limit:]

    def search(self, keyword: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search history by keyword."""
        keyword = keyword.lower()
        return [
            entry for entry in self._entries
            if keyword in entry.get("sql", "").lower()
        ][-limit:]

    def clear(self):
        """Clear all history."""
        self._entries = []
        self._save()

    def get_stats(self) -> Dict[str, Any]:
        """Get history statistics."""
        total = len(self._entries)
        successful = sum(1 for e in self._entries if e.get("status") == "ok")
        failed = total - successful
        return {
            "total_queries": total,
            "successful": successful,
            "failed": failed,
            "databases_used": len(set(e.get("database", "") for e in self._entries)),
        }
