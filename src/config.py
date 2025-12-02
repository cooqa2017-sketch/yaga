"""Application configuration and logging setup"""

import os
import logging
from pathlib import Path


def setup_logging():
    """Configure logging for the application"""
    log_level = os.getenv("LOG_LEVEL", "INFO")
    debug_mode = os.getenv("DEBUG", "False").lower() == "true"

    if debug_mode:
        log_level = "DEBUG"

    logging.basicConfig(
        level=getattr(logging, log_level),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("translator.log"),
        ],
    )

    logger = logging.getLogger(__name__)
    logger.info(f"Logging configured at {log_level} level")
    return logger


# Application paths
APP_ROOT = Path(__file__).parent.parent
LOGS_DIR = APP_ROOT / "logs"
LOGS_DIR.mkdir(exist_ok=True)

# Initialize logging
LOGGER = setup_logging()
