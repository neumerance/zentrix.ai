from typing import Any

import cv2
import numpy as np
import structlog

logger = structlog.get_logger()

Frame = tuple[int, np.ndarray]


class FramePreprocessor:
    def __init__(self, motion_threshold: float = 0.02):
        self._motion_threshold = motion_threshold
        self._subtractors: dict[int, cv2.BackgroundSubtractorMOG2] = {}

    def filter(self, frames: list[Frame]) -> list[Frame]:
        active: list[Frame] = []

        for camera_id, frame in frames:
            if self._has_motion(camera_id, frame):
                active.append((camera_id, frame))

        return active

    def _has_motion(self, camera_id: int, frame: np.ndarray) -> bool:
        subtractor = self._get_subtractor(camera_id)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        small = cv2.resize(gray, (320, 240))

        mask = subtractor.apply(small)

        # Threshold to binary and calculate ratio of moving pixels
        _, thresh = cv2.threshold(mask, 200, 255, cv2.THRESH_BINARY)
        motion_ratio = np.count_nonzero(thresh) / thresh.size

        return motion_ratio >= self._motion_threshold

    def _get_subtractor(self, camera_id: int) -> cv2.BackgroundSubtractorMOG2:
        if camera_id not in self._subtractors:
            self._subtractors[camera_id] = cv2.createBackgroundSubtractorMOG2(
                history=500,
                varThreshold=16,
                detectShadows=False,
            )
        return self._subtractors[camera_id]

    def reset(self, camera_id: int) -> None:
        self._subtractors.pop(camera_id, None)
