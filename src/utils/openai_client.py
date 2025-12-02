"""OpenAI API client for translation"""

import os
import logging
import openai

logger = logging.getLogger(__name__)


class TranslationClient:
    """Client for OpenAI translation services"""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            logger.warning("OPENAI_API_KEY not set in environment")
        openai.api_key = self.api_key

    def translate(self, text: str, target_language: str = "English") -> str:
        """
        Translate text to target language

        Args:
            text: Text to translate
            target_language: Target language for translation

        Returns:
            Translated text or error message
        """
        if not self.api_key:
            return "Error: OpenAI API key not configured"

        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a professional translator. Translate the user's text to {target_language}.",
                    },
                    {"role": "user", "content": text},
                ],
                temperature=0.3,
            )
            return response.choices[0].message.content
        except openai.error.AuthenticationError:
            logger.error("Authentication error: Invalid API key")
            return "Error: Authentication failed. Check your OpenAI API key."
        except openai.error.RateLimitError:
            logger.error("Rate limit exceeded")
            return "Error: Rate limit exceeded. Please try again later."
        except Exception as e:
            logger.error(f"Translation error: {str(e)}")
            return f"Error: {str(e)}"
