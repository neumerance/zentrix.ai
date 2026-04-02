from datetime import datetime
from typing import Optional

from ninja import Schema


class WatchlistPlateIn(Schema):
    plate_number: str
    description: str = ''
    alert_priority: str = 'high'
    is_active: bool = True


class WatchlistPlateUpdate(Schema):
    plate_number: Optional[str] = None
    description: Optional[str] = None
    alert_priority: Optional[str] = None
    is_active: Optional[bool] = None


class WatchlistPlateOut(Schema):
    id: int
    plate_number: str
    description: str
    alert_priority: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class VehicleEventOut(Schema):
    id: int
    camera_id: int
    plate_number: str
    plate_confidence: float
    vehicle_type: str
    vehicle_make: str
    vehicle_model: str
    vehicle_color: str
    snapshot_path: str
    is_watchlist_match: bool
    track_id: Optional[int]
    detected_at: datetime
    created_at: datetime
