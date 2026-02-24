"""
AI Lab – Logger Utility
Service Layer: Centralized logging with Termux compatibility.
80/20 Principle: One logger handles all output needs.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

# Try to import rich for enhanced output (optional dependency)
try:
    from rich.logging import RichHandler
    from rich.console import Console
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)


class Logger:
    """
    Centralized logger for AI Lab.
    
    Features:
    - Console output with colors (rich or fallback)
    - File logging to logs/ai_lab.log
    - Termux toast notifications (optional)
    - Structured JSON logging for data layer
    
    Usage:
        logger = Logger.get_logger(__name__)
        logger.info("Process started")
        logger.error("Something failed", exc_info=True)
    """
    
    _loggers = {}
    
    @classmethod
    def get_logger(cls, name: str, level: int = logging.INFO) -> logging.Logger:
        """
        Get or create logger with specified name.
        
        Args:
            name: Logger name (usually __name__)
            level: Logging level (default: INFO)
        
        Returns:
            Configured logger instance
        """
        if name in cls._loggers:
            return cls._loggers[name]
        
        logger = logging.getLogger(name)
        logger.setLevel(level)
        
        # Prevent duplicate handlers
        if logger.handlers:
            cls._loggers[name] = logger
            return logger
        
        # Console handler
        if RICH_AVAILABLE:
            console_handler = RichHandler(
                rich_tracebacks=True,
                show_time=False,
                show_path=False,
                console=Console(width=80)
            )
        else:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(
                logging.Formatter('%(levelname)s: %(message)s')
            )
        
        console_handler.setLevel(level)
        logger.addHandler(console_handler)
        
        # File handler
        file_handler = logging.FileHandler(
            LOG_DIR / "ai_lab.log",
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(
            logging.Formatter(
                '%(asctime)s | %(name)s | %(levelname)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
        )
        logger.addHandler(file_handler)
        
        cls._loggers[name] = logger
        return logger
    
    @staticmethod
    def toast(message: str, title: Optional[str] = None) -> None:
        """
        Send Termux toast notification.
        
        Args:
            message: Notification message
            title: Optional title
        """
        try:
            from termux import api
            api.toast(message, title=title or "AI Lab")
        except (ImportError, Exception):
            # Termux API not available - silent fallback
            pass
    
    @staticmethod
    def notify(message: str, level: str = "info") -> None:
        """
        Log and send Termux notification.
        
        Args:
            message: Message to log and notify
            level: Log level (info, warning, error)
        """
        logger = Logger.get_logger(__name__)
        
        if level == "error":
            logger.error(message)
            Logger.toast(message, title="⚠️ Error")
        elif level == "warning":
            logger.warning(message)
            Logger.toast(message, title="⚠️ Warning")
        else:
            logger.info(message)
            Logger.toast(message, title="ℹ️ Info")


# Convenience functions (80/20: direct imports)
def get_logger(name: str) -> logging.Logger:
    """Get logger by name."""
    return Logger.get_logger(name)


def log_info(message: str) -> None:
    """Quick info log."""
    Logger.get_logger(__name__).info(message)


def log_error(message: str, exc: bool = False) -> None:
    """Quick error log."""
    Logger.get_logger(__name__).error(message, exc_info=exc)


def log_debug(message: str) -> None:
    """Quick debug log."""
    Logger.get_logger(__name__).debug(message)
