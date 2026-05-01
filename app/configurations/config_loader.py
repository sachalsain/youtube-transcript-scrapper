from dataclasses import dataclass
import os

from dotenv import load_dotenv

from app.configurations.logger import configure_logger

@dataclass(frozen=True)
class AppConfiguration:
    youtube_api_key: str
    output_dir: str
    default_languages: list[str]


load_dotenv()


def load_config() -> AppConfiguration:
    logger = configure_logger(__name__)
    logger.info("Setting the default configurations of the app.")
    logger.debug("Setting the YOUTUBE_API_KEY from environment.")
    api_key = os.getenv("YOUTUBE_API_KEY")
    logger.debug("Checking if key is not None.")
    if not api_key:
        logger.error("No key found in the environment. Raising Error.")
        raise ValueError("'YOUTUBE_API_KEY' missing in .env file.")
    logger.debug("Setting the DEFAULT_LANGUAGES from environment.")
    languages = os.getenv("DEFAULT_LANGUAGES", "en").split(",")
    logger.debug("Returning configurations.")
    return AppConfiguration(
        youtube_api_key = api_key,
        output_dir=os.getenv("OUTPUT_DIR", "transcripts"),
        default_languages=[lang.strip() for lang in languages],
    )
