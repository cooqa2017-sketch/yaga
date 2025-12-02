"""OpenAI API client with async/sync support, retry logic, and error handling

This module provides a robust OpenAI client for interacting with GPT-4o-mini model.
It supports both synchronous and asynchronous operations with built-in retry logic
and comprehensive error handling.

Usage:
    # Synchronous usage
    client = OpenAIClient()
    response = client.send_prompt("Translate 'hello' to Spanish")
    
    # Asynchronous usage
    client = OpenAIClient()
    response = await client.send_prompt_async("Translate 'hello' to Spanish")

Configuration:
    Set OPENAI_API_KEY in your .env file or environment variables.
"""

import os
import time
import asyncio
import logging
from typing import Optional, Dict, List

try:
    from openai import OpenAI, AsyncOpenAI
    from openai import (
        APIError,
        APIConnectionError,
        RateLimitError,
        AuthenticationError,
        BadRequestError,
        APITimeoutError,
    )
except ImportError:
    raise ImportError(
        "OpenAI package not found. Install it with: pip install openai>=1.0.0"
    )

logger = logging.getLogger(__name__)


class OpenAIClientError(Exception):
    """Base exception for OpenAI client errors"""
    pass


class OpenAIAuthenticationError(OpenAIClientError):
    """Raised when authentication fails (invalid API key)"""
    pass


class OpenAIRateLimitError(OpenAIClientError):
    """Raised when rate limit is exceeded"""
    pass


class OpenAIValidationError(OpenAIClientError):
    """Raised when request validation fails"""
    pass


class OpenAINetworkError(OpenAIClientError):
    """Raised when network connection fails"""
    pass


class OpenAITimeoutError(OpenAIClientError):
    """Raised when request times out"""
    pass


class OpenAIClient:
    """
    OpenAI API client with support for GPT-4o-mini model.
    
    Features:
    - Synchronous and asynchronous API calls
    - Automatic retry with exponential backoff
    - Comprehensive error handling
    - Configurable via environment variables
    
    Attributes:
        model (str): The OpenAI model to use (default: gpt-4o-mini)
        max_retries (int): Maximum number of retry attempts (default: 3)
        retry_delay (float): Initial retry delay in seconds (default: 1.0)
        timeout (float): Request timeout in seconds (default: 30.0)
    """

    DEFAULT_MODEL = "gpt-4o-mini"
    DEFAULT_MAX_RETRIES = 3
    DEFAULT_RETRY_DELAY = 1.0
    DEFAULT_TIMEOUT = 30.0
    MAX_RETRY_DELAY = 32.0  # Maximum backoff delay

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        max_retries: int = DEFAULT_MAX_RETRIES,
        retry_delay: float = DEFAULT_RETRY_DELAY,
        timeout: float = DEFAULT_TIMEOUT,
    ):
        """
        Initialize the OpenAI client.
        
        Args:
            api_key: OpenAI API key. If None, will try to load from environment.
            model: The model to use for completions (default: gpt-4o-mini)
            max_retries: Maximum number of retry attempts for failed requests
            retry_delay: Initial delay between retries in seconds (exponential backoff)
            timeout: Request timeout in seconds
            
        Raises:
            OpenAIAuthenticationError: If API key is not provided or invalid
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise OpenAIAuthenticationError(
                "OpenAI API key not found. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter to OpenAIClient constructor."
            )

        self.model = model
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.timeout = timeout

        # Initialize sync and async clients
        try:
            self._client = OpenAI(api_key=self.api_key, timeout=self.timeout)
            self._async_client = AsyncOpenAI(api_key=self.api_key, timeout=self.timeout)
            logger.info(f"OpenAI client initialized with model: {self.model}")
        except Exception as e:
            raise OpenAIAuthenticationError(f"Failed to initialize OpenAI client: {str(e)}")

    def _handle_openai_error(self, error: Exception) -> None:
        """
        Convert OpenAI SDK exceptions to our custom exceptions.
        
        Args:
            error: The exception from OpenAI SDK
            
        Raises:
            OpenAIClientError: Appropriate subclass based on error type
        """
        if isinstance(error, AuthenticationError):
            logger.error("Authentication failed: Invalid API key")
            raise OpenAIAuthenticationError(
                "Authentication failed. Check your OpenAI API key."
            ) from error
        elif isinstance(error, RateLimitError):
            logger.warning("Rate limit exceeded")
            raise OpenAIRateLimitError(
                "Rate limit exceeded. Please try again later or upgrade your plan."
            ) from error
        elif isinstance(error, BadRequestError):
            logger.error(f"Validation error: {str(error)}")
            raise OpenAIValidationError(
                f"Invalid request: {str(error)}"
            ) from error
        elif isinstance(error, APIConnectionError):
            logger.error(f"Network connection error: {str(error)}")
            raise OpenAINetworkError(
                f"Network connection failed: {str(error)}"
            ) from error
        elif isinstance(error, APITimeoutError):
            logger.error(f"Request timeout: {str(error)}")
            raise OpenAITimeoutError(
                f"Request timed out after {self.timeout} seconds"
            ) from error
        elif isinstance(error, APIError):
            logger.error(f"OpenAI API error: {str(error)}")
            raise OpenAIClientError(
                f"OpenAI API error: {str(error)}"
            ) from error
        else:
            logger.error(f"Unexpected error: {str(error)}")
            raise OpenAIClientError(
                f"Unexpected error: {str(error)}"
            ) from error

    def _should_retry(self, error: Exception, attempt: int) -> bool:
        """
        Determine if a request should be retried.
        
        Args:
            error: The exception that occurred
            attempt: Current retry attempt number
            
        Returns:
            bool: True if should retry, False otherwise
        """
        if attempt >= self.max_retries:
            return False
        
        # Retry on rate limit, network, and timeout errors
        return isinstance(error, (
            RateLimitError,
            APIConnectionError,
            APITimeoutError,
        ))

    def _calculate_backoff_delay(self, attempt: int) -> float:
        """
        Calculate exponential backoff delay.
        
        Args:
            attempt: Current retry attempt number
            
        Returns:
            float: Delay in seconds
        """
        delay = self.retry_delay * (2 ** attempt)
        return min(delay, self.MAX_RETRY_DELAY)

    def send_prompt(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Send a prompt to OpenAI and return the assistant's response (synchronous).
        
        This method includes automatic retry with exponential backoff for transient errors.
        
        Args:
            prompt: The user prompt to send
            system_message: Optional system message to set context
            temperature: Sampling temperature (0.0-2.0), higher = more creative
            max_tokens: Maximum tokens in response (None = model default)
            **kwargs: Additional parameters to pass to the API
            
        Returns:
            str: The assistant's response text
            
        Raises:
            OpenAIAuthenticationError: If authentication fails
            OpenAIRateLimitError: If rate limit is exceeded after retries
            OpenAIValidationError: If request validation fails
            OpenAINetworkError: If network connection fails after retries
            OpenAITimeoutError: If request times out after retries
            OpenAIClientError: For other errors
            
        Example:
            >>> client = OpenAIClient()
            >>> response = client.send_prompt("Translate 'hello' to Spanish")
            >>> print(response)
            'hola'
        """
        if not prompt or not prompt.strip():
            raise OpenAIValidationError("Prompt cannot be empty")

        messages: List[Dict[str, str]] = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})

        attempt = 0
        last_error = None

        while attempt <= self.max_retries:
            try:
                logger.debug(f"Sending prompt (attempt {attempt + 1}/{self.max_retries + 1})")
                
                request_params = {
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    **kwargs,
                }
                if max_tokens is not None:
                    request_params["max_tokens"] = max_tokens
                
                response = self._client.chat.completions.create(**request_params)
                
                # Extract and return the assistant's message
                if response.choices and len(response.choices) > 0:
                    content = response.choices[0].message.content
                    if content:
                        logger.info("Successfully received response from OpenAI")
                        return content.strip()
                    else:
                        raise OpenAIClientError("Received empty response from OpenAI")
                else:
                    raise OpenAIClientError("No choices returned in OpenAI response")
                    
            except Exception as e:
                last_error = e
                
                if self._should_retry(e, attempt):
                    delay = self._calculate_backoff_delay(attempt)
                    logger.warning(
                        f"Retrying after error (attempt {attempt + 1}/{self.max_retries}): "
                        f"{str(e)}. Waiting {delay:.2f}s..."
                    )
                    time.sleep(delay)
                    attempt += 1
                else:
                    # Don't retry, handle the error immediately
                    self._handle_openai_error(e)
        
        # If we exhausted all retries
        if last_error:
            logger.error(f"All retry attempts exhausted after {self.max_retries} retries")
            self._handle_openai_error(last_error)
        
        raise OpenAIClientError("Failed to get response after all retries")

    async def send_prompt_async(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Send a prompt to OpenAI and return the assistant's response (asynchronous).
        
        This method includes automatic retry with exponential backoff for transient errors.
        
        Args:
            prompt: The user prompt to send
            system_message: Optional system message to set context
            temperature: Sampling temperature (0.0-2.0), higher = more creative
            max_tokens: Maximum tokens in response (None = model default)
            **kwargs: Additional parameters to pass to the API
            
        Returns:
            str: The assistant's response text
            
        Raises:
            OpenAIAuthenticationError: If authentication fails
            OpenAIRateLimitError: If rate limit is exceeded after retries
            OpenAIValidationError: If request validation fails
            OpenAINetworkError: If network connection fails after retries
            OpenAITimeoutError: If request times out after retries
            OpenAIClientError: For other errors
            
        Example:
            >>> client = OpenAIClient()
            >>> response = await client.send_prompt_async("Translate 'hello' to Spanish")
            >>> print(response)
            'hola'
        """
        if not prompt or not prompt.strip():
            raise OpenAIValidationError("Prompt cannot be empty")

        messages: List[Dict[str, str]] = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})

        attempt = 0
        last_error = None

        while attempt <= self.max_retries:
            try:
                logger.debug(f"Sending async prompt (attempt {attempt + 1}/{self.max_retries + 1})")
                
                request_params = {
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    **kwargs,
                }
                if max_tokens is not None:
                    request_params["max_tokens"] = max_tokens
                
                response = await self._async_client.chat.completions.create(**request_params)
                
                # Extract and return the assistant's message
                if response.choices and len(response.choices) > 0:
                    content = response.choices[0].message.content
                    if content:
                        logger.info("Successfully received async response from OpenAI")
                        return content.strip()
                    else:
                        raise OpenAIClientError("Received empty response from OpenAI")
                else:
                    raise OpenAIClientError("No choices returned in OpenAI response")
                    
            except Exception as e:
                last_error = e
                
                if self._should_retry(e, attempt):
                    delay = self._calculate_backoff_delay(attempt)
                    logger.warning(
                        f"Retrying async after error (attempt {attempt + 1}/{self.max_retries}): "
                        f"{str(e)}. Waiting {delay:.2f}s..."
                    )
                    await asyncio.sleep(delay)
                    attempt += 1
                else:
                    # Don't retry, handle the error immediately
                    self._handle_openai_error(e)
        
        # If we exhausted all retries
        if last_error:
            logger.error(f"All async retry attempts exhausted after {self.max_retries} retries")
            self._handle_openai_error(last_error)
        
        raise OpenAIClientError("Failed to get async response after all retries")

    def translate(
        self,
        text: str,
        target_language: str = "English",
        source_language: str = "auto-detect",
        style: str = "neutral",
        audience: str = "general",
    ) -> str:
        """
        Translate text to target language with optional style and audience adaptation.
        
        This is a convenience method that builds an appropriate prompt for translation.
        
        Args:
            text: Text to translate
            target_language: Target language for translation
            source_language: Source language (default: auto-detect)
            style: Translation style (formal, informal, neutral, professional, casual)
            audience: Target audience (general, business, academic, technical, etc.)
            
        Returns:
            str: Translated text
            
        Raises:
            OpenAIClientError: If translation fails
            
        Example:
            >>> client = OpenAIClient()
            >>> result = client.translate(
            ...     "Hello, how are you?",
            ...     target_language="Spanish",
            ...     style="formal"
            ... )
            >>> print(result)
            'Hola, ¿cómo está usted?'
        """
        system_message = (
            f"You are a professional translator. Translate the user's text to {target_language}. "
            f"Use a {style} style appropriate for a {audience} audience. "
            "Provide only the translation without explanations or additional commentary."
        )
        
        if source_language and source_language.lower() != "auto-detect":
            prompt = f"Translate the following text from {source_language} to {target_language}:\n\n{text}"
        else:
            prompt = f"Translate the following text to {target_language}:\n\n{text}"
        
        return self.send_prompt(
            prompt=prompt,
            system_message=system_message,
            temperature=0.3,  # Lower temperature for more consistent translations
        )

    async def translate_async(
        self,
        text: str,
        target_language: str = "English",
        source_language: str = "auto-detect",
        style: str = "neutral",
        audience: str = "general",
    ) -> str:
        """
        Translate text to target language asynchronously.
        
        This is an async convenience method that builds an appropriate prompt for translation.
        
        Args:
            text: Text to translate
            target_language: Target language for translation
            source_language: Source language (default: auto-detect)
            style: Translation style (formal, informal, neutral, professional, casual)
            audience: Target audience (general, business, academic, technical, etc.)
            
        Returns:
            str: Translated text
            
        Raises:
            OpenAIClientError: If translation fails
            
        Example:
            >>> client = OpenAIClient()
            >>> result = await client.translate_async(
            ...     "Hello, how are you?",
            ...     target_language="Spanish",
            ...     style="formal"
            ... )
            >>> print(result)
            'Hola, ¿cómo está usted?'
        """
        system_message = (
            f"You are a professional translator. Translate the user's text to {target_language}. "
            f"Use a {style} style appropriate for a {audience} audience. "
            "Provide only the translation without explanations or additional commentary."
        )
        
        if source_language and source_language.lower() != "auto-detect":
            prompt = f"Translate the following text from {source_language} to {target_language}:\n\n{text}"
        else:
            prompt = f"Translate the following text to {target_language}:\n\n{text}"
        
        return await self.send_prompt_async(
            prompt=prompt,
            system_message=system_message,
            temperature=0.3,  # Lower temperature for more consistent translations
        )

    def send_prompt_streaming(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ):
        """
        Send a prompt to OpenAI and stream the response (synchronous generator).
        
        This method provides streaming responses for real-time applications.
        
        Args:
            prompt: The user prompt to send
            system_message: Optional system message to set context
            temperature: Sampling temperature (0.0-2.0), higher = more creative
            max_tokens: Maximum tokens in response (None = model default)
            **kwargs: Additional parameters to pass to the API
            
        Yields:
            str: Chunks of the assistant's response text
            
        Raises:
            OpenAIAuthenticationError: If authentication fails
            OpenAIRateLimitError: If rate limit is exceeded after retries
            OpenAIValidationError: If request validation fails
            OpenAINetworkError: If network connection fails after retries
            OpenAITimeoutError: If request times out after retries
            OpenAIClientError: For other errors
            
        Example:
            >>> client = OpenAIClient()
            >>> for chunk in client.send_prompt_streaming("Tell me a story"):
            ...     print(chunk, end='')
        """
        if not prompt or not prompt.strip():
            raise OpenAIValidationError("Prompt cannot be empty")

        messages: List[Dict[str, str]] = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})

        attempt = 0
        last_error = None

        while attempt <= self.max_retries:
            try:
                logger.debug(f"Sending streaming prompt (attempt {attempt + 1}/{self.max_retries + 1})")
                
                request_params = {
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "stream": True,
                    **kwargs,
                }
                if max_tokens is not None:
                    request_params["max_tokens"] = max_tokens
                
                response_stream = self._client.chat.completions.create(**request_params)
                
                full_response = ""
                for chunk in response_stream:
                    if chunk.choices and len(chunk.choices) > 0:
                        delta = chunk.choices[0].delta
                        if delta.content:
                            content_chunk = delta.content
                            full_response += content_chunk
                            yield content_chunk
                
                if full_response:
                    logger.info("Successfully received streaming response from OpenAI")
                    return
                else:
                    raise OpenAIClientError("Received empty streaming response from OpenAI")
                    
            except Exception as e:
                last_error = e
                
                if self._should_retry(e, attempt):
                    delay = self._calculate_backoff_delay(attempt)
                    logger.warning(
                        f"Retrying streaming after error (attempt {attempt + 1}/{self.max_retries}): "
                        f"{str(e)}. Waiting {delay:.2f}s..."
                    )
                    time.sleep(delay)
                    attempt += 1
                else:
                    # Don't retry, handle the error immediately
                    self._handle_openai_error(e)
        
        # If we exhausted all retries
        if last_error:
            logger.error(f"All streaming retry attempts exhausted after {self.max_retries} retries")
            self._handle_openai_error(last_error)
        
        raise OpenAIClientError("Failed to get streaming response after all retries")

    async def send_prompt_streaming_async(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ):
        """
        Send a prompt to OpenAI and stream the response (asynchronous generator).
        
        This method provides streaming responses for real-time async applications.
        
        Args:
            prompt: The user prompt to send
            system_message: Optional system message to set context
            temperature: Sampling temperature (0.0-2.0), higher = more creative
            max_tokens: Maximum tokens in response (None = model default)
            **kwargs: Additional parameters to pass to the API
            
        Yields:
            str: Chunks of the assistant's response text
            
        Raises:
            OpenAIAuthenticationError: If authentication fails
            OpenAIRateLimitError: If rate limit is exceeded after retries
            OpenAIValidationError: If request validation fails
            OpenAINetworkError: If network connection fails after retries
            OpenAITimeoutError: If request times out after retries
            OpenAIClientError: For other errors
            
        Example:
            >>> client = OpenAIClient()
            >>> async for chunk in client.send_prompt_streaming_async("Tell me a story"):
            ...     print(chunk, end='')
        """
        if not prompt or not prompt.strip():
            raise OpenAIValidationError("Prompt cannot be empty")

        messages: List[Dict[str, str]] = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})

        attempt = 0
        last_error = None

        while attempt <= self.max_retries:
            try:
                logger.debug(f"Sending async streaming prompt (attempt {attempt + 1}/{self.max_retries + 1})")
                
                request_params = {
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "stream": True,
                    **kwargs,
                }
                if max_tokens is not None:
                    request_params["max_tokens"] = max_tokens
                
                response_stream = await self._async_client.chat.completions.create(**request_params)
                
                full_response = ""
                async for chunk in response_stream:
                    if chunk.choices and len(chunk.choices) > 0:
                        delta = chunk.choices[0].delta
                        if delta.content:
                            content_chunk = delta.content
                            full_response += content_chunk
                            yield content_chunk
                
                if full_response:
                    logger.info("Successfully received async streaming response from OpenAI")
                    return
                else:
                    raise OpenAIClientError("Received empty async streaming response from OpenAI")
                    
            except Exception as e:
                last_error = e
                
                if self._should_retry(e, attempt):
                    delay = self._calculate_backoff_delay(attempt)
                    logger.warning(
                        f"Retrying async streaming after error (attempt {attempt + 1}/{self.max_retries}): "
                        f"{str(e)}. Waiting {delay:.2f}s..."
                    )
                    await asyncio.sleep(delay)
                    attempt += 1
                else:
                    # Don't retry, handle the error immediately
                    self._handle_openai_error(e)
        
        # If we exhausted all retries
        if last_error:
            logger.error(f"All async streaming retry attempts exhausted after {self.max_retries} retries")
            self._handle_openai_error(last_error)
        
        raise OpenAIClientError("Failed to get async streaming response after all retries")

    def __repr__(self) -> str:
        """String representation of the client"""
        return (
            f"OpenAIClient(model='{self.model}', "
            f"max_retries={self.max_retries}, "
            f"timeout={self.timeout}s)"
        )
