"""Translator service for handling multi-language translations with adaptations

This module provides a comprehensive translation service that integrates with the OpenAI client
to handle translations with various style adaptations and target audiences. It supports both
synchronous and asynchronous operations, streaming for long texts, and provides robust
error handling and validation.

Features:
- Multi-language support with validation
- Style adaptations (formal, informal, professional, casual, neutral)
- Target audience adaptations (general, business, academic, technical, marketing, legal, medical, creative)
- Streaming support for long texts
- Progress callbacks for GUI integration
- Comprehensive error handling
- CLI and GUI integration support
"""

import asyncio
import logging
from typing import Optional, Dict, List, AsyncGenerator, Generator, Callable, Any
from enum import Enum

from .openai_client import OpenAIClient, OpenAIClientError

logger = logging.getLogger(__name__)


class TranslationStyle(Enum):
    """Supported translation styles"""
    FORMAL = "formal"
    INFORMAL = "informal"
    NEUTRAL = "neutral"
    PROFESSIONAL = "professional"
    CASUAL = "casual"


class TargetAudience(Enum):
    """Supported target audiences"""
    GENERAL = "general"
    BUSINESS = "business"
    ACADEMIC = "academic"
    TECHNICAL = "technical"
    MARKETING = "marketing"
    LEGAL = "legal"
    MEDICAL = "medical"
    CREATIVE = "creative"


class YouTubeAudience(Enum):
    """YouTube-specific audience types"""
    GENERAL = "general"
    EDUCATIONAL = "educational"
    ENTERTAINMENT = "entertainment"
    GAMING = "gaming"
    TECH_REVIEW = "tech_review"
    BEAUTY_FASHION = "beauty_fashion"
    COOKING = "cooking"
    TRAVEL = "travel"
    FITNESS = "fitness"
    FINANCE = "finance"


class TranslatorError(Exception):
    """Base exception for translator service errors"""
    pass


class LanguageValidationError(TranslatorError):
    """Raised when language validation fails"""
    pass


class TranslationError(TranslatorError):
    """Raised when translation fails"""
    pass


class TranslatorService:
    """
    Comprehensive translation service with multi-language support and adaptations.
    
    This service provides translation capabilities with various style adaptations,
    target audience considerations, and streaming support for long texts.
    
    Attributes:
        openai_client: The OpenAI client instance
        supported_languages: Dictionary of supported languages
        max_chunk_size: Maximum text chunk size for streaming translations
    """
    
    # Supported languages mapping
    SUPPORTED_LANGUAGES = {
        "auto-detect": "auto-detect",
        "english": "English",
        "spanish": "Spanish",
        "french": "French",
        "german": "German",
        "italian": "Italian",
        "portuguese": "Portuguese",
        "chinese (simplified)": "Chinese (Simplified)",
        "chinese": "Chinese (Simplified)",
        "japanese": "Japanese",
        "korean": "Korean",
        "russian": "Russian",
        "arabic": "Arabic",
        "hindi": "Hindi",
        "dutch": "Dutch",
        "swedish": "Swedish",
    }
    
    # Style-specific prompts
    STYLE_PROMPTS = {
        TranslationStyle.FORMAL: "Use formal language with proper grammar, complete sentences, and respectful tone.",
        TranslationStyle.INFORMAL: "Use informal, conversational language with natural, casual expressions.",
        TranslationStyle.NEUTRAL: "Use neutral, balanced language that is appropriate for most contexts.",
        TranslationStyle.PROFESSIONAL: "Use professional terminology and tone appropriate for business contexts.",
        TranslationStyle.CASUAL: "Use casual, friendly language that feels natural and relaxed.",
    }
    
    # Audience-specific prompts
    AUDIENCE_PROMPTS = {
        TargetAudience.GENERAL: "Adapt for general audience with clear, accessible language.",
        TargetAudience.BUSINESS: "Use business-appropriate terminology and professional tone.",
        TargetAudience.ACADEMIC: "Use academic language with proper terminology and formal structure.",
        TargetAudience.TECHNICAL: "Use precise technical terminology and maintain accuracy.",
        TargetAudience.MARKETING: "Use persuasive, engaging language appropriate for marketing.",
        TargetAudience.LEGAL: "Use precise legal terminology and maintain formal tone.",
        TargetAudience.MEDICAL: "Use accurate medical terminology and maintain professional tone.",
        TargetAudience.CREATIVE: "Use creative, expressive language that engages the reader.",
    }
    
    # YouTube-specific audience prompts
    YOUTUBE_AUDIENCE_PROMPTS = {
        YouTubeAudience.GENERAL: "Adapt for general YouTube audience with engaging, accessible language.",
        YouTubeAudience.EDUCATIONAL: "Use educational tone with clear explanations and appropriate terminology.",
        YouTubeAudience.ENTERTAINMENT: "Use entertaining, engaging language that captures attention.",
        YouTubeAudience.GAMING: "Use gaming community terminology and energetic, engaging tone.",
        YouTubeAudience.TECH_REVIEW: "Use tech review language with clear, informative explanations.",
        YouTubeAudience.BEAUTY_FASHION: "Use beauty/fashion industry terminology and trendy, engaging tone.",
        YouTubeAudience.COOKING: "Use cooking terminology with warm, instructional tone.",
        YouTubeAudience.TRAVEL: "Use travel-related language with descriptive, engaging tone.",
        YouTubeAudience.FITNESS: "Use fitness terminology with motivational, encouraging tone.",
        YouTubeAudience.FINANCE: "Use financial terminology with clear, educational tone.",
    }
    
    DEFAULT_MAX_CHUNK_SIZE = 2000  # Maximum characters per chunk for streaming
    
    def __init__(self, openai_client: Optional[OpenAIClient] = None, max_chunk_size: int = DEFAULT_MAX_CHUNK_SIZE):
        """
        Initialize the translator service.
        
        Args:
            openai_client: OpenAI client instance. If None, creates a new instance.
            max_chunk_size: Maximum text chunk size for streaming translations
            
        Raises:
            OpenAIAuthenticationError: If OpenAI client initialization fails
        """
        self.openai_client = openai_client or OpenAIClient()
        self.max_chunk_size = max_chunk_size
        logger.info("Translator service initialized")
    
    def validate_language(self, language: str) -> str:
        """
        Validate and normalize language name.
        
        Args:
            language: Language name to validate
            
        Returns:
            str: Normalized language name
            
        Raises:
            LanguageValidationError: If language is not supported
        """
        if not language or not language.strip():
            raise LanguageValidationError("Language cannot be empty")
        
        normalized = language.strip().lower()
        if normalized not in self.SUPPORTED_LANGUAGES:
            supported = ", ".join(sorted(self.SUPPORTED_LANGUAGES.keys()))
            raise LanguageValidationError(
                f"Unsupported language: '{language}'. Supported languages: {supported}"
            )
        
        return self.SUPPORTED_LANGUAGES[normalized]
    
    def _build_system_prompt(self, target_language: str, style: TranslationStyle, 
                           audience: Optional[TargetAudience] = None,
                           youtube_audience: Optional[YouTubeAudience] = None) -> str:
        """
        Build system prompt for translation with adaptations.
        
        Args:
            target_language: Target language for translation
            style: Translation style
            audience: Target audience (optional)
            youtube_audience: YouTube-specific audience (optional)
            
        Returns:
            str: Complete system prompt
        """
        base_prompt = f"You are a professional translator. Translate the user's text to {target_language}."
        
        # Add style instruction
        style_instruction = self.STYLE_PROMPTS.get(style, self.STYLE_PROMPTS[TranslationStyle.NEUTRAL])
        base_prompt += f" {style_instruction}"
        
        # Add audience instruction
        if youtube_audience:
            audience_instruction = self.YOUTUBE_AUDIENCE_PROMPTS.get(
                youtube_audience, 
                self.YOUTUBE_AUDIENCE_PROMPTS[YouTubeAudience.GENERAL]
            )
            base_prompt += f" {audience_instruction}"
        elif audience:
            audience_instruction = self.AUDIENCE_PROMPTS.get(
                audience,
                self.AUDIENCE_PROMPTS[TargetAudience.GENERAL]
            )
            base_prompt += f" {audience_instruction}"
        
        base_prompt += " Provide only the translation without explanations or additional commentary."
        
        return base_prompt
    
    def _build_user_prompt(self, text: str, source_language: str, target_language: str) -> str:
        """
        Build user prompt for translation.
        
        Args:
            text: Text to translate
            source_language: Source language
            target_language: Target language
            
        Returns:
            str: User prompt
        """
        if source_language.lower() == "auto-detect":
            return f"Translate the following text to {target_language}:\n\n{text}"
        else:
            return f"Translate the following text from {source_language} to {target_language}:\n\n{text}"
    
    def _chunk_text(self, text: str) -> List[str]:
        """
        Split text into chunks for streaming translation.
        
        Args:
            text: Text to chunk
            
        Returns:
            List[str]: List of text chunks
        """
        if len(text) <= self.max_chunk_size:
            return [text]
        
        chunks = []
        current_chunk = ""
        
        # Split by sentences to maintain context
        sentences = text.split('. ')
        
        for sentence in sentences:
            test_chunk = current_chunk + sentence + '. ' if current_chunk else sentence + '. '
            
            if len(test_chunk) <= self.max_chunk_size:
                current_chunk = test_chunk
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                # If single sentence is too long, split it further
                if len(sentence) > self.max_chunk_size:
                    # Split long sentence into smaller pieces
                    words = sentence.split()
                    temp_chunk = ""
                    for word in words:
                        test_word_chunk = temp_chunk + word + " " if temp_chunk else word + " "
                        if len(test_word_chunk) <= self.max_chunk_size:
                            temp_chunk = test_word_chunk
                        else:
                            if temp_chunk:
                                chunks.append(temp_chunk.strip())
                            temp_chunk = word + " "
                    if temp_chunk:
                        current_chunk = temp_chunk
                else:
                    current_chunk = sentence + '. '
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def translate(
        self,
        text: str,
        target_language: str,
        source_language: str = "auto-detect",
        style: TranslationStyle = TranslationStyle.NEUTRAL,
        audience: Optional[TargetAudience] = None,
        youtube_audience: Optional[YouTubeAudience] = None,
        progress_callback: Optional[Callable[[str], None]] = None,
    ) -> str:
        """
        Translate text with specified adaptations.
        
        Args:
            text: Text to translate
            target_language: Target language for translation
            source_language: Source language (default: auto-detect)
            style: Translation style (default: neutral)
            audience: Target audience (optional)
            youtube_audience: YouTube-specific audience (optional)
            progress_callback: Optional callback for progress updates
            
        Returns:
            str: Translated text
            
        Raises:
            LanguageValidationError: If language validation fails
            TranslationError: If translation fails
            OpenAIClientError: If OpenAI API call fails
        """
        if not text or not text.strip():
            raise TranslationError("Text to translate cannot be empty")
        
        # Validate languages
        validated_target = self.validate_language(target_language)
        validated_source = self.validate_language(source_language)
        
        # Build prompts
        system_prompt = self._build_system_prompt(validated_target, style, audience, youtube_audience)
        user_prompt = self._build_user_prompt(text, validated_source, validated_target)
        
        try:
            if progress_callback:
                progress_callback("Translating...")
            
            result = self.openai_client.send_prompt(
                prompt=user_prompt,
                system_message=system_prompt,
                temperature=0.3,  # Lower temperature for consistent translations
            )
            
            if progress_callback:
                progress_callback("Translation complete")
            
            logger.info(f"Successfully translated text from {validated_source} to {validated_target}")
            return result
            
        except OpenAIClientError as e:
            logger.error(f"OpenAI API error during translation: {str(e)}")
            raise TranslationError(f"Translation failed: {str(e)}") from e
        except Exception as e:
            logger.error(f"Unexpected error during translation: {str(e)}")
            raise TranslationError(f"Unexpected translation error: {str(e)}") from e
    
    async def translate_async(
        self,
        text: str,
        target_language: str,
        source_language: str = "auto-detect",
        style: TranslationStyle = TranslationStyle.NEUTRAL,
        audience: Optional[TargetAudience] = None,
        youtube_audience: Optional[YouTubeAudience] = None,
        progress_callback: Optional[Callable[[str], None]] = None,
    ) -> str:
        """
        Translate text asynchronously with specified adaptations.
        
        Args:
            text: Text to translate
            target_language: Target language for translation
            source_language: Source language (default: auto-detect)
            style: Translation style (default: neutral)
            audience: Target audience (optional)
            youtube_audience: YouTube-specific audience (optional)
            progress_callback: Optional callback for progress updates
            
        Returns:
            str: Translated text
            
        Raises:
            LanguageValidationError: If language validation fails
            TranslationError: If translation fails
            OpenAIClientError: If OpenAI API call fails
        """
        if not text or not text.strip():
            raise TranslationError("Text to translate cannot be empty")
        
        # Validate languages
        validated_target = self.validate_language(target_language)
        validated_source = self.validate_language(source_language)
        
        # Build prompts
        system_prompt = self._build_system_prompt(validated_target, style, audience, youtube_audience)
        user_prompt = self._build_user_prompt(text, validated_source, validated_target)
        
        try:
            if progress_callback:
                progress_callback("Translating...")
            
            result = await self.openai_client.send_prompt_async(
                prompt=user_prompt,
                system_message=system_prompt,
                temperature=0.3,
            )
            
            if progress_callback:
                progress_callback("Translation complete")
            
            logger.info(f"Successfully translated text asynchronously from {validated_source} to {validated_target}")
            return result
            
        except OpenAIClientError as e:
            logger.error(f"OpenAI API error during async translation: {str(e)}")
            raise TranslationError(f"Async translation failed: {str(e)}") from e
        except Exception as e:
            logger.error(f"Unexpected error during async translation: {str(e)}")
            raise TranslationError(f"Unexpected async translation error: {str(e)}") from e
    
    def translate_streaming(
        self,
        text: str,
        target_language: str,
        source_language: str = "auto-detect",
        style: TranslationStyle = TranslationStyle.NEUTRAL,
        audience: Optional[TargetAudience] = None,
        youtube_audience: Optional[YouTubeAudience] = None,
        progress_callback: Optional[Callable[[str], None]] = None,
    ) -> Generator[str, None, None]:
        """
        Translate long text with streaming output.
        
        This method splits the text into chunks and translates them one by one,
        yielding each chunk as it's completed.
        
        Args:
            text: Text to translate
            target_language: Target language for translation
            source_language: Source language (default: auto-detect)
            style: Translation style (default: neutral)
            audience: Target audience (optional)
            youtube_audience: YouTube-specific audience (optional)
            progress_callback: Optional callback for progress updates
            
        Yields:
            str: Translated text chunks
            
        Raises:
            LanguageValidationError: If language validation fails
            TranslationError: If translation fails
            OpenAIClientError: If OpenAI API call fails
        """
        if not text or not text.strip():
            raise TranslationError("Text to translate cannot be empty")
        
        # Validate languages
        validated_target = self.validate_language(target_language)
        validated_source = self.validate_language(source_language)
        
        # Split text into chunks
        chunks = self._chunk_text(text)
        total_chunks = len(chunks)
        
        if progress_callback:
            progress_callback(f"Translating {total_chunks} chunk(s)...")
        
        for i, chunk in enumerate(chunks, 1):
            try:
                # Translate each chunk
                system_prompt = self._build_system_prompt(validated_target, style, audience, youtube_audience)
                user_prompt = self._build_user_prompt(chunk, validated_source, validated_target)
                
                if progress_callback:
                    progress_callback(f"Translating chunk {i}/{total_chunks}...")
                
                translated_chunk = self.openai_client.send_prompt(
                    prompt=user_prompt,
                    system_message=system_prompt,
                    temperature=0.3,
                )
                
                yield translated_chunk
                
                if progress_callback:
                    progress_callback(f"Completed chunk {i}/{total_chunks}")
                
            except OpenAIClientError as e:
                logger.error(f"OpenAI API error during streaming translation chunk {i}: {str(e)}")
                raise TranslationError(f"Streaming translation failed at chunk {i}: {str(e)}") from e
            except Exception as e:
                logger.error(f"Unexpected error during streaming translation chunk {i}: {str(e)}")
                raise TranslationError(f"Unexpected streaming translation error at chunk {i}: {str(e)}") from e
        
        if progress_callback:
            progress_callback("Streaming translation complete")
        
        logger.info(f"Successfully completed streaming translation from {validated_source} to {validated_target}")
    
    async def translate_streaming_async(
        self,
        text: str,
        target_language: str,
        source_language: str = "auto-detect",
        style: TranslationStyle = TranslationStyle.NEUTRAL,
        audience: Optional[TargetAudience] = None,
        youtube_audience: Optional[YouTubeAudience] = None,
        progress_callback: Optional[Callable[[str], None]] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Translate long text with streaming output (asynchronous).
        
        This method splits the text into chunks and translates them one by one,
        yielding each chunk as it's completed.
        
        Args:
            text: Text to translate
            target_language: Target language for translation
            source_language: Source language (default: auto-detect)
            style: Translation style (default: neutral)
            audience: Target audience (optional)
            youtube_audience: YouTube-specific audience (optional)
            progress_callback: Optional callback for progress updates
            
        Yields:
            str: Translated text chunks
            
        Raises:
            LanguageValidationError: If language validation fails
            TranslationError: If translation fails
            OpenAIClientError: If OpenAI API call fails
        """
        if not text or not text.strip():
            raise TranslationError("Text to translate cannot be empty")
        
        # Validate languages
        validated_target = self.validate_language(target_language)
        validated_source = self.validate_language(source_language)
        
        # Split text into chunks
        chunks = self._chunk_text(text)
        total_chunks = len(chunks)
        
        if progress_callback:
            progress_callback(f"Translating {total_chunks} chunk(s)...")
        
        for i, chunk in enumerate(chunks, 1):
            try:
                # Translate each chunk
                system_prompt = self._build_system_prompt(validated_target, style, audience, youtube_audience)
                user_prompt = self._build_user_prompt(chunk, validated_source, validated_target)
                
                if progress_callback:
                    progress_callback(f"Translating chunk {i}/{total_chunks}...")
                
                translated_chunk = await self.openai_client.send_prompt_async(
                    prompt=user_prompt,
                    system_message=system_prompt,
                    temperature=0.3,
                )
                
                yield translated_chunk
                
                if progress_callback:
                    progress_callback(f"Completed chunk {i}/{total_chunks}")
                
            except OpenAIClientError as e:
                logger.error(f"OpenAI API error during async streaming translation chunk {i}: {str(e)}")
                raise TranslationError(f"Async streaming translation failed at chunk {i}: {str(e)}") from e
            except Exception as e:
                logger.error(f"Unexpected error during async streaming translation chunk {i}: {str(e)}")
                raise TranslationError(f"Unexpected async streaming translation error at chunk {i}: {str(e)}") from e
        
        if progress_callback:
            progress_callback("Async streaming translation complete")
        
        logger.info(f"Successfully completed async streaming translation from {validated_source} to {validated_target}")
    
    def get_supported_languages(self) -> List[str]:
        """
        Get list of supported languages.
        
        Returns:
            List[str]: List of supported language names
        """
        return list(self.SUPPORTED_LANGUAGES.values())
    
    def is_language_supported(self, language: str) -> bool:
        """
        Check if a language is supported.
        
        Args:
            language: Language name to check
            
        Returns:
            bool: True if language is supported, False otherwise
        """
        try:
            self.validate_language(language)
            return True
        except LanguageValidationError:
            return False