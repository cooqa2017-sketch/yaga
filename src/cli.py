"""Command-line interface for the translator application

This module provides a comprehensive CLI for the translator service with support for
various translation options, streaming output, and batch processing.
"""

import argparse
import asyncio
import sys
import os
from typing import Optional
from pathlib import Path

from src.utils.translator import (
    TranslatorService,
    TranslationStyle,
    TargetAudience,
    YouTubeAudience,
    TranslatorError,
    LanguageValidationError,
    TranslationError
)


class TranslatorCLI:
    """Command-line interface for the translator service"""
    
    def __init__(self):
        self.translator_service = None
    
    def init_translator(self) -> bool:
        """Initialize the translator service
        
        Returns:
            bool: True if initialization successful, False otherwise
        """
        try:
            self.translator_service = TranslatorService()
            return True
        except Exception as e:
            print(f"Error: Failed to initialize translator service: {str(e)}", file=sys.stderr)
            print("Please check your OpenAI API key configuration.", file=sys.stderr)
            return False
    
    def parse_style(self, style_str: str) -> TranslationStyle:
        """Parse style string to TranslationStyle enum"""
        try:
            return TranslationStyle(style_str.lower())
        except ValueError:
            valid_styles = [s.value for s in TranslationStyle]
            raise ValueError(f"Invalid style '{style_str}'. Valid styles: {', '.join(valid_styles)}")
    
    def parse_audience(self, audience_str: str) -> TargetAudience:
        """Parse audience string to TargetAudience enum"""
        try:
            return TargetAudience(audience_str.lower())
        except ValueError:
            valid_audiences = [a.value for a in TargetAudience]
            raise ValueError(f"Invalid audience '{audience_str}'. Valid audiences: {', '.join(valid_audiences)}")
    
    def parse_youtube_audience(self, youtube_audience_str: str) -> YouTubeAudience:
        """Parse YouTube audience string to YouTubeAudience enum"""
        try:
            # Convert spaces to underscores and ampersands to underscores
            normalized = youtube_audience_str.lower().replace(" & ", "_").replace(" &", "_").replace(" ", "_")
            return YouTubeAudience(normalized)
        except ValueError:
            valid_audiences = [a.value for a in YouTubeAudience]
            raise ValueError(f"Invalid YouTube audience '{youtube_audience_str}'. Valid audiences: {', '.join(valid_audiences)}")
    
    async def translate_async(
        self,
        text: str,
        target_language: str,
        source_language: str = "auto-detect",
        style: TranslationStyle = TranslationStyle.NEUTRAL,
        audience: Optional[TargetAudience] = None,
        youtube_audience: Optional[YouTubeAudience] = None,
        streaming: bool = False
    ) -> str:
        """Perform translation with optional streaming"""
        
        if streaming:
            print("Streaming translation:")
            print("-" * 50)
            
            result_chunks = []
            async for chunk in self.translator_service.translate_streaming_async(
                text=text,
                target_language=target_language,
                source_language=source_language,
                style=style,
                audience=audience,
                youtube_audience=youtube_audience,
                progress_callback=lambda msg: print(f"\r{msg}", end="", flush=True)
            ):
                print(chunk, end="", flush=True)
                result_chunks.append(chunk)
            
            print()  # New line after streaming
            print("-" * 50)
            return "".join(result_chunks)
        else:
            return await self.translator_service.translate_async(
                text=text,
                target_language=target_language,
                source_language=source_language,
                style=style,
                audience=audience,
                youtube_audience=youtube_audience,
                progress_callback=lambda msg: print(f"\r{msg}", end="", flush=True)
            )
    
    def translate_sync(
        self,
        text: str,
        target_language: str,
        source_language: str = "auto-detect",
        style: TranslationStyle = TranslationStyle.NEUTRAL,
        audience: Optional[TargetAudience] = None,
        youtube_audience: Optional[YouTubeAudience] = None,
        streaming: bool = False
    ) -> str:
        """Perform translation with optional streaming (synchronous)"""
        
        if streaming:
            print("Streaming translation:")
            print("-" * 50)
            
            result_chunks = []
            for chunk in self.translator_service.translate_streaming(
                text=text,
                target_language=target_language,
                source_language=source_language,
                style=style,
                audience=audience,
                youtube_audience=youtube_audience,
                progress_callback=lambda msg: print(f"\r{msg}", end="", flush=True)
            ):
                print(chunk, end="", flush=True)
                result_chunks.append(chunk)
            
            print()  # New line after streaming
            print("-" * 50)
            return "".join(result_chunks)
        else:
            return self.translator_service.translate(
                text=text,
                target_language=target_language,
                source_language=source_language,
                style=style,
                audience=audience,
                youtube_audience=youtube_audience,
                progress_callback=lambda msg: print(f"\r{msg}", end="", flush=True)
            )
    
    def read_input_file(self, file_path: str) -> str:
        """Read text from input file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"Input file not found: {file_path}")
        except Exception as e:
            raise IOError(f"Error reading input file: {str(e)}")
    
    def write_output_file(self, file_path: str, content: str):
        """Write content to output file"""
        try:
            # Create directory if it doesn't exist
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        except Exception as e:
            raise IOError(f"Error writing output file: {str(e)}")
    
    def run(self, args=None):
        """Run the CLI application"""
        parser = self.create_parser()
        parsed_args = parser.parse_args(args)
        
        # Initialize translator service
        if not self.init_translator():
            sys.exit(1)
        
        # Handle list command
        if parsed_args.command == "list":
            self.handle_list_command(parsed_args)
            return
        
        # Validate that target language is provided for translation commands
        if not parsed_args.target_language:
            parser.error("--target-language is required for translation")
            sys.exit(1)
        
        # Get text to translate
        if parsed_args.input_file:
            try:
                text = self.read_input_file(parsed_args.input_file)
            except Exception as e:
                print(f"Error reading input file: {str(e)}", file=sys.stderr)
                sys.exit(1)
        elif parsed_args.text:
            text = parsed_args.text
        else:
            # Read from stdin
            print("Enter text to translate (Ctrl+D to finish):")
            try:
                text = sys.stdin.read()
            except KeyboardInterrupt:
                print("\nTranslation cancelled.")
                sys.exit(0)
        
        if not text.strip():
            print("Error: No text to translate.", file=sys.stderr)
            sys.exit(1)
        
        # Parse translation options
        try:
            style = self.parse_style(parsed_args.style)
            audience = self.parse_audience(parsed_args.audience) if parsed_args.audience and not parsed_args.youtube_audience else None
            youtube_audience = self.parse_youtube_audience(parsed_args.youtube_audience) if parsed_args.youtube_audience else None
        except ValueError as e:
            print(f"Error: {str(e)}", file=sys.stderr)
            sys.exit(1)
        
        # Perform translation
        try:
            if parsed_args.async_mode:
                result = asyncio.run(self.translate_async(
                    text=text,
                    target_language=parsed_args.target_language,
                    source_language=parsed_args.source_language,
                    style=style,
                    audience=audience,
                    youtube_audience=youtube_audience,
                    streaming=parsed_args.streaming
                ))
            else:
                result = self.translate_sync(
                    text=text,
                    target_language=parsed_args.target_language,
                    source_language=parsed_args.source_language,
                    style=style,
                    audience=audience,
                    youtube_audience=youtube_audience,
                    streaming=parsed_args.streaming
                )
            
            # Output result
            if parsed_args.output_file:
                try:
                    self.write_output_file(parsed_args.output_file, result)
                    print(f"Translation saved to: {parsed_args.output_file}")
                except Exception as e:
                    print(f"Error writing output file: {str(e)}", file=sys.stderr)
                    sys.exit(1)
            else:
                if not parsed_args.streaming:  # Don't print if already streamed
                    print(result)
            
        except TranslatorError as e:
            print(f"Translation error: {str(e)}", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Unexpected error: {str(e)}", file=sys.stderr)
            sys.exit(1)
    
    def handle_list_command(self, args):
        """Handle the list command"""
        if args.list_type == "languages":
            languages = self.translator_service.get_supported_languages()
            print("Supported languages:")
            for lang in sorted(languages):
                print(f"  - {lang}")
        elif args.list_type == "styles":
            print("Supported styles:")
            for style in TranslationStyle:
                print(f"  - {style.value}")
        elif args.list_type == "audiences":
            print("Supported audiences:")
            for audience in TargetAudience:
                print(f"  - {audience.value}")
        elif args.list_type == "youtube":
            print("Supported YouTube audiences:")
            for audience in YouTubeAudience:
                print(f"  - {audience.value}")
        else:
            print("Unknown list type. Available: languages, styles, audiences, youtube")
    
    def create_parser(self) -> argparse.ArgumentParser:
        """Create the argument parser"""
        parser = argparse.ArgumentParser(
            description="Translate text with style and audience adaptations",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # Simple translation
  translator-cli "Hello, world!" --target-language Spanish

  # With style adaptation
  translator-cli "Hello, world!" --target-language Spanish --style formal

  # With YouTube audience adaptation
  translator-cli "Hey guys, welcome to my channel!" --target-language Spanish --youtube-audience gaming

  # Translate from file with streaming
  translator-cli --input-file input.txt --target-language French --streaming

  # List supported options
  translator-cli list languages
  translator-cli list styles
            """
        )
        
        # Subcommands
        subparsers = parser.add_subparsers(dest="command", help="Available commands")
        
        # List command
        list_parser = subparsers.add_parser("list", help="List supported options")
        list_parser.add_argument(
            "list_type",
            choices=["languages", "styles", "audiences", "youtube"],
            help="What to list"
        )
        
        # Translation arguments (only for non-list commands)
        parser.add_argument(
            "text",
            nargs="?",
            help="Text to translate (if not provided, reads from stdin or --input-file)"
        )
        
        parser.add_argument(
            "--target-language", "-t",
            help="Target language for translation"
        )
        
        parser.add_argument(
            "--source-language", "-s",
            default="auto-detect",
            help="Source language (default: auto-detect)"
        )
        
        parser.add_argument(
            "--style",
            default="neutral",
            choices=["formal", "informal", "neutral", "professional", "casual"],
            help="Translation style (default: neutral)"
        )
        
        parser.add_argument(
            "--audience", "-a",
            choices=["general", "business", "academic", "technical", "marketing", "legal", "medical", "creative"],
            help="Target audience"
        )
        
        parser.add_argument(
            "--youtube-audience", "-y",
            choices=["general", "educational", "entertainment", "gaming", "tech_review", "beauty_fashion", "cooking", "travel", "fitness", "finance"],
            help="YouTube-specific audience (overrides --audience)"
        )
        
        parser.add_argument(
            "--input-file", "-i",
            help="Input file containing text to translate"
        )
        
        parser.add_argument(
            "--output-file", "-o",
            help="Output file for translation result"
        )
        
        parser.add_argument(
            "--streaming",
            action="store_true",
            help="Use streaming output for long texts"
        )
        
        parser.add_argument(
            "--async-mode",
            action="store_true",
            help="Use asynchronous mode"
        )
        
        return parser


def main():
    """Main entry point for CLI"""
    cli = TranslatorCLI()
    cli.run()


if __name__ == "__main__":
    main()