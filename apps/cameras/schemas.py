from datetime import datetime
from typing import Optional

from ninja import Schema


class CameraIn(Schema):
    name: str
    rtsp_url: str
    location: str = ''
    description: str = ''
    is_active: bool = True
    onvif_host: Optional[str] = None
    onvif_port: Optional[int] = 80
    onvif_username: str = ''
    onvif_password: str = ''
    snapshot_url: str = ''
    resolution_width: Optional[int] = None
    resolution_height: Optional[int] = None
    fps: int = 25


class CameraUpdate(Schema):
    name: Optional[str] = None
    rtsp_url: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    onvif_host: Optional[str] = None
    onvif_port: Optional[int] = None
    onvif_username: Optional[str] = None
    onvif_password: Optional[str] = None
    snapshot_url: Optional[str] = None
    resolution_width: Optional[int] = None
    resolution_height: Optional[int] = None
    fps: Optional[int] = None


class CameraOut(Schema):
    id: int
    name: str
    rtsp_url: str
    location: str
    description: str
    is_active: bool
    status: str
    onvif_host: Optional[str]
    onvif_port: Optional[int]
    onvif_username: str
    snapshot_url: str
    resolution_width: Optional[int]
    resolution_height: Optional[int]
    fps: int
    last_seen: Optional[datetime]
    created_at: datetime
    updated_at: datetime
