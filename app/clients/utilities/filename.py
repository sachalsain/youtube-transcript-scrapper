import re

from app.configurations.logger import configure_logger


def safe_filename(value: str, max_length: int = 120) -> str:
    logger = configure_logger(__name__)
    
    logger.info("Cleans a string so it can be used as a valid file name.")
    logger.debug("Deleting 'illegal' characters.")
    value = re.sub(r'[\\/*?:"<>|]', "", value)
    logger.debug("Replacing multiple spaces/tabs and turning them into a single space.")
    value = re.sub(r"\s+", " ", value).strip()

    logger.debug("Checking If the cleaning process removed everything.")
    if not value:
        logger.debug("Empty filename found. Returning the default name 'untitled' so the file is not nameless.")
        return "untitled"

    logger.debug("Returning the filename, cut off at the max-length.")
    return value[:max_length]