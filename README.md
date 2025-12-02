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

### 3. Configure Environment

```bash
# Copy template to .env
cp .env.template .env

# Edit .env and add your OpenAI API key
nano .env  # or use your preferred editor
```

Get your OpenAI API key from [OpenAI Platform](https://platform.openai.com/api-keys).

```env
OPENAI_API_KEY=sk-your-api-key-here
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
│       └── openai_client.py # OpenAI API client
└── .gitignore            # Git ignore file
```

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
