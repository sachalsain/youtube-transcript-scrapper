from pathlib import Path

from app.clients.utilities.filename import safe_filename
from app.configurations.logger import configure_logger
from app.models.video import Video


class FileRepository:
    logger = configure_logger("__name__")
    def __init__(self, output_dir: str):
        self.logger.info("Setting the TranscriptClient object.")
        self.logger.debug("Creating the Path for %s.", output_dir)
        self.output_dir = Path(output_dir)
        self.logger.debug("Creating the directory for the Path:  %s.", output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_transcript(self, video: Video, transcript: str) -> Path:
        self.logger.info("Saving the transcript for the video: %s.", video.title)
        self.logger.info("Creating file name.")
        filename = f"{safe_filename(video.title)}_{video.video_id}.txt"
        self.logger.info("Creating Path.")
        file_path = self.output_dir / filename

        self.logger.info("Saving file to Path.")
        file_path.write_text(transcript, encoding="utf-8")

        self.logger.info("Returning Path.")
        return file_path