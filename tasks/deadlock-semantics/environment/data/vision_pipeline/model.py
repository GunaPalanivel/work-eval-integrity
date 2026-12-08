"""Value objects shared by the detector, tracker, and replay engine."""

from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Box:
    x: int
    y: int
    width: int
    height: int

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("box dimensions must be positive")

    @property
    def area(self) -> int:
        return self.width * self.height

    def iou(self, other: "Box") -> float:
        left = max(self.x, other.x)
        top = max(self.y, other.y)
        right = min(self.x + self.width, other.x + other.width)
        bottom = min(self.y + self.height, other.y + other.height)
        overlap = max(0, right - left) * max(0, bottom - top)
        if overlap == 0:
            return 0.0
        return overlap / (self.area + other.area - overlap)


@dataclass(frozen=True)
class Frame:
    source_id: str
    sequence: int
    pixels: tuple[tuple[int, ...], ...]

    def __post_init__(self) -> None:
        if not self.source_id:
            raise ValueError("source_id must not be empty")
        if self.sequence < 0:
            raise ValueError("sequence must be non-negative")
        if not self.pixels or not self.pixels[0]:
            raise ValueError("frame pixels must not be empty")
        width = len(self.pixels[0])
        if any(len(row) != width for row in self.pixels):
            raise ValueError("frame rows must have equal width")
        if any(value < 0 or value > 255 for row in self.pixels for value in row):
            raise ValueError("pixel values must be between 0 and 255")


@dataclass(frozen=True)
class Detection:
    box: Box


@dataclass(frozen=True, order=True)
class TrackSnapshot:
    source_id: str
    track_id: int
    box: Box
    misses: int


@dataclass(frozen=True)
class BatchRecord:
    reason: str
    frames: tuple[tuple[str, int], ...]
    detection_counts: tuple[tuple[str, int], ...]
    tracks: tuple[TrackSnapshot, ...]


@dataclass(frozen=True)
class ReplayReport:
    batches: tuple[BatchRecord, ...]
    blocked: tuple[tuple[str, int], ...]
    dropped: tuple[tuple[str, int], ...]
    active_tracks: tuple[TrackSnapshot, ...]
    completed: bool

    def to_dict(self) -> dict[str, object]:
        def track_value(track: TrackSnapshot) -> dict[str, object]:
            return {
                "source_id": track.source_id,
                "track_id": track.track_id,
                "box": [track.box.x, track.box.y, track.box.width, track.box.height],
                "misses": track.misses,
            }

        return {
            "batches": [
                {
                    "reason": batch.reason,
                    "frames": [list(value) for value in batch.frames],
                    "detection_counts": [
                        list(value) for value in batch.detection_counts
                    ],
                    "tracks": [track_value(track) for track in batch.tracks],
                }
                for batch in self.batches
            ],
            "blocked": [list(value) for value in self.blocked],
            "dropped": [list(value) for value in self.dropped],
            "active_tracks": [track_value(track) for track in self.active_tracks],
            "completed": self.completed,
        }
