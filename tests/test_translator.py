"""Tests for the translator service module"""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from typing import Generator

from src.utils.translator import (
    TranslatorService,
    TranslationStyle,
    TargetAudience,
    YouTubeAudience,
    TranslatorError,
    LanguageValidationError,
    TranslationError
)


class TestTranslatorService:
    """Test cases for TranslatorService"""
    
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
    
    def test_init_with_client(self, mock_openai_client):
        """Test initialization with OpenAI client"""
        service = TranslatorService(openai_client=mock_openai_client)
        assert service.openai_client == mock_openai_client
        assert service.max_chunk_size == TranslatorService.DEFAULT_MAX_CHUNK_SIZE
    
    @patch('src.utils.translator.OpenAIClient')
    def test_init_without_client(self, mock_client_class):
        """Test initialization without OpenAI client (creates new one)"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        
        service = TranslatorService()
        
        mock_client_class.assert_called_once()
        assert service.openai_client == mock_client
    
    def test_validate_language_valid(self, translator_service):
        """Test language validation with valid languages"""
        assert translator_service.validate_language("English") == "English"
        assert translator_service.validate_language("spanish") == "Spanish"
        assert translator_service.validate_language("AUTO-DETECT") == "auto-detect"
    
    def test_validate_language_invalid(self, translator_service):
        """Test language validation with invalid languages"""
        with pytest.raises(LanguageValidationError, match="Unsupported language"):
            translator_service.validate_language("InvalidLang")
        
        with pytest.raises(LanguageValidationError, match="Language cannot be empty"):
            translator_service.validate_language("")
        
        with pytest.raises(LanguageValidationError, match="Language cannot be empty"):
            translator_service.validate_language("   ")
    
    def test_is_language_supported(self, translator_service):
        """Test language support checking"""
        assert translator_service.is_language_supported("English") is True
        assert translator_service.is_language_supported("spanish") is True
        assert translator_service.is_language_supported("InvalidLang") is False
    
    def test_get_supported_languages(self, translator_service):
        """Test getting supported languages list"""
        languages = translator_service.get_supported_languages()
        assert isinstance(languages, list)
        assert "English" in languages
        assert "Spanish" in languages
        assert "auto-detect" in languages
    
    def test_build_system_prompt_basic(self, translator_service):
        """Test basic system prompt building"""
        prompt = translator_service._build_system_prompt(
            "Spanish", TranslationStyle.NEUTRAL
        )
        
        assert "Spanish" in prompt
        assert "neutral" in prompt
        assert "professional translator" in prompt
    
    def test_build_system_prompt_with_audience(self, translator_service):
        """Test system prompt building with audience"""
        prompt = translator_service._build_system_prompt(
            "Spanish", TranslationStyle.FORMAL, TargetAudience.BUSINESS
        )
        
        assert "Spanish" in prompt
        assert "formal" in prompt
        assert "business" in prompt
        assert "professional translator" in prompt
    
    def test_build_system_prompt_with_youtube_audience(self, translator_service):
        """Test system prompt building with YouTube audience"""
        prompt = translator_service._build_system_prompt(
            "Spanish", TranslationStyle.CASUAL, youtube_audience=YouTubeAudience.GAMING
        )
        
        assert "Spanish" in prompt
        assert "casual" in prompt
        assert "gaming" in prompt
        assert "professional translator" in prompt
    
    def test_build_user_prompt_auto_detect(self, translator_service):
        """Test user prompt building with auto-detect source"""
        prompt = translator_service._build_user_prompt(
            "Hello world", "auto-detect", "Spanish"
        )
        
        assert "Hello world" in prompt
        assert "Spanish" in prompt
        assert "auto-detect" not in prompt.lower()
    
    def test_build_user_prompt_specific_source(self, translator_service):
        """Test user prompt building with specific source language"""
        prompt = translator_service._build_user_prompt(
            "Hello world", "English", "Spanish"
        )
        
        assert "Hello world" in prompt
        assert "English" in prompt
        assert "Spanish" in prompt
    
    def test_chunk_text_short(self, translator_service):
        """Test text chunking with short text"""
        text = "Short text"
        chunks = translator_service._chunk_text(text)
        
        assert len(chunks) == 1
        assert chunks[0] == text
    
    def test_chunk_text_long(self, translator_service):
        """Test text chunking with long text"""
        # Set small chunk size for testing
        translator_service.max_chunk_size = 50
        
        text = "This is a very long text that should be split into multiple chunks for testing purposes."
        chunks = translator_service._chunk_text(text)
        
        assert len(chunks) > 1
        # Each chunk should be under or equal to max size
        for chunk in chunks:
            assert len(chunk) <= translator_service.max_chunk_size
    
    def test_translate_success(self, translator_service, mock_openai_client):
        """Test successful translation"""
        result = translator_service.translate(
            "Hello world",
            target_language="Spanish",
            style=TranslationStyle.FORMAL
        )
        
        assert result == "Hola, mundo"
        mock_openai_client.send_prompt.assert_called_once()
        
        # Check the call arguments
        call_args = mock_openai_client.send_prompt.call_args
        assert "Spanish" in call_args[1]["system_message"]
        assert "formal" in call_args[1]["system_message"]
        assert "Hello world" in call_args[1]["prompt"]
        assert call_args[1]["temperature"] == 0.3
    
    def test_translate_with_progress_callback(self, translator_service, mock_openai_client):
        """Test translation with progress callback"""
        progress_messages = []
        
        def callback(msg):
            progress_messages.append(msg)
        
        result = translator_service.translate(
            "Hello world",
            target_language="Spanish",
            progress_callback=callback
        )
        
        assert result == "Hola, mundo"
        assert any("Translating" in msg for msg in progress_messages)
        assert any("complete" in msg for msg in progress_messages)
    
    def test_translate_empty_text(self, translator_service):
        """Test translation with empty text"""
        with pytest.raises(TranslationError, match="Text to translate cannot be empty"):
            translator_service.translate("", "Spanish")
        
        with pytest.raises(TranslationError, match="Text to translate cannot be empty"):
            translator_service.translate("   ", "Spanish")
    
    def test_translate_invalid_language(self, translator_service):
        """Test translation with invalid target language"""
        with pytest.raises(LanguageValidationError):
            translator_service.translate("Hello", "InvalidLang")
    
    def test_translate_api_error(self, translator_service, mock_openai_client):
        """Test translation with API error"""
        from src.utils.openai_client import OpenAIClientError
        
        mock_openai_client.send_prompt.side_effect = OpenAIClientError("API Error")
        
        with pytest.raises(TranslationError, match="Translation failed"):
            translator_service.translate("Hello", "Spanish")
    
    @pytest.mark.asyncio
    async def test_translate_async_success(self, translator_service, mock_openai_client):
        """Test successful async translation"""
        result = await translator_service.translate_async(
            "Hello world",
            target_language="Spanish",
            style=TranslationStyle.FORMAL
        )
        
        assert result == "Hola, mundo"
        mock_openai_client.send_prompt_async.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_translate_async_empty_text(self, translator_service):
        """Test async translation with empty text"""
        with pytest.raises(TranslationError, match="Text to translate cannot be empty"):
            await translator_service.translate_async("", "Spanish")
    
    def test_translate_streaming_success(self, translator_service, mock_openai_client):
        """Test successful streaming translation"""
        # Mock the client to return chunks
        mock_openai_client.send_prompt.return_value = "Chunk 1"
        
        chunks = list(translator_service.translate_streaming(
            "Hello world",
            target_language="Spanish"
        ))
        
        assert len(chunks) > 0
        assert "Chunk 1" in chunks
        mock_openai_client.send_prompt.assert_called()
    
    def test_translate_streaming_with_progress(self, translator_service, mock_openai_client):
        """Test streaming translation with progress callback"""
        progress_messages = []
        
        def callback(msg):
            progress_messages.append(msg)
        
        mock_openai_client.send_prompt.return_value = "Chunk result"
        
        chunks = list(translator_service.translate_streaming(
            "Hello world",
            target_language="Spanish",
            progress_callback=callback
        ))
        
        assert len(chunks) > 0
        assert any("chunk" in msg.lower() for msg in progress_messages)
    
    @pytest.mark.asyncio
    async def test_translate_streaming_async_success(self, translator_service, mock_openai_client):
        """Test successful async streaming translation"""
        mock_openai_client.send_prompt_async.return_value = "Async chunk"
        
        chunks = []
        async for chunk in translator_service.translate_streaming_async(
            "Hello world",
            target_language="Spanish"
        ):
            chunks.append(chunk)
        
        assert len(chunks) > 0
        assert "Async chunk" in chunks
        mock_openai_client.send_prompt_async.assert_called()
    
    def test_translate_with_youtube_audience(self, translator_service, mock_openai_client):
        """Test translation with YouTube audience"""
        result = translator_service.translate(
            "Hey guys, welcome to my channel!",
            target_language="Spanish",
            youtube_audience=YouTubeAudience.GAMING
        )
        
        assert result == "Hola, mundo"
        
        # Check that YouTube audience was included in the prompt
        call_args = mock_openai_client.send_prompt.call_args
        system_message = call_args[1]["system_message"]
        assert "gaming" in system_message
    
    def test_translate_with_all_options(self, translator_service, mock_openai_client):
        """Test translation with all options enabled"""
        result = translator_service.translate(
            "Hello world",
            target_language="Spanish",
            source_language="English",
            style=TranslationStyle.PROFESSIONAL,
            audience=TargetAudience.TECHNICAL
        )
        
        assert result == "Hola, mundo"
        
        # Check that all options were included in the prompts
        call_args = mock_openai_client.send_prompt.call_args
        system_message = call_args[1]["system_message"]
        user_prompt = call_args[1]["prompt"]
        
        assert "Spanish" in system_message
        assert "professional" in system_message
        assert "technical" in system_message
        assert "English" in user_prompt
        assert "Hello world" in user_prompt
    
    def test_chunk_text_sentence_boundaries(self, translator_service):
        """Test that text chunking respects sentence boundaries"""
        # Set small chunk size to force chunking
        translator_service.max_chunk_size = 30
        
        text = "First sentence. Second sentence. Third sentence."
        chunks = translator_service._chunk_text(text)
        
        # Should split on sentence boundaries when possible
        assert len(chunks) > 1
        
        # Each chunk should end with a period (except possibly the last)
        for i, chunk in enumerate(chunks[:-1]):  # All except last
            assert chunk.endswith('.')
    
    def test_max_chunk_size_custom(self):
        """Test custom max chunk size"""
        with patch('src.utils.translator.OpenAIClient') as mock_client_class:
            mock_client = MagicMock()
            mock_client_class.return_value = mock_client
            
            custom_size = 100
            service = TranslatorService(max_chunk_size=custom_size)
            assert service.max_chunk_size == custom_size