# macOS M1 Translator Tool

A PyQt5-based desktop translator application for macOS M1 that leverages OpenAI's API to provide powerful translation capabilities.

## Features

- Clean, intuitive GUI built with PyQt5
- Real-time text translation powered by OpenAI
- Support for multiple languages
- Lightweight and optimized for macOS M1 architecture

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
