import logging
import os
import traceback


class DiagnosticFormatter(logging.Formatter):
    def formatException(self, exc_info):
        # PostgreSQL may include the rejected row in its exception message.
        return "".join(traceback.format_tb(exc_info[2])) + exc_info[0].__name__


def configure():
    level = os.getenv("LOG_LEVEL", "INFO").upper()
    if level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
        raise ValueError("LOG_LEVEL must be DEBUG, INFO, WARNING, ERROR or CRITICAL")
    logger = logging.getLogger("app")
    logger.setLevel(level)
    logger.propagate = False
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(DiagnosticFormatter("%(levelname)s %(name)s %(message)s"))
        logger.addHandler(handler)
    return logger


if __name__ == "__main__":
    logger = configure()
    for level in (
        logging.DEBUG,
        logging.INFO,
        logging.WARNING,
        logging.ERROR,
        logging.CRITICAL,
    ):
        logger.log(level, "Logging demonstration")
