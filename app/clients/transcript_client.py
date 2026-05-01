import os

from youtube_transcript_api import NoTranscriptFound, TranscriptsDisabled, VideoUnavailable, YouTubeTranscriptApi
from youtube_transcript_api.proxies import WebshareProxyConfig

from app.configurations.logger import configure_logger
from app.exceptions.transcript_fetch_error import TranscriptFetchError


class TranscriptClient:
    logger = configure_logger("__name__")
    def __init__(self):
        self.logger.info("Setting the TranscriptClient object.")
        proxy_username = os.getenv("WEBSHARE_PROXY_USERNAME")
        proxy_password = os.getenv("WEBSHARE_PROXY_PASSWORD")
        proxy_locations = os.getenv("WEBSHARE_PROXY_LOCATIONS")

        if proxy_username and proxy_password:
            locations = None

            if proxy_locations:
                locations = [
                    location.strip()
                    for location in proxy_locations.split(",")
                    if location.strip()
                ]

            self.client = YouTubeTranscriptApi(
                proxy_config=WebshareProxyConfig(
                    proxy_username=proxy_username,
                    proxy_password=proxy_password,
                    filter_ip_locations=locations,
                )
            )
        else:
            self.client = YouTubeTranscriptApi()

    def fetch_transcript(self, video_id: str, languages: list[str]) -> str:
        self.logger.info("Fetching the transcript for video: %s.", video_id)
        try:
            transcript = self.client.fetch(video_id, languages=languages)
            self.logger.debug("Returning the transcript.")
            return "\n".join(item.text for item in transcript)

        except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable) as error:
            raise TranscriptFetchError(str(error)) from error