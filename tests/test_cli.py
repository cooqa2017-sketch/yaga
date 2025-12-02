"""Tests for the CLI module"""

import pytest
from unittest.mock import MagicMock, patch, mock_open
import sys
import asyncio
from pathlib import Path

from src.cli import TranslatorCLI


class TestTranslatorCLI:
    """Test cases for TranslatorCLI"""
    
    @pytest.fixture
    def mock_translator_service(self):
        """Create a mock translator service"""
        service = MagicMock()
        service.get_supported_languages.return_value = ["English", "Spanish", "French"]
        service.translate.return_value = "Hola, mundo"
        service.translate_async = MagicMock()
        service.translate_streaming.return_value = iter(["Hola", ",", " mundo"])
        service.translate_streaming_async.return_value = iter(["Hola", ",", " mundo"])
        return service
    
    @pytest.fixture
    def cli(self):
        """Create a CLI instance"""
        return TranslatorCLI()
    
    def test_init_translator_success(self, cli):
        """Test successful translator initialization"""
        with patch('src.cli.TranslatorService') as mock_service_class:
            mock_service = MagicMock()
            mock_service_class.return_value = mock_service
            
            result = cli.init_translator()
            
            assert result is True
            assert cli.translator_service == mock_service
            mock_service_class.assert_called_once()
    
    def test_init_translator_failure(self, cli):
        """Test translator initialization failure"""
        with patch('src.cli.TranslatorService') as mock_service_class:
            mock_service_class.side_effect = Exception("API key error")
            
            with patch('builtins.print') as mock_print:
                result = cli.init_translator()
                
                assert result is False
                assert cli.translator_service is None
                mock_print.assert_called()
    
    def test_parse_style_valid(self, cli):
        """Test parsing valid style strings"""
        assert cli.parse_style("formal") == cli.parse_style("FORMAL")
        assert cli.parse_style("informal") == cli.parse_style("INFORMAL")
        assert cli.parse_style("neutral") == cli.parse_style("NEUTRAL")
    
    def test_parse_style_invalid(self, cli):
        """Test parsing invalid style strings"""
        with pytest.raises(ValueError, match="Invalid style"):
            cli.parse_style("invalid_style")
    
    def test_parse_audience_valid(self, cli):
        """Test parsing valid audience strings"""
        assert cli.parse_audience("general") == cli.parse_audience("GENERAL")
        assert cli.parse_audience("business") == cli.parse_audience("BUSINESS")
        assert cli.parse_audience("academic") == cli.parse_audience("ACADEMIC")
    
    def test_parse_audience_invalid(self, cli):
        """Test parsing invalid audience strings"""
        with pytest.raises(ValueError, match="Invalid audience"):
            cli.parse_audience("invalid_audience")
    
    def test_parse_youtube_audience_valid(self, cli):
        """Test parsing valid YouTube audience strings"""
        assert cli.parse_youtube_audience("gaming") == cli.parse_youtube_audience("GAMING")
        assert cli.parse_youtube_audience("tech review") == cli.parse_youtube_audience("TECH REVIEW")
        assert cli.parse_youtube_audience("beauty & fashion") == cli.parse_youtube_audience("BEAUTY & FASHION")
    
    def test_parse_youtube_audience_invalid(self, cli):
        """Test parsing invalid YouTube audience strings"""
        with pytest.raises(ValueError, match="Invalid YouTube audience"):
            cli.parse_youtube_audience("invalid_youtube_audience")
    
    @pytest.mark.asyncio
    async def test_translate_async_non_streaming(self, cli, mock_translator_service):
        """Test async translation without streaming"""
        cli.translator_service = mock_translator_service
        
        # Mock the async method properly
        async_mock = AsyncMock(return_value="Hola, mundo")
        mock_translator_service.translate_async = async_mock
        
        result = await cli.translate_async(
            text="Hello, world",
            target_language="Spanish",
            streaming=False
        )
        
        assert result == "Hola, mundo"
        async_mock.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_translate_async_streaming(self, cli, mock_translator_service):
        """Test async translation with streaming"""
        cli.translator_service = mock_translator_service
        
        # Mock the streaming async method properly
        async def mock_streaming_async(*args, **kwargs):
            for chunk in ["Hola", ",", " mundo"]:
                yield chunk
        
        mock_translator_service.translate_streaming_async = mock_streaming_async
        
        with patch('builtins.print') as mock_print:
            result = await cli.translate_async(
                text="Hello, world",
                target_language="Spanish",
                streaming=True
            )
            
            assert result == "Hola, mundo"
            mock_print.assert_called()
    
    def test_translate_sync_non_streaming(self, cli, mock_translator_service):
        """Test sync translation without streaming"""
        cli.translator_service = mock_translator_service
        
        result = cli.translate_sync(
            text="Hello, world",
            target_language="Spanish",
            streaming=False
        )
        
        assert result == "Hola, mundo"
        mock_translator_service.translate.assert_called_once()
    
    def test_translate_sync_streaming(self, cli, mock_translator_service):
        """Test sync translation with streaming"""
        cli.translator_service = mock_translator_service
        mock_translator_service.translate_streaming.return_value = iter(["Hola", ",", " mundo"])
        
        with patch('builtins.print') as mock_print:
            result = cli.translate_sync(
                text="Hello, world",
                target_language="Spanish",
                streaming=True
            )
            
            assert result == "Hola, mundo"
            mock_translator_service.translate_streaming.assert_called_once()
            # Check that streaming output was printed
            mock_print.assert_called()
    
    def test_read_input_file_success(self, cli):
        """Test successful input file reading"""
        test_content = "Hello from file"
        
        with patch("builtins.open", mock_open(read_data=test_content)):
            result = cli.read_input_file("test.txt")
            
            assert result == test_content
    
    def test_read_input_file_not_found(self, cli):
        """Test reading non-existent input file"""
        with patch("builtins.open", side_effect=FileNotFoundError):
            with pytest.raises(FileNotFoundError, match="Input file not found"):
                cli.read_input_file("nonexistent.txt")
    
    def test_write_output_file_success(self, cli):
        """Test successful output file writing"""
        test_content = "Hello world"
        
        with patch("builtins.open", mock_open()) as mock_file:
            with patch("pathlib.Path.mkdir") as mock_mkdir:
                cli.write_output_file("output.txt", test_content)
                
                mock_file.assert_called_once_with("output.txt", 'w', encoding='utf-8')
                mock_mkdir.assert_called_once()
    
    def test_write_output_file_error(self, cli):
        """Test output file writing error"""
        with patch("builtins.open", side_effect=IOError("Permission denied")):
            with pytest.raises(IOError, match="Error writing output file"):
                cli.write_output_file("/protected/output.txt", "content")
    
    @patch('sys.stdin.read')
    @patch('src.cli.TranslatorCLI.translate_sync')
    def test_run_with_text_argument(self, mock_translate, cli, mock_translator_service):
        """Test CLI run with text argument"""
        cli.translator_service = mock_translator_service
        mock_translate.return_value = "Hola, mundo"
        
        cli.run(["Hello, world", "--target-language", "Spanish"])
        
        mock_translate.assert_called_once()
        call_args = mock_translate.call_args
        assert call_args[1]["text"] == "Hello, world"
        assert call_args[1]["target_language"] == "Spanish"
    
    @patch('sys.stdin.read')
    @patch('src.cli.TranslatorCLI.translate_sync')
    @patch('src.cli.TranslatorCLI.read_input_file')
    def test_run_with_input_file(self, mock_read_file, mock_translate, cli, mock_translator_service):
        """Test CLI run with input file"""
        cli.translator_service = mock_translator_service
        mock_read_file.return_value = "Hello from file"
        mock_translate.return_value = "Hola desde archivo"
        
        with patch('src.cli.TranslatorCLI.init_translator', return_value=True):
            cli.run(["--input-file", "input.txt", "--target-language", "Spanish"])
        
        mock_read_file.assert_called_once_with("input.txt")
        mock_translate.assert_called_once()
        call_args = mock_translate.call_args
        assert call_args[1]["text"] == "Hello from file"
    
    @patch('sys.stdin.read')
    @patch('src.cli.TranslatorCLI.translate_sync')
    @patch('src.cli.TranslatorCLI.write_output_file')
    def test_run_with_output_file(self, mock_write_file, mock_translate, cli, mock_translator_service):
        """Test CLI run with output file"""
        cli.translator_service = mock_translator_service
        mock_translate.return_value = "Hola, mundo"
        
        cli.run(["Hello, world", "--target-language", "Spanish", "--output-file", "output.txt"])
        
        mock_write_file.assert_called_once_with("output.txt", "Hola, mundo")
    
    def test_handle_list_languages(self, cli, mock_translator_service):
        """Test list languages command"""
        cli.translator_service = mock_translator_service
        mock_translator_service.get_supported_languages.return_value = ["English", "Spanish", "French"]
        
        with patch('builtins.print') as mock_print:
            cli.handle_list_command(MagicMock(list_type="languages"))
            
            mock_print.assert_called()
            # Check that languages were printed
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("English" in call for call in print_calls)
            assert any("Spanish" in call for call in print_calls)
    
    def test_handle_list_styles(self, cli):
        """Test list styles command"""
        with patch('builtins.print') as mock_print:
            cli.handle_list_command(MagicMock(list_type="styles"))
            
            mock_print.assert_called()
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("formal" in call for call in print_calls)
            assert any("informal" in call for call in print_calls)
    
    def test_handle_list_audiences(self, cli):
        """Test list audiences command"""
        with patch('builtins.print') as mock_print:
            cli.handle_list_command(MagicMock(list_type="audiences"))
            
            mock_print.assert_called()
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("general" in call for call in print_calls)
            assert any("business" in call for call in print_calls)
    
    def test_handle_list_youtube(self, cli):
        """Test list YouTube audiences command"""
        with patch('builtins.print') as mock_print:
            cli.handle_list_command(MagicMock(list_type="youtube"))
            
            mock_print.assert_called()
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("gaming" in call for call in print_calls)
            assert any("educational" in call for call in print_calls)
    
    def test_create_parser(self, cli):
        """Test argument parser creation"""
        parser = cli.create_parser()
        
        # Test basic arguments
        args = parser.parse_args(["Hello", "--target-language", "Spanish"])
        assert args.text == "Hello"
        assert args.target_language == "Spanish"
        assert args.source_language == "auto-detect"
        assert args.style == "neutral"
        
        # Test list command
        args = parser.parse_args(["list", "languages"])
        assert args.command == "list"
        assert args.list_type == "languages"
    
    def test_run_invalid_style(self, cli, mock_translator_service):
        """Test CLI run with invalid style"""
        cli.translator_service = mock_translator_service
        
        with patch('builtins.print') as mock_print:
            with pytest.raises(SystemExit):
                cli.run(["Hello", "--target-language", "Spanish", "--style", "invalid"])
    
    @patch('sys.stdin.read')
    def test_run_no_text(self, cli, mock_translator_service):
        """Test CLI run with no text provided"""
        cli.translator_service = mock_translator_service
        mock_stdin = MagicMock()
        mock_stdin.read.return_value = ""
        
        with patch('sys.stdin', mock_stdin):
            with patch('builtins.print') as mock_print:
                with pytest.raises(SystemExit):
                    cli.run(["--target-language", "Spanish"])
                
                # Check that error message was printed
                mock_print.assert_called()
                error_call = str(mock_print.call_args_list[-1])
                assert "No text to translate" in error_call
    
    @patch('src.cli.TranslatorCLI.translate_sync')
    def test_run_translation_error(self, mock_translate, cli, mock_translator_service):
        """Test CLI run with translation error"""
        from src.utils.translator import TranslationError
        
        cli.translator_service = mock_translator_service
        mock_translate.side_effect = TranslationError("API error")
        
        with patch('builtins.print') as mock_print:
            with pytest.raises(SystemExit):
                cli.run(["Hello", "--target-language", "Spanish"])
            
            # Check that error message was printed
            mock_print.assert_called()
            error_call = str(mock_print.call_args_list[-1])
            assert "Translation error" in error_call
    
    @pytest.mark.asyncio
    async def test_run_async_mode(self, cli, mock_translator_service):
        """Test CLI run in async mode"""
        cli.translator_service = mock_translator_service
        mock_translator_service.translate_async.return_value = "Hola, mundo"
        
        with patch('asyncio.run') as mock_run:
            cli.run(["Hello", "--target-language", "Spanish", "--async-mode"])
            
            mock_run.assert_called_once()
    
    def test_run_with_youtube_audience(self, cli, mock_translator_service):
        """Test CLI run with YouTube audience"""
        cli.translator_service = mock_translator_service
        
        with patch('src.cli.TranslatorCLI.translate_sync') as mock_translate:
            mock_translate.return_value = "Hola, gamers"
            
            cli.run(["Hello gamers", "--target-language", "Spanish", "--youtube-audience", "gaming"])
            
            mock_translate.assert_called_once()
            call_args = mock_translate.call_args
            assert call_args[1]["youtube_audience"] is not None
            assert call_args[1]["audience"] is None  # Should be None when YouTube audience is specified