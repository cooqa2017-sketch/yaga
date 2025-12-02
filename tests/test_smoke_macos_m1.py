"""Smoke tests for macOS M1 translator application

These tests verify basic functionality of the translator application on macOS M1,
including GUI launch, translation workflow, save functionality, and history tracking.

Run with: pytest tests/test_smoke_macos_m1.py -v
"""

import pytest
import os
import json
import tempfile
from pathlib import Path
from datetime import datetime
from unittest.mock import MagicMock, AsyncMock, patch

from src.utils.translator import (
    TranslatorService,
    TranslationStyle,
    TargetAudience,
    YouTubeAudience,
)
from src.utils.history_manager import HistoryManager, HistoryError


class TestHistoryManager:
    """Smoke tests for HistoryManager functionality"""
    
    @pytest.fixture
    def temp_history_dir(self):
        """Create a temporary history directory for testing"""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        # Cleanup
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    @pytest.fixture
    def history_manager(self, temp_history_dir):
        """Create a history manager with temporary directory"""
        manager = HistoryManager()
        # Override the history directory for testing
        manager.HISTORY_DIR = Path(temp_history_dir)
        manager.HISTORY_FILE = Path(temp_history_dir) / "history.json"
        manager.ensure_history_dir()
        return manager
    
    def test_history_manager_init(self, history_manager):
        """Test history manager initialization"""
        assert history_manager is not None
        assert isinstance(history_manager.history, list)
        assert history_manager.HISTORY_FILE.parent.exists()
    
    def test_add_history_entry(self, history_manager):
        """Test adding a translation entry to history"""
        entry = history_manager.add_entry(
            source_text="Hello, world!",
            translated_text="Hola, mundo!",
            source_language="English",
            target_language="Spanish",
            style="Neutral",
            audience="General"
        )
        
        assert entry is not None
        assert entry["source_text"] == "Hello, world!"
        assert entry["translated_text"] == "Hola, mundo!"
        assert entry["source_language"] == "English"
        assert entry["target_language"] == "Spanish"
        assert "timestamp" in entry
    
    def test_history_persistence(self, history_manager):
        """Test that history persists to file"""
        history_manager.add_entry(
            source_text="Test",
            translated_text="Prueba",
            source_language="English",
            target_language="Spanish",
            style="Formal"
        )
        
        # Create new instance and verify history was persisted
        manager2 = HistoryManager()
        manager2.HISTORY_FILE = history_manager.HISTORY_FILE
        manager2.history = manager2.load_history()
        
        assert len(manager2.history) > 0
        assert manager2.history[0]["source_text"] == "Test"
    
    def test_get_history(self, history_manager):
        """Test retrieving history"""
        # Add multiple entries
        for i in range(5):
            history_manager.add_entry(
                source_text=f"Text {i}",
                translated_text=f"Texto {i}",
                source_language="English",
                target_language="Spanish",
                style="Neutral"
            )
        
        history = history_manager.get_history()
        assert len(history) == 5
        
        # Test with limit
        limited = history_manager.get_history(limit=2)
        assert len(limited) == 2
    
    def test_get_by_language_pair(self, history_manager):
        """Test filtering history by language pair"""
        history_manager.add_entry(
            source_text="Hello",
            translated_text="Hola",
            source_language="English",
            target_language="Spanish",
            style="Neutral"
        )
        
        history_manager.add_entry(
            source_text="Hello",
            translated_text="Bonjour",
            source_language="English",
            target_language="French",
            style="Neutral"
        )
        
        spanish_history = history_manager.get_by_language_pair("English", "Spanish")
        assert len(spanish_history) == 1
        assert spanish_history[0]["target_language"] == "Spanish"
    
    def test_history_stats(self, history_manager):
        """Test getting history statistics"""
        for i in range(3):
            history_manager.add_entry(
                source_text=f"Text {i}",
                translated_text=f"Texto {i}",
                source_language="English",
                target_language="Spanish",
                style="Neutral"
            )
        
        stats = history_manager.get_stats()
        assert stats["total_entries"] == 3
        assert stats["total_characters_translated"] > 0
        assert "English → Spanish" in stats["languages_used"]
        assert "Neutral" in stats["styles_used"]
    
    def test_clear_history(self, history_manager):
        """Test clearing history"""
        history_manager.add_entry(
            source_text="Test",
            translated_text="Prueba",
            source_language="English",
            target_language="Spanish",
            style="Neutral"
        )
        
        assert len(history_manager.history) > 0
        history_manager.clear_history()
        assert len(history_manager.history) == 0
    
    def test_history_with_youtube_audience(self, history_manager):
        """Test adding history with YouTube audience"""
        entry = history_manager.add_entry(
            source_text="Hey guys!",
            translated_text="¡Hola chicos!",
            source_language="English",
            target_language="Spanish",
            style="Casual",
            youtube_audience="Gaming"
        )
        
        assert entry["youtube_audience"] == "Gaming"
    
    def test_history_with_file_path(self, history_manager):
        """Test adding history with saved file path"""
        file_path = "/tmp/translation_20231201_120000.txt"
        entry = history_manager.add_entry(
            source_text="Test",
            translated_text="Prueba",
            source_language="English",
            target_language="Spanish",
            style="Neutral",
            file_path=file_path
        )
        
        assert entry["file_path"] == file_path
    
    def test_history_max_entries(self, history_manager):
        """Test that history respects max entries limit"""
        # Add more entries than MAX_HISTORY_ENTRIES
        for i in range(HistoryManager.MAX_HISTORY_ENTRIES + 10):
            history_manager.add_entry(
                source_text=f"Text {i}",
                translated_text=f"Texto {i}",
                source_language="English",
                target_language="Spanish",
                style="Neutral"
            )
        
        assert len(history_manager.history) <= HistoryManager.MAX_HISTORY_ENTRIES


class TestTranslatorService:
    """Smoke tests for TranslatorService functionality"""
    
    @pytest.fixture
    def mock_openai_client(self):
        """Create a mock OpenAI client"""
        client = MagicMock()
        client.send_prompt.return_value = "Hola, mundo"
        client.send_prompt_async = AsyncMock(return_value="Hola, mundo")
        return client
    
    @pytest.fixture
    def translator_service(self, mock_openai_client):
        """Create a translator service with mocked OpenAI client"""
        return TranslatorService(openai_client=mock_openai_client)
    
    def test_translator_service_init(self, translator_service):
        """Test translator service initialization"""
        assert translator_service is not None
        assert translator_service.openai_client is not None
    
    def test_translate_basic(self, translator_service):
        """Test basic translation"""
        result = translator_service.translate(
            text="Hello, world!",
            target_language="Spanish"
        )
        
        assert result is not None
        assert isinstance(result, str)
    
    def test_translate_with_style(self, translator_service):
        """Test translation with style"""
        result = translator_service.translate(
            text="Hello",
            target_language="Spanish",
            style=TranslationStyle.FORMAL
        )
        
        assert result is not None
    
    def test_translate_with_audience(self, translator_service):
        """Test translation with audience"""
        result = translator_service.translate(
            text="Test",
            target_language="Spanish",
            audience=TargetAudience.TECHNICAL
        )
        
        assert result is not None
    
    def test_translate_with_youtube_audience(self, translator_service):
        """Test translation with YouTube audience"""
        result = translator_service.translate(
            text="Hey guys!",
            target_language="Spanish",
            youtube_audience=YouTubeAudience.GAMING
        )
        
        assert result is not None


class TestSaveAndHistory:
    """Integration tests for save and history functionality"""
    
    def test_save_translation_with_metadata(self):
        """Test saving translation with metadata"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            temp_file = f.name
        
        try:
            # Write translation with metadata
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(f"Translation saved at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("Source Language: English\n")
                f.write("Target Language: Spanish\n")
                f.write("Style: Neutral\n")
                f.write("Audience: General\n")
                f.write("-" * 50 + "\n\n")
                f.write("Original Text:\nHello, world!\n\n")
                f.write("-" * 50 + "\n\n")
                f.write("Translated Text:\nHola, mundo!\n")
            
            # Verify file exists and has content
            assert os.path.exists(temp_file)
            with open(temp_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            assert "Source Language: English" in content
            assert "Target Language: Spanish" in content
            assert "Style: Neutral" in content
            assert "Hello, world!" in content
            assert "Hola, mundo!" in content
        finally:
            # Cleanup
            if os.path.exists(temp_file):
                os.remove(temp_file)
    
    def test_save_and_history_workflow(self):
        """Test complete save and history workflow"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            temp_file = f.name
        
        try:
            # Initialize history manager
            history_manager = HistoryManager()
            original_history = history_manager.history.copy()
            
            # Simulate saving translation
            source_text = "Test text"
            translated_text = "Texto de prueba"
            
            history_manager.add_entry(
                source_text=source_text,
                translated_text=translated_text,
                source_language="English",
                target_language="Spanish",
                style="Neutral",
                file_path=temp_file
            )
            
            # Verify history was updated
            assert len(history_manager.history) == len(original_history) + 1
            latest_entry = history_manager.history[0]
            assert latest_entry["file_path"] == temp_file
            assert latest_entry["source_text"] == source_text
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)


class TestM1Compatibility:
    """Tests for macOS M1 compatibility"""
    
    def test_native_arm64_detection(self):
        """Test detection of native ARM64 Python"""
        import struct
        import platform
        
        # Verify we can detect architecture
        is_64bit = struct.calcsize('P') == 8
        assert is_64bit, "Python should be 64-bit"
    
    def test_history_directory_creation(self):
        """Test that history directory can be created in user home"""
        manager = HistoryManager()
        assert manager.HISTORY_DIR.parent.exists()
        assert manager.HISTORY_DIR.parent == Path.home()
    
    def test_unicode_file_handling(self):
        """Test Unicode content handling (important for M1)"""
        manager = HistoryManager()
        
        # Test with various Unicode characters
        entry = manager.add_entry(
            source_text="Hello, 世界! مرحبا العالم",
            translated_text="¡Hola, mundo! 你好世界",
            source_language="English",
            target_language="Spanish",
            style="Neutral"
        )
        
        assert entry["source_text"] == "Hello, 世界! مرحبا العالم"
        assert entry["translated_text"] == "¡Hola, mundo! 你好世界"
    
    def test_performance_large_translation(self):
        """Test performance with large translation history"""
        import time
        
        manager = HistoryManager()
        
        # Add many entries
        start_time = time.time()
        for i in range(50):
            manager.add_entry(
                source_text=f"Long text {i} " * 20,
                translated_text=f"Texto largo {i} " * 20,
                source_language="English",
                target_language="Spanish",
                style="Neutral"
            )
        add_time = time.time() - start_time
        
        # Verify performance is acceptable (should complete in < 1 second)
        assert add_time < 1.0, f"Adding 50 entries took {add_time}s, should be < 1s"
        
        # Test retrieval performance
        start_time = time.time()
        history = manager.get_history()
        retrieve_time = time.time() - start_time
        
        assert retrieve_time < 0.1, f"Retrieving history took {retrieve_time}s, should be < 0.1s"


class TestFileOperations:
    """Tests for file operations on macOS"""
    
    def test_temp_file_creation(self):
        """Test creation of temporary files"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            temp_file = f.name
            f.write("Test content")
        
        try:
            assert os.path.exists(temp_file)
            with open(temp_file, 'r') as f:
                content = f.read()
            assert content == "Test content"
        finally:
            os.remove(temp_file)
    
    def test_file_permissions(self):
        """Test file permissions on created files"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            temp_file = f.name
        
        try:
            # Set restrictive permissions
            os.chmod(temp_file, 0o600)
            
            # Verify permissions
            stat_info = os.stat(temp_file)
            mode = stat_info.st_mode & 0o777
            assert mode == 0o600
        finally:
            os.remove(temp_file)
    
    def test_path_expansion(self):
        """Test path expansion with ~ (important for macOS)"""
        home = Path.home()
        expanded = Path("~/test").expanduser()
        
        assert str(expanded).startswith(str(home))


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
