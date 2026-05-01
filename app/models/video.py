from dataclasses import dataclass


@dataclass(frozen=True)
class Video:
    video_id: str
    title: str