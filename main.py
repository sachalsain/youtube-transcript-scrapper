import argparse

from app.clients.transcript_client import TranscriptClient
from app.clients.youtube_client import YouTubeClient
from app.configurations.config_loader import load_config
from app.configurations.logger import configure_logger
from app.repositories.file_repository import FileRepository
from app.services.transcript_service import TranscriptService


def parse_arguments():
    logger = configure_logger(__name__)
    logger.info("Setting the arguments passed.")
    parser = argparse.ArgumentParser(
        description="Pull transcripts from every public video on a YouTube channel."
    )

    logger.debug("Adding the 'channel' argument.")
    parser.add_argument(
        "--channel",
        required=True,
        help="YouTube channel URL. Example: https://www.youtube.com/@GoogleDevelopers",
    )

    logger.debug("Adding the 'languages' argument if passed.")
    parser.add_argument(
        "--languages",
        nargs="+",
        help="Preferred transcript languages. Example: --languages en ur hi",
    )

    logger.debug("Returning the parsed arguments.")
    return parser.parse_args()


def main():
    logger = configure_logger(__name__)
    logger.info("Starting the Youtube Transcription Scrapper App.")
    logger.debug("Requesting to set the arguments passed.")
    args = parse_arguments()
    logger.debug("Requesting to load the default configurations of the app.")
    config = load_config()
    logger.debug("Setting the language if passed as argument or default languages set in the environment.")
    languages = args.languages or config.default_languages
    
    logger.debug("Requesting the YouTubeClient object, passing the API_KEY.")
    youtube_client = YouTubeClient(api_key=config.youtube_api_key)
    logger.debug("Requesting the TranscriptClient object.")
    transcript_client = TranscriptClient()
    logger.debug("Requesting the FileRepository object to save the scrapped transcripts.")
    file_repository = FileRepository(output_dir=config.output_dir)

    logger.debug("Requesting the TranscriptService object.")
    transcript_service = TranscriptService(
        youtube_client = youtube_client,
        transcript_client = transcript_client,
        file_repository = file_repository
    )

    logger.debug("Setting the Transcript service to fetch transcripts and create a summarized report.")
    summary = transcript_service.pull_channel_transcripts(
        channel_url=args.channel,
        languages=languages,
    )

    logger.debug("Printing Summary on console and file.")
    print("\n========== SUMMARY ==========")
    print(f"Total videos found : {summary.total_videos}")
    print(f"Transcripts saved  : {summary.saved}")
    print(f"Skipped videos     : {summary.skipped}")
    print(f"Failed videos      : {summary.failed}")
    print(f"Output directory   : {config.output_dir}")
    print("Log file           : transcript_puller.log")


if __name__ == "__main__":
    main()
