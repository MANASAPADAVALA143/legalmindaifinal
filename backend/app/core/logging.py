from __future__ import annotations

import logging
import sys


def configure_logging() -> None:
    """
    Configure structured logging for the application.

    This uses a simple JSON-like format that works well with log aggregators.
    """
    if logging.getLogger().handlers:
        # Already configured (e.g. by Uvicorn)
        return

    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(handler)

