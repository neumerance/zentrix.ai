from datetime import datetime
from typing import Optional

from ninja import Schema


class FaceProfileIn(Schema):
    name: str
    notes: str = ''
    is_watchlisted: bool = False
    watchlist_reason: str = ''


class FaceProfileUpdate(Schema):
    name: Optional[str] = None
    notes: Optional[str] = None
    is_watchlisted: Optional[bool] = None
    watchlist_reason: Optional[str] = None


class FaceProfileOut(Schema):
    id: int
    name: str
    notes: str
    photo: Optional[str] = None
    is_watchlisted: bool
    watchlist_reason: str
    created_at: datetime
    updated_at: datetime


class FaceEmbeddingOut(Schema):
    id: int
    profile_id: int
    source_photo: Optional[str] = None
    created_at: datetime
