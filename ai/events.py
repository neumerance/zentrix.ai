import json
import time
from typing import Optional

import numpy as np
import redis
import structlog

from ai.trackers import TrackedObject

logger = structlog.get_logger()

STREAM_KEY = 'zentrix:events'


class EventEmitter:
    def __init__(self, redis_client: redis.Redis, stream_key: str = STREAM_KEY):
        self._redis = redis_client
        self._stream_key = stream_key

    def emit(self, tracked_objects: list[TrackedObject]) -> None:
        for obj in tracked_objects:
            event = self._build_event(obj)
            try:
                self._redis.xadd(self._stream_key, event)
            except redis.RedisError:
                logger.exception(
                    'events.publish_failed',
                    camera_id=obj.camera_id,
                    track_id=obj.track_id,
                )

    def _build_event(self, obj: TrackedObject) -> dict[str, str]:
        event: dict[str, str] = {
            'camera_id': str(obj.camera_id),
            'event_type': self._classify_event(obj),
            'label': obj.label,
            'confidence': f'{obj.confidence:.4f}',
            'track_id': str(obj.track_id),
            'bbox': json.dumps(obj.bbox),
            'timestamp': f'{time.time():.6f}',
        }

        metadata = dict(obj.metadata)

        if obj.embedding is not None:
            metadata['has_embedding'] = True
            metadata['embedding_dim'] = len(obj.embedding)

        if metadata:
            event['metadata'] = json.dumps(metadata, default=_json_default)

        return event

    @staticmethod
    def _classify_event(obj: TrackedObject) -> str:
        if obj.label == 'person':
            return 'person_detected'
        if obj.label == 'face':
            return 'face_detected'
        if obj.label in ('car', 'bus', 'truck'):
            return 'vehicle_detected'
        return 'object_detected'


def _json_default(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.float32, np.float64)):
        return float(o)
    if isinstance(o, (np.int32, np.int64)):
        return int(o)
    raise TypeError(f'Object of type {type(o)} is not JSON serializable')
