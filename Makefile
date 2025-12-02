.PHONY: help venv install run clean lint format test

help:
    @echo "Available commands:"
    @echo "  make venv      - Create virtual environment"
    @echo "  make install   - Install dependencies"
    @echo "  make run       - Run the application"
    @echo "  make test      - Run tests"
    @echo "  make clean     - Clean up generated files"
    @echo "  make lint      - Run code linting"
    @echo "  make format    - Format code with black and isort"

venv:
    python3.11 -m venv venv
    . venv/bin/activate && pip install --upgrade pip setuptools wheel

install:
    . venv/bin/activate && pip install -r requirements.txt

run:
    . venv/bin/activate && python main.py

test:
    . venv/bin/activate && pytest

clean:
    find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete
    find . -type f -name "*.pyo" -delete
    find . -type f -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
    rm -rf build/ dist/ .eggs/ *.egg-info/
    rm -rf .pytest_cache/
    rm -f translator.log

lint:
    . venv/bin/activate && flake8 src/ main.py

format:
    . venv/bin/activate && black src/ main.py setup.py && isort src/ main.py setup.py

all: clean venv install
    @echo "Setup complete! Run 'make run' to start the application."
