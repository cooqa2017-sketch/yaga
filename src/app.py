"""Main application entry point for the macOS M1 Translator Tool"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

from src.gui.main_window import MainWindow


def load_environment():
    """Load environment variables from .env file"""
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    else:
        print("Warning: .env file not found. Using default configuration.")


def main():
    """Main entry point for the application"""
    load_environment()

    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
