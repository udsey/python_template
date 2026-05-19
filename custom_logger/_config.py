"""Logger configs."""

import logging

FORMAT = "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
ROTATION_SIZE = 10 * 1024 * 1024
LEVEL = logging.INFO
MAX_OPEN = 10
MAX_BACKUPS = 3
LOG_DIR = "logs"
PROJECT_ROOT = "."


