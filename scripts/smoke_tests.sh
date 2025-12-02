#!/bin/bash
# Smoke tests script for macOS M1 translator application
# Run comprehensive tests to verify functionality on macOS M1

set -e

echo "==================================================================="
echo "macOS M1 Translator - Smoke Tests"
echo "==================================================================="
echo ""

# Check Python version and architecture
echo "1. Checking Python Installation..."
echo "   Python version:"
python3 --version
echo "   Python location:"
which python3
echo "   Architecture check:"
python3 -c "import platform, struct; print(f'   Architecture: {platform.processor()}'); print(f'   64-bit: {struct.calcsize(\"P\") == 8}')"
echo ""

# Check virtual environment
echo "2. Checking Virtual Environment..."
if [ -z "$VIRTUAL_ENV" ]; then
    echo "   ⚠️  No virtual environment activated"
    echo "   Run: source venv/bin/activate"
    exit 1
else
    echo "   ✓ Virtual environment: $VIRTUAL_ENV"
fi
echo ""

# Check dependencies
echo "3. Checking Dependencies..."
python3 -c "
import sys
try:
    import PyQt5
    print('   ✓ PyQt5 installed')
except ImportError:
    print('   ✗ PyQt5 not installed')
    sys.exit(1)
    
try:
    import openai
    print('   ✓ OpenAI SDK installed')
except ImportError:
    print('   ✗ OpenAI SDK not installed')
    sys.exit(1)

try:
    import dotenv
    print('   ✓ python-dotenv installed')
except ImportError:
    print('   ✗ python-dotenv not installed')
    sys.exit(1)

try:
    import pytest
    print('   ✓ pytest installed')
except ImportError:
    print('   ✗ pytest not installed')
    sys.exit(1)
"
echo ""

# Check API key configuration
echo "4. Checking API Key Configuration..."
if [ -f ".env" ]; then
    if grep -q "OPENAI_API_KEY" .env; then
        echo "   ✓ .env file exists with OPENAI_API_KEY"
    else
        echo "   ✗ .env file exists but missing OPENAI_API_KEY"
        exit 1
    fi
else
    echo "   ⚠️  No .env file found"
    echo "   Copy from template: cp .env.template .env"
    echo "   Then edit with your API key"
fi
echo ""

# Run history manager unit tests
echo "5. Running History Manager Tests..."
python3 -m pytest tests/test_smoke_macos_m1.py::TestHistoryManager -v --tb=short
echo ""

# Run translator service tests
echo "6. Running Translator Service Tests..."
python3 -m pytest tests/test_smoke_macos_m1.py::TestTranslatorService -v --tb=short
echo ""

# Run M1 compatibility tests
echo "7. Running macOS M1 Compatibility Tests..."
python3 -m pytest tests/test_smoke_macos_m1.py::TestM1Compatibility -v --tb=short
echo ""

# Run file operations tests
echo "8. Running File Operations Tests..."
python3 -m pytest tests/test_smoke_macos_m1.py::TestFileOperations -v --tb=short
echo ""

# Run save and history integration tests
echo "9. Running Save & History Integration Tests..."
python3 -m pytest tests/test_smoke_macos_m1.py::TestSaveAndHistory -v --tb=short
echo ""

# Run all tests with coverage
echo "10. Running All Tests..."
python3 -m pytest tests/test_smoke_macos_m1.py -v --tb=short
echo ""

echo "==================================================================="
echo "✓ Smoke tests completed successfully!"
echo "==================================================================="
echo ""
echo "GUI Application Test:"
echo "   Run: python main.py"
echo "   Then:"
echo "   1. Enter source text in the input field"
echo "   2. Select target language"
echo "   3. Click 'Translate' button"
echo "   4. Click 'Save Output' to save with metadata"
echo "   5. Click 'History' to view translation history"
echo ""
