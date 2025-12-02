"""Utility modules for the translator tool"""

from .translator import (
    TranslatorService,
    TranslationStyle,
    TargetAudience,
    YouTubeAudience,
    TranslatorError,
    LanguageValidationError,
    TranslationError
)

from .openai_client import (
    OpenAIClient,
    OpenAIClientError,
    OpenAIAuthenticationError,
    OpenAIRateLimitError,
    OpenAIValidationError,
    OpenAINetworkError,
    OpenAITimeoutError
)

__all__ = [
    # Translator service
    'TranslatorService',
    'TranslationStyle',
    'TargetAudience',
    'YouTubeAudience',
    'TranslatorError',
    'LanguageValidationError',
    'TranslationError',
    
    # OpenAI client
    'OpenAIClient',
    'OpenAIClientError',
    'OpenAIAuthenticationError',
    'OpenAIRateLimitError',
    'OpenAIValidationError',
    'OpenAINetworkError',
    'OpenAITimeoutError',
]
