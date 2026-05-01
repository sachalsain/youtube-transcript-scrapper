from urllib.parse import urlparse

from googleapiclient.discovery import build

from app.configurations.logger import configure_logger
from app.exceptions.channel_resolution_error import ChannelResolutionError
from app.models.video import Video


class YouTubeClient:
    logger = configure_logger("__name__")

    def __init__(self, api_key: str):
        self.logger.info("Setting the YouTubeClient object with API_KEY.")
        self.youtube = build("youtube", "v3", developerKey=api_key)

    def _extract_channel_identifier(self, channel_url: str) -> tuple[str, str]:
        self.logger.info("Extracting the identifier from %s", channel_url)
        parsed = urlparse(channel_url)
        path = parsed.path.strip("/")

        if path.startswith("channel/"):
            self.logger.info("ID Identifier found.")
            return "id", path.split("/")[1]

        if path.startswith("@"):
            self.logger.info("HANDLE Identifier found.")
            return "handle", path

        if path.startswith("c/"):
            self.logger.info("CUSTOM Identifier found.")
            return "custom", path.split("/")[1]

        if path.startswith("user/"):
            self.logger.info("USERNAME Identifier found.")
            return "username", path.split("/")[1]

        raise ChannelResolutionError(
            "Unsupported channel URL. Use /channel/, /@handle, /c/, or /user/ URL."
        )

    def resolve_channel_id(self, channel_url: str) -> str:
        self.logger.info("Resolving the channelId")
        self.logger.debug("Requesting to extract the identifier.")
        identifier_type, value = self._extract_channel_identifier(channel_url)

        self.logger.debug("Checking if identifier is ID.")
        if identifier_type == "id":
            self.logger.debug("Found identifier is ID. Returning ID: %s", value)
            return value

        if identifier_type == "username":
            self.logger.debug("Found identifier is USERNAME.")
            self.logger.debug("Fetching a list of youtube channels.")
            response = (
                self.youtube.channels().list(part="id", forUsername=value).execute()
            )

            items = response.get("items", [])
            if items:
                return items[0]["id"]

        self.logger.debug("Found identifier is HANDLE.")
        search_query = value.replace("@", "")

        self.logger.debug("Fetching a list of youtube channels.")
        response = (
            self.youtube.search()
            .list(part="snippet", q=search_query, type="channel", maxResults=1)
            .execute()
        )

        items = response.get("items", [])

        if not items:
            raise ChannelResolutionError(
                f"Could not resolve channel ID from URL: {channel_url}"
            )

        return items[0]["snippet"]["channelId"]

    def get_uploads_playlist_id(self, channel_id: str) -> str:
        self.logger.info("Fetching the uploads playlist ID for channel: %s", channel_id)
        response = (
            self.youtube.channels().list(part="contentDetails", id=channel_id).execute()
        )

        items = response.get("items", [])

        if not items:
            raise ChannelResolutionError(f"Channel not found: {channel_id}")

        self.logger.debug("Returning the playlist IDs for channel: %s", channel_id)
        return items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    def get_all_channel_videos(self, uploads_playlist_id: str) -> list[Video]:
        self.logger.info("Fetching all videos from playlist: %s", uploads_playlist_id)
        videos: list[Video] = []
        next_page_token = None

        while True:
            response = (
                self.youtube.playlistItems()
                .list(
                    part="snippet",
                    playlistId=uploads_playlist_id,
                    maxResults=50,
                    pageToken=next_page_token,
                )
                .execute()
            )

            for item in response.get("items", []):
                snippet = item.get("snippet", {})

                title = snippet.get("title")
                resource = snippet.get("resourceId", {})
                video_id = resource.get("videoId")

                if not title or not video_id:
                    continue

                if title.lower() in {"deleted video", "private video"}:
                    continue

                videos.append(Video(video_id=video_id, title=title))

            next_page_token = response.get("nextPageToken")

            if not next_page_token:
                break

        self.logger.info("Returning the list of videos from playlist: %s", uploads_playlist_id)
        return videos
