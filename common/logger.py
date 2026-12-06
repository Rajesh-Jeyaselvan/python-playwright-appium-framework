"""Centralized logger writing INFO to console and DEBUG to logs/test_execution.log."""

import logging
from pathlib import Path


class RunLog:
    """Singleton-style logger helper for the entire test framework."""

    _logger: logging.Logger | None = None

    @classmethod
    def get_logger(cls, name: str = "framework") -> logging.Logger:
        """Return the configured logger instance."""
        if cls._logger is None:
            log_dir = Path("logs")
            log_dir.mkdir(parents=True, exist_ok=True)

            logger = logging.getLogger("automation_framework")
            logger.setLevel(logging.DEBUG)
            logger.propagate = False

            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )

            if not logger.handlers:
                console_handler = logging.StreamHandler()
                console_handler.setLevel(logging.INFO)
                console_handler.setFormatter(formatter)

                file_handler = logging.FileHandler(
                    log_dir / "test_execution.log", encoding="utf-8"
                )
                file_handler.setLevel(logging.DEBUG)
                file_handler.setFormatter(formatter)

                logger.addHandler(console_handler)
                logger.addHandler(file_handler)

            cls._logger = logger

        return cls._logger.getChild(name) if name != "framework" else cls._logger
