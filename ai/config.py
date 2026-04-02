import os
from dataclasses import dataclass


@dataclass
class PipelineConfig:
    inference_fps: int = 10
    motion_threshold: float = 0.02
    batch_size: int = 8
    model_path: str = './storage/models'
    redis_url: str = 'redis://localhost:6379/0'
    postgres_host: str = 'localhost'
    postgres_port: int = 5432
    postgres_db: str = 'zentrix'
    postgres_user: str = 'zentrix'
    postgres_password: str = ''
    face_confidence_threshold: float = 0.65
    detection_confidence_threshold: float = 0.5
    person_confidence_threshold: float = 0.5
    vehicle_confidence_threshold: float = 0.5

    @classmethod
    def from_env(cls) -> 'PipelineConfig':
        return cls(
            inference_fps=int(os.environ.get('AI_INFERENCE_FPS', '10')),
            motion_threshold=float(os.environ.get('AI_MOTION_THRESHOLD', '0.02')),
            batch_size=int(os.environ.get('AI_BATCH_SIZE', '8')),
            model_path=os.environ.get('AI_MODEL_PATH', './storage/models'),
            redis_url=os.environ.get('REDIS_URL', 'redis://localhost:6379/0'),
            postgres_host=os.environ.get('POSTGRES_HOST', 'localhost'),
            postgres_port=int(os.environ.get('POSTGRES_PORT', '5432')),
            postgres_db=os.environ.get('POSTGRES_DB', 'zentrix'),
            postgres_user=os.environ.get('POSTGRES_USER', 'zentrix'),
            postgres_password=os.environ.get('POSTGRES_PASSWORD', ''),
            face_confidence_threshold=float(os.environ.get('AI_FACE_CONFIDENCE', '0.65')),
            detection_confidence_threshold=float(os.environ.get('AI_DETECTION_CONFIDENCE', '0.5')),
            person_confidence_threshold=float(os.environ.get('AI_PERSON_CONFIDENCE', '0.5')),
            vehicle_confidence_threshold=float(os.environ.get('AI_VEHICLE_CONFIDENCE', '0.5')),
        )
