import logging
import sys
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
setup_logging()

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the specified name."""
    return logging.getLogger(name)

def get_root_logger() -> logging.Logger:
    """Get the root logger instance."""
    return logging.getLogger()

def log_exception(exc: Exception, logger: logging.Logger) -> None:
    """Log an exception with traceback."""
    logger.error("An exception occurred: %s", str(exc), exc_info=True)


