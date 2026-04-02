from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import numpy as np
import onnxruntime as ort
import structlog

from ai.config import PipelineConfig

logger = structlog.get_logger()

Frame = tuple[int, np.ndarray]


@dataclass
class Detection:
    camera_id: int
    label: str
    confidence: float
    bbox: tuple[float, float, float, float]  # x1, y1, x2, y2
    embedding: Optional[np.ndarray] = None
    keypoints: Optional[np.ndarray] = None
    metadata: dict = field(default_factory=dict)


class DetectorPipeline:
    def __init__(self, model_path: str, config: Optional[PipelineConfig] = None):
        self.model_path = Path(model_path)
        self.config = config or PipelineConfig()

        self._providers = self._get_providers()
        self._person_vehicle_session: Optional[ort.InferenceSession] = None
        self._face_session: Optional[ort.InferenceSession] = None
        self._arcface_session: Optional[ort.InferenceSession] = None
        self._pose_session: Optional[ort.InferenceSession] = None

        self._load_models()

    def run(self, batch: list[Frame]) -> list[Detection]:
        detections: list[Detection] = []

        for camera_id, frame in batch:
            person_vehicle = self._detect_persons_vehicles(camera_id, frame)
            detections.extend(person_vehicle)

            faces = self._detect_faces(camera_id, frame)
            for face in faces:
                face.embedding = self._extract_embedding(frame, face.bbox)
            detections.extend(faces)

        return detections

    def _get_providers(self) -> list[str]:
        available = ort.get_available_providers()
        providers = []

        if 'CUDAExecutionProvider' in available:
            providers.append('CUDAExecutionProvider')
        if 'CoreMLExecutionProvider' in available:
            providers.append('CoreMLExecutionProvider')

        providers.append('CPUExecutionProvider')

        logger.info('detectors.providers', providers=providers)
        return providers

    def _load_models(self):
        self._person_vehicle_session = self._load_session('yolov8n.onnx')
        self._face_session = self._load_session('scrfd_10g_bnkps.onnx')
        self._arcface_session = self._load_session('arcface_r100.onnx')
        self._pose_session = self._load_session('yolov8n-pose.onnx')

    def _load_session(self, filename: str) -> Optional[ort.InferenceSession]:
        model_file = self.model_path / filename
        if not model_file.exists():
            logger.warning('detectors.model_not_found', path=str(model_file))
            return None

        session = ort.InferenceSession(str(model_file), providers=self._providers)
        logger.info('detectors.model_loaded', model=filename)
        return session

    def _detect_persons_vehicles(
        self, camera_id: int, frame: np.ndarray,
    ) -> list[Detection]:
        if self._person_vehicle_session is None:
            return []

        input_tensor = self._preprocess_yolo(frame)
        input_name = self._person_vehicle_session.get_inputs()[0].name
        outputs = self._person_vehicle_session.run(None, {input_name: input_tensor})

        return self._parse_yolo_output(camera_id, frame, outputs)

    def _detect_faces(self, camera_id: int, frame: np.ndarray) -> list[Detection]:
        if self._face_session is None:
            return []

        input_tensor = self._preprocess_face(frame)
        input_name = self._face_session.get_inputs()[0].name
        outputs = self._face_session.run(None, {input_name: input_tensor})

        return self._parse_face_output(camera_id, frame, outputs)

    def _extract_embedding(
        self, frame: np.ndarray, bbox: tuple[float, float, float, float],
    ) -> Optional[np.ndarray]:
        if self._arcface_session is None:
            return None

        x1, y1, x2, y2 = [int(c) for c in bbox]
        face_crop = frame[y1:y2, x1:x2]

        if face_crop.size == 0:
            return None

        input_tensor = self._preprocess_arcface(face_crop)
        input_name = self._arcface_session.get_inputs()[0].name
        outputs = self._arcface_session.run(None, {input_name: input_tensor})

        embedding = outputs[0][0]
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm

        return embedding

    def _preprocess_yolo(self, frame: np.ndarray) -> np.ndarray:
        """Resize to 640x640, normalize, NCHW format."""
        import cv2

        resized = cv2.resize(frame, (640, 640))
        blob = resized.astype(np.float32) / 255.0
        blob = blob.transpose(2, 0, 1)
        return np.expand_dims(blob, axis=0)

    def _preprocess_face(self, frame: np.ndarray) -> np.ndarray:
        import cv2

        resized = cv2.resize(frame, (640, 640))
        blob = resized.astype(np.float32)
        blob = (blob - 127.5) / 128.0
        blob = blob.transpose(2, 0, 1)
        return np.expand_dims(blob, axis=0)

    def _preprocess_arcface(self, face_crop: np.ndarray) -> np.ndarray:
        import cv2

        resized = cv2.resize(face_crop, (112, 112))
        blob = resized.astype(np.float32)
        blob = (blob - 127.5) / 128.0
        blob = blob.transpose(2, 0, 1)
        return np.expand_dims(blob, axis=0)

    def _parse_yolo_output(
        self, camera_id: int, frame: np.ndarray, outputs: list,
    ) -> list[Detection]:
        # YOLO output shape: [1, num_classes+4, num_detections]
        # Transpose to [num_detections, num_classes+4] for easier parsing
        detections: list[Detection] = []
        output = outputs[0]

        if output.ndim == 3:
            output = output[0].T

        h, w = frame.shape[:2]
        scale_x, scale_y = w / 640.0, h / 640.0

        yolo_labels = {0: 'person', 2: 'car', 5: 'bus', 7: 'truck'}

        for row in output:
            cx, cy, bw, bh = row[:4]
            class_scores = row[4:]
            class_id = int(np.argmax(class_scores))
            confidence = float(class_scores[class_id])

            if class_id not in yolo_labels:
                continue

            label = yolo_labels[class_id]
            threshold = (
                self.config.person_confidence_threshold
                if label == 'person'
                else self.config.vehicle_confidence_threshold
            )

            if confidence < threshold:
                continue

            x1 = (cx - bw / 2) * scale_x
            y1 = (cy - bh / 2) * scale_y
            x2 = (cx + bw / 2) * scale_x
            y2 = (cy + bh / 2) * scale_y

            detections.append(Detection(
                camera_id=camera_id,
                label=label,
                confidence=confidence,
                bbox=(x1, y1, x2, y2),
            ))

        return detections

    def _parse_face_output(
        self, camera_id: int, frame: np.ndarray, outputs: list,
    ) -> list[Detection]:
        detections: list[Detection] = []
        # SCRFD outputs: scores, bboxes, keypoints per stride
        # Simplified: assume concatenated [num_faces, 5] (x1,y1,x2,y2,score)
        if not outputs or outputs[0].size == 0:
            return detections

        h, w = frame.shape[:2]
        scale_x, scale_y = w / 640.0, h / 640.0

        for output in outputs:
            if output.ndim < 2:
                continue

            for row in output:
                if len(row) < 5:
                    continue

                score = float(row[4]) if len(row) >= 5 else float(row[-1])
                if score < self.config.face_confidence_threshold:
                    continue

                x1 = float(row[0]) * scale_x
                y1 = float(row[1]) * scale_y
                x2 = float(row[2]) * scale_x
                y2 = float(row[3]) * scale_y

                detections.append(Detection(
                    camera_id=camera_id,
                    label='face',
                    confidence=score,
                    bbox=(x1, y1, x2, y2),
                ))

        return detections
