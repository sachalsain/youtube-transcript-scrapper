from app.clients.transcript_client import TranscriptClient
from app.clients.youtube_client import YouTubeClient
from app.configurations.logger import configure_logger
from app.exceptions.transcript_fetch_error import TranscriptFetchError
from app.models.pull_summary import PullSummary
from app.repositories.file_repository import FileRepository


class TranscriptService:
    logger = configure_logger(__name__)

    def __init__(
        self,
        youtube_client: YouTubeClient,
        transcript_client: TranscriptClient,
        file_repository: FileRepository,
    ):
        self.logger.info("Setting the TranscriptService object.")
        self.youtube_client = youtube_client
        self.transcript_client = transcript_client
        self.file_repository = file_repository

    def pull_channel_transcripts(
        self,
        channel_url: str,
        languages: list[str],
    ) -> PullSummary:
        self.logger.info("Fetching the transcripts.")
        self.logger.debug("Requesting to resolve channel ID.")
        channel_id = self.youtube_client.resolve_channel_id(channel_url)

        self.logger.debug("Requesting playlist IDs.")
        uploads_playlist_id = self.youtube_client.get_uploads_playlist_id(channel_id)

        self.logger.debug("Requesting all public channel videos.")
        videos = self.youtube_client.get_all_channel_videos(uploads_playlist_id)

        summary = PullSummary(total_videos=len(videos))
        self.logger.debug("Found %s videos.", len(videos))

        for video in videos:
            try:
                self.logger.debug("Requesting transcript for: %s", video.title)
                transcript = self.transcript_client.fetch_transcript(
                    video_id=video.video_id,
                    languages=languages,
                )
                self.logger.debug("Requesting to save transcript for: %s", video.title)
                saved_path = self.file_repository.save_transcript(video, transcript)

                summary.saved += 1
                self.logger.debug("Saved transcript: %s", saved_path)

            except TranscriptFetchError as error:
                summary.skipped += 1

                self.logger.warning(
                    "Skipped video due to missing/unavailable transcript: %s | %s",
                    video.title,
                    error,
                )

            except Exception as error:
                summary.failed += 1

                self.logger.exception(
                    "Unexpected error while processing video: %s | %s",
                    video.title,
                    error,
                )

        self.logger.debug("Returning Summary for the URL: %s.", channel_url)
        return summary
