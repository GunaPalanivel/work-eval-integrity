"""Per-camera IoU tracker used by the replay engine."""

from dataclasses import dataclass
from typing import Iterable

from .model import Box, Detection, TrackSnapshot


@dataclass
class _Track:
    source_id: str
    track_id: int
    box: Box
    misses: int = 0


class IoUTracker:
    def __init__(self, min_iou: float = 0.25, max_misses: int = 1):
        if not 0.0 <= min_iou <= 1.0 or max_misses < 0:
            raise ValueError("invalid tracker configuration")
        self.min_iou = min_iou
        self.max_misses = max_misses
        self._next_id = 1
        self._tracks: dict[str, list[_Track]] = {}

    def update(
        self, source_id: str, detections: Iterable[Detection]
    ) -> tuple[TrackSnapshot, ...]:
        detections = tuple(detections)
        tracks = self._tracks.setdefault(source_id, [])
        candidates = sorted(
            (
                (-track.box.iou(detection.box), track.track_id, detection_index, track)
                for track in tracks
                for detection_index, detection in enumerate(detections)
                if track.box.iou(detection.box) >= self.min_iou
            ),
            key=lambda value: (value[0], value[1], value[2]),
        )
        matched_tracks: set[int] = set()
        matched_detections: set[int] = set()
        for _, track_id, detection_index, track in candidates:
            if track_id in matched_tracks or detection_index in matched_detections:
                continue
            track.box = detections[detection_index].box
            track.misses = 0
            matched_tracks.add(track_id)
            matched_detections.add(detection_index)

        for track in tracks:
            if track.track_id not in matched_tracks:
                track.misses += 1
        tracks[:] = [track for track in tracks if track.misses <= self.max_misses]

        for detection_index, detection in enumerate(detections):
            if detection_index not in matched_detections:
                tracks.append(_Track(source_id, self._next_id, detection.box))
                self._next_id += 1
        return self.snapshots(source_id)

    def reset_source(self, source_id: str) -> None:
        self._tracks.pop(source_id, None)

    def snapshots(self, source_id: str | None = None) -> tuple[TrackSnapshot, ...]:
        tracks = (
            self._tracks.get(source_id, [])
            if source_id is not None
            else [track for values in self._tracks.values() for track in values]
        )
        return tuple(
            TrackSnapshot(track.source_id, track.track_id, track.box, track.misses)
            for track in sorted(
                tracks, key=lambda value: (value.source_id, value.track_id)
            )
        )
