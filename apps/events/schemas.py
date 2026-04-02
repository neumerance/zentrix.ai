from datetime import datetime
from typing import Any, Optional

from ninja import Schema


class EventOut(Schema):
    id: int
    camera_id: int
    event_type: str
    priority: str
    confidence: float
    snapshot_path: str
    clip_path: str
    thumbnail_path: str
    metadata: dict[str, Any]
    track_id: Optional[int]
    face_profile_id: Optional[int]
    is_acknowledged: bool
    acknowledged_by_id: Optional[int]
    acknowledged_at: Optional[datetime]
    detected_at: datetime
    created_at: datetime


class EventAcknowledge(Schema):
    is_acknowledged: bool = True
