# macOS M1 Translator Tool

A comprehensive PyQt5-based desktop translator application for macOS M1 that leverages OpenAI's API to provide powerful translation capabilities with style adaptations and audience targeting.

## Features

### Core Translation Capabilities
- **Multi-language Support**: Translate between 15+ languages including English, Spanish, French, German, Chinese, Japanese, Korean, and more
- **Style Adaptations**: Choose from formal, informal, neutral, professional, or casual translation styles
- **Audience Targeting**: Adapt translations for specific audiences (general, business, academic, technical, marketing, legal, medical, creative)
- **YouTube Audience Adaptation**: Specialized adaptations for YouTube content creators (gaming, educational, entertainment, tech review, beauty & fashion, cooking, travel, fitness, finance)
- **Streaming Support**: Real-time streaming translation for long texts
- **Language Validation**: Comprehensive language validation with helpful error messages
- **Graceful Error Handling**: Robust error handling with user-friendly feedback

### User Interfaces
- **Desktop GUI**: Clean, intuitive PyQt5 interface with real-time progress updates
- **Command-line Interface**: Full-featured CLI for batch processing and automation
- **Programmatic API**: Complete Python API for integration into other applications

### Technical Features
- **Async/Sync Support**: Both synchronous and asynchronous API operations
- **Streaming API**: Real-time streaming for long texts and live applications
- **Retry Logic**: Automatic retry with exponential backoff for transient errors
- **Comprehensive Testing**: Full test coverage with pytest
- **Type Hints**: Complete type annotations for better IDE support
- **Modern OpenAI SDK**: Uses the latest OpenAI Python SDK with GPT-4o-mini

## System Requirements

- macOS 11.0 or later (optimized for M1/M2/M3 Macs)
- Python 3.9 or later (native ARM64 build recommended for M1)

## Prerequisites on macOS M1

### 1. Install Python 3.9+ (Native ARM64 Build)

**Option A: Using Homebrew (Recommended)**

```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Verify Homebrew installation
arch  # Should show "arm64"

# Install Python 3.11 (recommended for M1)
brew install python@3.11

# Verify installation
python3.11 --version
which python3.11  # Verify it's native ARM64
```

**Option B: Using Official Python Installer**

Download the native ARM64 build from [python.org](https://www.python.org/downloads/mac-osx/) (look for "macOS installer for Apple Silicon").

### 2. Create a Virtual Environment

```bash
# Navigate to the project directory
cd /path/to/translator

# Create virtual environment using Python 3.11
python3.11 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip, setuptools, and wheel
pip install --upgrade pip setuptools wheel
```

## Installation

### 1. Clone and Setup

```bash
# Clone the repository (if not already done)
git clone <repository-url>
cd translator

# Activate virtual environment (if not already activated)
source venv/bin/activate
```

### 2. Install Dependencies

```bash
# Install required packages
pip install -r requirements.txt
```

### 3. Configure Environment & API Key

The application requires an OpenAI API key to function. Follow these steps to configure it securely:

#### Getting Your OpenAI API Key

1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign in or create an account
3. Navigate to API Keys section
4. Click "Create new secret key"
5. Copy the key immediately (you won't be able to see it again)

#### Secure Configuration

**NEVER** commit your API key to version control. Always use environment variables.

```bash
# Copy template to .env
cp .env.template .env

# Edit .env and add your OpenAI API key
nano .env  # or use your preferred editor (vim, code, etc.)
```

Your `.env` file should contain:

```env
# OpenAI API Configuration
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Application Settings (optional)
DEBUG=False
LOG_LEVEL=INFO
```

#### Security Best Practices

- ✅ Store API key in `.env` file (already in `.gitignore`)
- ✅ Set appropriate file permissions: `chmod 600 .env`
- ✅ Never share your API key in screenshots or logs
- ✅ Rotate keys if compromised
- ❌ Never hardcode API keys in source code
- ❌ Never commit `.env` file to version control
- ❌ Never share API keys via unsecured channels

```bash
# Set secure permissions on .env file
chmod 600 .env
```

## Quick Start

### Launch the Application

```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Run the application
python main.py
```

The GUI window should appear on your screen. Enter text in the input field and click "Translate" to begin.

## Project Structure

```
translator/
├── main.py                 # Entry point script
├── requirements.txt        # Python dependencies
├── .env.template          # Environment variables template
├── README.md              # This file
├── src/
│   ├── __init__.py        # Package initialization
│   ├── app.py             # Main application logic
│   ├── gui/               # GUI components
│   │   ├── __init__.py
│   │   └── main_window.py # Main window implementation
│   └── utils/             # Utility modules
│       ├── __init__.py
│       └── openai_client.py # OpenAI API client (sync + async, retry logic)
└── .gitignore            # Git ignore file
```

## OpenAI GPT-4o-mini Client

The `src/utils/openai_client.py` module centralizes all communication with OpenAI's
[gpt-4o-mini](https://platform.openai.com/docs/models#gpt-4o-mini) model via the official
OpenAI Python SDK.

### Key Features

- ✅ Supports **both synchronous and asynchronous** prompt execution
- ✅ Built-in **exponential backoff and retry** for transient failures
- ✅ Detailed, descriptive exceptions for auth, quota, network, timeout, and validation issues
- ✅ Convenience helpers for translation workflows with style/audience controls
- ✅ Automatically loads the API key from `OPENAI_API_KEY` environment variable or `.env`

### Usage Example

```python
from src.utils.openai_client import OpenAIClient, OpenAIClientError

client = OpenAIClient()

try:
    translation = client.translate(
        "Good morning, team!",
        target_language="Spanish",
        style="professional",
        audience="business",
    )
    print(translation)
except OpenAIClientError as exc:
    print(f"Translation failed: {exc}")
```

#### Async Example

```python
import asyncio
from src.utils.openai_client import OpenAIClient

async def async_translate():
    client = OpenAIClient()
    result = await client.send_prompt_async("Summarize the following article...")
    print(result)

asyncio.run(async_translate())
```

### Error Handling & Exceptions

The OpenAI client raises specific exceptions for different error types:

| Exception | When Raised |
|-----------|-------------|
| `OpenAIAuthenticationError` | Invalid API key or authentication failure |
| `OpenAIRateLimitError` | Rate limit exceeded (after retries) |
| `OpenAINetworkError` | Network connectivity issues (after retries) |
| `OpenAITimeoutError` | Request timeout (after retries) |
| `OpenAIValidationError` | Invalid request parameters |
| `OpenAIClientError` | Base exception for all other errors |

### Retry Logic

The client automatically retries transient failures (rate limits, network errors, timeouts):

- **Exponential backoff**: 1s → 2s → 4s → 8s → 16s → 32s (max)
- **Default max retries**: 3
- **Configurable** via constructor parameters

```python
client = OpenAIClient(
    max_retries=5,          # Try 5 times before giving up
    retry_delay=2.0,        # Start with 2s delay
    timeout=60.0,           # 60 second timeout per request
)
```

## Usage

### Desktop GUI Application

Launch the desktop application:

```bash
python main.py
# or
translator
```

**GUI Features:**
- **Language Selection**: Choose source and target languages from dropdown menus
- **Style Options**: Select translation style (formal, informal, neutral, professional, casual)
- **Audience Settings**: Choose target audience or enable YouTube-specific adaptations
- **YouTube Mode**: Specialized adaptations for different YouTube content types
- **Real-time Progress**: Live progress updates during translation
- **File Operations**: Save translations to files with metadata
- **Character Count**: Real-time character counting for input text

### Command-line Interface

The CLI provides powerful translation capabilities for scripting and automation:

#### Basic Translation

```bash
# Simple translation
translator-cli "Hello, world!" --target-language Spanish

# With style adaptation
translator-cli "Hello, world!" --target-language Spanish --style formal

# With audience adaptation
translator-cli "The algorithm processes data" --target-language German --audience technical
```

#### YouTube Content Adaptation

```bash
# Gaming content
translator-cli "Hey guys, welcome back!" --target-language Spanish --youtube-audience gaming

# Educational content
translator-cli "Today we'll learn about physics" --target-language French --youtube-audience educational

# Tech review content
translator-cli "This phone has amazing specs" --target-language Japanese --youtube-audience "tech review"
```

#### File Operations

```bash
# Translate from file
translator-cli --input-file input.txt --target-language Spanish --output-file output.txt

# Streaming translation for long texts
translator-cli --input-file long_text.txt --target-language French --streaming

# Async mode for better performance
translator-cli --input-file large_file.txt --target-language German --async-mode
```

#### List Available Options

```bash
# List supported languages
translator-cli list languages

# List available styles
translator-cli list styles

# List audience options
translator-cli list audiences

# List YouTube audience types
translator-cli list youtube
```

#### stdin Input

```bash
# Read from stdin
echo "Hello, world!" | translator-cli --target-language Spanish

# Multi-line input
translator-cli --target-language French << EOF
This is a multi-line text.
It will be translated completely.
EOF
```

### Programmatic API

Use the translator service in your own Python code:

```python
from src.utils import TranslatorService, TranslationStyle, TargetAudience, YouTubeAudience

# Initialize the service
translator = TranslatorService()

# Basic translation
result = translator.translate(
    text="Hello, world!",
    target_language="Spanish"
)

# Advanced translation with adaptations
result = translator.translate(
    text="Hey guys, welcome to my channel!",
    target_language="Spanish",
    style=TranslationStyle.CASUAL,
    youtube_audience=YouTubeAudience.GAMING
)

# Async translation
import asyncio
result = await translator.translate_async(
    text="This is an async translation.",
    target_language="French"
)

# Streaming translation for long texts
for chunk in translator.translate_streaming(
    text="This is a very long text that will be split into chunks...",
    target_language="German"
):
    print(chunk, end="", flush=True)
```

### Example Script

Run comprehensive examples to see all features in action:

```bash
python examples.py
```

This demonstrates:
- Basic translations
- Style adaptations
- Audience targeting
- YouTube-specific adaptations
- Async operations
- Streaming translations
- Language validation

## Supported Languages

- English
- Spanish
- French
- German
- Italian
- Portuguese
- Chinese (Simplified)
- Japanese
- Korean
- Russian
- Arabic
- Hindi
- Dutch
- Swedish
- Auto-detect

## Translation Styles

- **Formal**: Professional, respectful language with proper grammar
- **Informal**: Casual, conversational language
- **Neutral**: Balanced language appropriate for most contexts
- **Professional**: Business-appropriate terminology and tone
- **Casual**: Relaxed, friendly language

## Target Audiences

- **General**: Clear, accessible language for everyone
- **Business**: Professional terminology for business contexts
- **Academic**: Formal language with proper academic structure
- **Technical**: Precise technical terminology
- **Marketing**: Persuasive, engaging language
- **Legal**: Precise legal terminology
- **Medical**: Accurate medical terminology
- **Creative**: Expressive, engaging language

## YouTube Audience Types

- **General**: Engaging, accessible language for general YouTube audience
- **Educational**: Clear explanations with appropriate terminology
- **Entertainment**: Entertaining, attention-grabbing language
- **Gaming**: Gaming community terminology and energetic tone
- **Tech Review**: Clear, informative technical explanations
- **Beauty & Fashion**: Trendy, industry-specific language
- **Cooking**: Warm, instructional tone with cooking terminology
- **Travel**: Descriptive, engaging travel language
- **Fitness**: Motivational, encouraging tone with fitness terminology
- **Finance**: Clear, educational financial language

## Testing

Run the test suite to verify the OpenAI client implementation:

```bash
# Install test dependencies (if not already installed)
pip install -r requirements.txt  # already includes pytest stack

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run only OpenAI client tests
pytest tests/test_openai_client.py -v

# Or use make target (uses virtualenv instructions above)
make test
```

The tests use mocking to avoid actual API calls, so they run fast and don't consume API quota.

## Development Tips for M1

### Python Version Compatibility

Ensure you're running native ARM64 Python:

```bash
# Verify Python is native ARM64
python3.11 -c "import platform; print(platform.processor())"  # Should output 'arm64'

# Alternative check
python3.11 -c "import struct; print('64-bit' if struct.calcsize('P') == 8 else '32-bit')"
```

### Virtual Environment Best Practices

```bash
# Always activate before working
source venv/bin/activate

# Deactivate when done
deactivate

# Remove and recreate if needed
rm -rf venv
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Troubleshooting

**Issue: PyQt5 Installation Fails**
- Ensure you're using native ARM64 Python
- Try: `pip install --upgrade pip` before installing requirements
- May need Xcode Command Line Tools: `xcode-select --install`

**Issue: OpenAI API Errors**
- Verify API key is correct in `.env`
- Check API key has sufficient credits
- Ensure internet connection is stable

**Issue: GUI Doesn't Appear**
- Verify PyQt5 installation: `python3.11 -c "from PyQt5 import QtWidgets; print('PyQt5 OK')"`
- Try launching with verbose output: `python main.py`

## Dependencies

- **PyQt5**: Modern GUI framework for Python
- **openai**: Official OpenAI Python client library
- **python-dotenv**: Environment variable management
- **requests**: HTTP library for API calls

## Configuration

All configuration is managed through the `.env` file. See `.env.template` for available options.

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `DEBUG`: Enable debug mode (default: False)
- `LOG_LEVEL`: Logging level (default: INFO)

## License

To be determined.

## Contributing

To be determined.

## Support

For issues and questions, please refer to the project documentation or contact the development team.
