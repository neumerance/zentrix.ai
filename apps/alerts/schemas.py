from datetime import datetime
from typing import Any, Optional

from ninja import Schema


class AlertConfigIn(Schema):
    event_types: list[str] = []
    channels: list[str] = []
    min_priority: str = 'medium'
    is_active: bool = True


class AlertConfigUpdate(Schema):
    event_types: Optional[list[str]] = None
    channels: Optional[list[str]] = None
    min_priority: Optional[str] = None
    is_active: Optional[bool] = None


class AlertConfigOut(Schema):
    id: int
    user_id: int
    event_types: list[str]
    channels: list[str]
    min_priority: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class AlertOut(Schema):
    id: int
    event_id: int
    channel: str
    status: str
    recipient: str
    error_message: str
    sent_at: Optional[datetime]
    created_at: datetime


class WebhookEndpointIn(Schema):
    name: str
    url: str
    auth_type: str = 'none'
    auth_value: str = ''
    event_types: list[str] = []
    is_active: bool = True


class WebhookEndpointUpdate(Schema):
    name: Optional[str] = None
    url: Optional[str] = None
    auth_type: Optional[str] = None
    auth_value: Optional[str] = None
    event_types: Optional[list[str]] = None
    is_active: Optional[bool] = None


class WebhookEndpointOut(Schema):
    id: int
    name: str
    url: str
    auth_type: str
    event_types: list[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime
