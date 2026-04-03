import logging
import os
from logging.handlers import RotatingFileHandler
from colorama import init, Fore, Style

# Initialize colorama for colored console output
init(autoreset=True)

def setup_logger(name: str) -> logging.Logger:
    """
    Configure and return a named logger with dual output:
    - StreamHandler to stdout at INFO level (colored via colorama)
    - RotatingFileHandler to logs/trading_bot.log at DEBUG level (plain text)

    Log format:
      [YYYY-MM-DD HH:MM:SS] [LEVEL   ] [logger_name] message

    Args:
        name (str): Logger name, typically __name__ of the calling module.

    Returns:
        logging.Logger: Configured logger instance.

    Side effects:
        Creates the logs/ directory if it does not exist.
        Appends to existing log file (does not truncate).
    """
    logger = logging.getLogger(name)
    
    # If logger already has handlers, don't add more (to avoid duplicate logs)
    if logger.hasHandlers():
        return logger
        
    logger.setLevel(logging.DEBUG)

    # Ensure logs directory exists
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_file = os.path.join(log_dir, "trading_bot.log")
    
    # Common format for both handlers
    log_format = "[%(asctime)s] [%(levelname)-8s] [%(name)s] %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    formatter = logging.Formatter(log_format, date_format)

    # Console Handler (INFO level)
    class ColoredFormatter(logging.Formatter):
        """Custom formatter to add color to log levels in console."""
        COLORS = {
            'DEBUG': Fore.CYAN,
            'INFO': Fore.GREEN,
            'WARNING': Fore.YELLOW,
            'ERROR': Fore.RED,
            'CRITICAL': Fore.RED + Style.BRIGHT,
        }

        def format(self, record):
            color = self.COLORS.get(record.levelname, "")
            record.levelname = f"{color}{record.levelname:<8}{Style.RESET_ALL}"
            return super().format(record)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = ColoredFormatter(log_format, date_format)
    console_handler.setFormatter(console_formatter)

    # File Handler (DEBUG level, rotating)
    file_handler = RotatingFileHandler(
        log_file, 
        maxBytes=5_000_000, 
        backupCount=3
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Add handlers to logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
