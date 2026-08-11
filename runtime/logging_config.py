"""
Centralized logging configuration for ACR Runtime.

Configure via environment variable ``ACR_LOG_LEVEL`` (default: WARNING) or
pass ``log_level`` to ``ACRConfig``.
"""

from __future__ import annotations

import logging
import os
import sys
from typing import Optional, TextIO

DEFAULT_LOGGER_NAME = "acr"
_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def setup_logging(
    level: Optional[str] = None,
    stream: Optional[TextIO] = None,
) -> logging.Logger:
    """Configure the root ACR logger and return it."""
    level_name = (level or os.environ.get("ACR_LOG_LEVEL", "WARNING")).upper()
    log_level = getattr(logging, level_name, logging.WARNING)

    logger = logging.getLogger(DEFAULT_LOGGER_NAME)
    if not logger.handlers:
        handler = logging.StreamHandler(stream or sys.stderr)
        handler.setFormatter(logging.Formatter(_LOG_FORMAT))
        logger.addHandler(handler)

    logger.setLevel(log_level)
    logger.propagate = False
    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Return a child logger under the ``acr`` namespace."""
    setup_logging()
    if name:
        return logging.getLogger(f"{DEFAULT_LOGGER_NAME}.{name}")
    return logging.getLogger(DEFAULT_LOGGER_NAME)
