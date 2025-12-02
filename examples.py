#!/usr/bin/env python3
"""Example usage of the translator service

This script demonstrates how to use the translator service programmatically
with various options and configurations.
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from src.utils import (
    TranslatorService,
    TranslationStyle,
    TargetAudience,
    YouTubeAudience,
    OpenAIAuthenticationError
)


def example_basic_translation():
    """Example of basic translation"""
    print("=== Basic Translation Example ===")
    
    try:
        # Initialize translator service
        translator = TranslatorService()
        
        # Simple translation
        result = translator.translate(
            text="Hello, how are you today?",
            target_language="Spanish"
        )
        print(f"English: Hello, how are you today?")
        print(f"Spanish: {result}")
        print()
        
    except OpenAIAuthenticationError:
        print("Error: OpenAI API key not found. Please set OPENAI_API_KEY environment variable.")
    except Exception as e:
        print(f"Error: {str(e)}")


def example_style_adaptation():
    """Example of translation with style adaptation"""
    print("=== Style Adaptation Example ===")
    
    try:
        translator = TranslatorService()
        
        text = "I would like to request a meeting with you."
        
        # Formal style
        formal_result = translator.translate(
            text=text,
            target_language="French",
            style=TranslationStyle.FORMAL
        )
        
        # Informal style
        informal_result = translator.translate(
            text=text,
            target_language="French",
            style=TranslationStyle.INFORMAL
        )
        
        print(f"Original: {text}")
        print(f"Formal French: {formal_result}")
        print(f"Informal French: {informal_result}")
        print()
        
    except OpenAIAuthenticationError:
        print("Error: OpenAI API key not found.")
    except Exception as e:
        print(f"Error: {str(e)}")


def example_audience_adaptation():
    """Example of translation with audience adaptation"""
    print("=== Audience Adaptation Example ===")
    
    try:
        translator = TranslatorService()
        
        text = "The algorithm processes the data and generates a comprehensive report."
        
        # Technical audience
        technical_result = translator.translate(
            text=text,
            target_language="German",
            audience=TargetAudience.TECHNICAL
        )
        
        # General audience
        general_result = translator.translate(
            text=text,
            target_language="German",
            audience=TargetAudience.GENERAL
        )
        
        print(f"Original: {text}")
        print(f"Technical German: {technical_result}")
        print(f"General German: {general_result}")
        print()
        
    except OpenAIAuthenticationError:
        print("Error: OpenAI API key not found.")
    except Exception as e:
        print(f"Error: {str(e)}")


def example_youtube_adaptation():
    """Example of translation with YouTube audience adaptation"""
    print("=== YouTube Audience Adaptation Example ===")
    
    try:
        translator = TranslatorService()
        
        text = "Hey guys, welcome back to my channel! Today we're going to explore some amazing coding techniques."
        
        # Gaming audience
        gaming_result = translator.translate(
            text=text,
            target_language="Spanish",
            youtube_audience=YouTubeAudience.GAMING
        )
        
        # Educational audience
        educational_result = translator.translate(
            text=text,
            target_language="Spanish",
            youtube_audience=YouTubeAudience.EDUCATIONAL
        )
        
        print(f"Original: {text}")
        print(f"Gaming Spanish: {gaming_result}")
        print(f"Educational Spanish: {educational_result}")
        print()
        
    except OpenAIAuthenticationError:
        print("Error: OpenAI API key not found.")
    except Exception as e:
        print(f"Error: {str(e)}")


async def example_async_translation():
    """Example of async translation"""
    print("=== Async Translation Example ===")
    
    try:
        translator = TranslatorService()
        
        # Async translation
        result = await translator.translate_async(
            text="This is an example of asynchronous translation.",
            target_language="Italian",
            style=TranslationStyle.PROFESSIONAL
        )
        
        print(f"English: This is an example of asynchronous translation.")
        print(f"Professional Italian: {result}")
        print()
        
    except OpenAIAuthenticationError:
        print("Error: OpenAI API key not found.")
    except Exception as e:
        print(f"Error: {str(e)}")


def example_streaming_translation():
    """Example of streaming translation for long text"""
    print("=== Streaming Translation Example ===")
    
    try:
        translator = TranslatorService()
        
        # Long text that will be chunked
        long_text = """
        Artificial intelligence (AI) is a rapidly evolving field that encompasses various subfields including machine learning, 
        deep learning, natural language processing, computer vision, and robotics. Machine learning algorithms enable systems 
        to learn and improve from experience without being explicitly programmed. Deep learning, a subset of machine learning, 
        uses neural networks with multiple layers to analyze various forms of data. Natural language processing allows machines 
        to understand, interpret, and generate human language. Computer vision enables machines to interpret and make decisions 
        based on visual data. Robotics combines AI with physical systems to create intelligent machines that can interact with 
        the physical world. The applications of AI are vast and continue to expand across industries such as healthcare, 
        finance, transportation, education, and entertainment. As AI technology advances, it raises important questions about 
        ethics, privacy, job displacement, and the future of human-machine collaboration.
        """
        
        print("Translating long text with streaming:")
        print("-" * 50)
        
        # Streaming translation
        result_chunks = []
        for chunk in translator.translate_streaming(
            text=long_text.strip(),
            target_language="Japanese",
            style=TranslationStyle.NEUTRAL,
            progress_callback=lambda msg: print(f"\nProgress: {msg}")
        ):
            print(chunk, end="", flush=True)
            result_chunks.append(chunk)
        
        print("\n" + "-" * 50)
        print("Streaming translation completed!")
        print(f"Total chunks: {len(result_chunks)}")
        print()
        
    except OpenAIAuthenticationError:
        print("Error: OpenAI API key not found.")
    except Exception as e:
        print(f"Error: {str(e)}")


def example_language_validation():
    """Example of language validation"""
    print("=== Language Validation Example ===")
    
    try:
        translator = TranslatorService()
        
        # Test language validation
        print("Testing language validation:")
        
        # Valid languages
        valid_languages = ["English", "spanish", "FRENCH", "auto-detect"]
        for lang in valid_languages:
            try:
                validated = translator.validate_language(lang)
                print(f"  '{lang}' -> '{validated}' ✓")
            except Exception as e:
                print(f"  '{lang}' -> ERROR: {str(e)}")
        
        # Invalid languages
        invalid_languages = ["InvalidLang", "", "   "]
        for lang in invalid_languages:
            try:
                validated = translator.validate_language(lang)
                print(f"  '{lang}' -> '{validated}' ✓")
            except Exception as e:
                print(f"  '{lang}' -> ERROR: {str(e)}")
        
        # Check supported languages
        print(f"\nTotal supported languages: {len(translator.get_supported_languages())}")
        print(f"Is 'Klingon' supported? {translator.is_language_supported('Klingon')}")
        print(f"Is 'Spanish' supported? {translator.is_language_supported('Spanish')}")
        print()
        
    except OpenAIAuthenticationError:
        print("Error: OpenAI API key not found.")
    except Exception as e:
        print(f"Error: {str(e)}")


def main():
    """Run all examples"""
    print("Translator Service Examples")
    print("=" * 50)
    print()
    
    # Check if API key is available
    if not os.getenv("OPENAI_API_KEY"):
        print("Warning: OPENAI_API_KEY environment variable not set.")
        print("Please set it to run the examples with real API calls.")
        print("The examples will show error messages but demonstrate the API structure.")
        print()
    
    # Run examples
    example_basic_translation()
    example_style_adaptation()
    example_audience_adaptation()
    example_youtube_adaptation()
    
    # Run async example
    print("Running async example...")
    asyncio.run(example_async_translation())
    
    # Run streaming example
    example_streaming_translation()
    
    # Run validation example
    example_language_validation()
    
    print("All examples completed!")


if __name__ == "__main__":
    main()