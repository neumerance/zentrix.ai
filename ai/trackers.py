from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import structlog

from ai.detectors import Detection

logger = structlog.get_logger()


@dataclass
class TrackedObject:
    camera_id: int
    track_id: int
    label: str
    confidence: float
    bbox: tuple[float, float, float, float]
    embedding: Optional[np.ndarray] = None
    keypoints: Optional[np.ndarray] = None
    metadata: dict = field(default_factory=dict)


class TrackerManager:
    """Manages per-camera BoT-SORT trackers via the Ultralytics tracking API."""

    def __init__(self):
        self._trackers: dict[int, '_CameraTracker'] = {}

    def update(self, detections: list[Detection]) -> list[TrackedObject]:
        by_camera: dict[int, list[Detection]] = {}
        for det in detections:
            by_camera.setdefault(det.camera_id, []).append(det)

        tracked: list[TrackedObject] = []
        for camera_id, cam_dets in by_camera.items():
            tracker = self._get_tracker(camera_id)
            tracked.extend(tracker.update(cam_dets))

        return tracked

    def _get_tracker(self, camera_id: int) -> '_CameraTracker':
        if camera_id not in self._trackers:
            self._trackers[camera_id] = _CameraTracker(camera_id)
        return self._trackers[camera_id]

    def reset(self, camera_id: int) -> None:
        self._trackers.pop(camera_id, None)


class _CameraTracker:
    def __init__(self, camera_id: int):
        self.camera_id = camera_id
        self._tracker = self._create_tracker()

    def _create_tracker(self):
        try:
            from ultralytics.trackers.bot_sort import BOTSORT

            class _TrackerArgs:
                track_high_thresh = 0.5
                track_low_thresh = 0.1
                new_track_thresh = 0.6
                track_buffer = 30
                match_thresh = 0.8
                fuse_score = True
                gmc_method = 'sparseOptFlow'
                proximity_thresh = 0.5
                appearance_thresh = 0.25
                with_reid = False

            return BOTSORT(_TrackerArgs())
        except ImportError:
            logger.warning(
                'trackers.ultralytics_not_available',
                camera_id=self.camera_id,
            )
            return None

    def update(self, detections: list[Detection]) -> list[TrackedObject]:
        if not detections:
            return []

        if self._tracker is None:
            return self._passthrough(detections)

        bboxes = np.array([d.bbox for d in detections], dtype=np.float32)
        scores = np.array([d.confidence for d in detections], dtype=np.float32)
        classes = np.zeros(len(detections), dtype=np.float32)

        # BoT-SORT expects [x1, y1, x2, y2, score, class]
        dets = np.column_stack([bboxes, scores, classes])

        # img shape needed for tracker; use bbox extents as proxy
        img_h = int(max(b[3] for b in [d.bbox for d in detections]) + 100)
        img_w = int(max(b[2] for b in [d.bbox for d in detections]) + 100)
        img_shape = (img_h, img_w)

        try:
            tracks = self._tracker.update(dets, img_shape)
        except Exception:
            logger.exception('trackers.update_error', camera_id=self.camera_id)
            return self._passthrough(detections)

        tracked: list[TrackedObject] = []
        det_map = {i: d for i, d in enumerate(detections)}

        for track in tracks:
            if not hasattr(track, 'track_id'):
                continue

            bbox = (
                float(track.tlbr[0]),
                float(track.tlbr[1]),
                float(track.tlbr[2]),
                float(track.tlbr[3]),
            )

            best_det = self._match_detection(bbox, detections)

            tracked.append(TrackedObject(
                camera_id=self.camera_id,
                track_id=int(track.track_id),
                label=best_det.label if best_det else 'unknown',
                confidence=best_det.confidence if best_det else 0.0,
                bbox=bbox,
                embedding=best_det.embedding if best_det else None,
                keypoints=best_det.keypoints if best_det else None,
                metadata=best_det.metadata if best_det else {},
            ))

        return tracked

    def _passthrough(self, detections: list[Detection]) -> list[TrackedObject]:
        return [
            TrackedObject(
                camera_id=det.camera_id,
                track_id=i,
                label=det.label,
                confidence=det.confidence,
                bbox=det.bbox,
                embedding=det.embedding,
                keypoints=det.keypoints,
                metadata=det.metadata,
            )
            for i, det in enumerate(detections)
        ]

    @staticmethod
    def _match_detection(
        bbox: tuple[float, float, float, float],
        detections: list[Detection],
    ) -> Optional[Detection]:
        best: Optional[Detection] = None
        best_iou = 0.0

        for det in detections:
            iou = _compute_iou(bbox, det.bbox)
            if iou > best_iou:
                best_iou = iou
                best = det

        return best


def _compute_iou(
    a: tuple[float, float, float, float],
    b: tuple[float, float, float, float],
) -> float:
    x1 = max(a[0], b[0])
    y1 = max(a[1], b[1])
    x2 = min(a[2], b[2])
    y2 = min(a[3], b[3])

    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    if intersection == 0:
        return 0.0

    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    union = area_a + area_b - intersection

    return intersection / union if union > 0 else 0.0
