from dataclasses import dataclass


@dataclass
class PullSummary:
    total_videos: int = 0
    saved: int = 0
    skipped: int = 0
    failed: int = 0