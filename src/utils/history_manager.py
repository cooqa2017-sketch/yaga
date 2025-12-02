"""History manager for tracking and storing translation history

This module provides functionality to store and retrieve translation history
with metadata including source language, target language, style, and audience.
History is stored in JSON format in the user's home directory.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Any
from pathlib import Path


class HistoryManager:
    """Manages translation history with persistence to JSON file"""
    
    HISTORY_DIR = Path.home() / ".translator"
    HISTORY_FILE = HISTORY_DIR / "history.json"
    MAX_HISTORY_ENTRIES = 100
    
    def __init__(self):
        """Initialize history manager and create necessary directories"""
        self.ensure_history_dir()
        self.history: List[Dict[str, Any]] = self.load_history()
    
    @classmethod
    def ensure_history_dir(cls):
        """Ensure history directory exists"""
        cls.HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    
    def load_history(self) -> List[Dict[str, Any]]:
        """Load history from JSON file"""
        if not self.HISTORY_FILE.exists():
            return []
        
        try:
            with open(self.HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    
    def save_history(self):
        """Save history to JSON file"""
        try:
            with open(self.HISTORY_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=2, ensure_ascii=False)
        except IOError as e:
            raise HistoryError(f"Failed to save history: {str(e)}")
    
    def add_entry(self, 
                  source_text: str,
                  translated_text: str,
                  source_language: str,
                  target_language: str,
                  style: str,
                  audience: Optional[str] = None,
                  youtube_audience: Optional[str] = None,
                  file_path: Optional[str] = None) -> Dict[str, Any]:
        """Add a new translation entry to history
        
        Args:
            source_text: Original text
            translated_text: Translated text
            source_language: Source language name
            target_language: Target language name
            style: Translation style
            audience: Target audience (optional)
            youtube_audience: YouTube audience type (optional)
            file_path: Path where translation was saved (optional)
        
        Returns:
            Dictionary containing the history entry
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "source_language": source_language,
            "target_language": target_language,
            "style": style,
            "audience": audience,
            "youtube_audience": youtube_audience,
            "source_text": source_text[:500],  # Store first 500 chars for preview
            "translated_text": translated_text[:500],  # Store first 500 chars for preview
            "file_path": file_path,
            "source_length": len(source_text),
            "translated_length": len(translated_text),
        }
        
        # Add to beginning of history (most recent first)
        self.history.insert(0, entry)
        
        # Keep history size manageable
        if len(self.history) > self.MAX_HISTORY_ENTRIES:
            self.history = self.history[:self.MAX_HISTORY_ENTRIES]
        
        self.save_history()
        return entry
    
    def get_history(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get translation history
        
        Args:
            limit: Maximum number of entries to return (None = all)
        
        Returns:
            List of history entries, most recent first
        """
        if limit is None:
            return self.history
        return self.history[:limit]
    
    def get_by_date(self, date_str: str) -> List[Dict[str, Any]]:
        """Get history entries for a specific date (YYYY-MM-DD format)
        
        Args:
            date_str: Date string in YYYY-MM-DD format
        
        Returns:
            List of history entries for the given date
        """
        entries = []
        for entry in self.history:
            entry_date = entry["timestamp"].split("T")[0]
            if entry_date == date_str:
                entries.append(entry)
        return entries
    
    def get_by_language_pair(self, 
                            source_language: str, 
                            target_language: str) -> List[Dict[str, Any]]:
        """Get history entries for a specific language pair
        
        Args:
            source_language: Source language name
            target_language: Target language name
        
        Returns:
            List of history entries for the language pair
        """
        return [
            entry for entry in self.history
            if entry["source_language"] == source_language and 
               entry["target_language"] == target_language
        ]
    
    def clear_history(self):
        """Clear all history"""
        self.history = []
        self.save_history()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about translation history
        
        Returns:
            Dictionary containing statistics
        """
        if not self.history:
            return {
                "total_entries": 0,
                "total_characters_translated": 0,
                "languages_used": [],
                "styles_used": [],
            }
        
        languages_used = set()
        styles_used = set()
        total_chars = 0
        
        for entry in self.history:
            languages_used.add(f"{entry['source_language']} → {entry['target_language']}")
            styles_used.add(entry['style'])
            total_chars += entry['translated_length']
        
        return {
            "total_entries": len(self.history),
            "total_characters_translated": total_chars,
            "languages_used": sorted(list(languages_used)),
            "styles_used": sorted(list(styles_used)),
        }


class HistoryError(Exception):
    """Exception raised by history manager"""
    pass
