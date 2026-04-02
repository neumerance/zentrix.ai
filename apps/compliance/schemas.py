from datetime import datetime
from typing import Any, Optional

from ninja import Schema


class RetentionPolicyIn(Schema):
    name: str
    model_name: str
    retention_days: int = 90
    delete_media: bool = True
    is_active: bool = True


class RetentionPolicyUpdate(Schema):
    name: Optional[str] = None
    model_name: Optional[str] = None
    retention_days: Optional[int] = None
    delete_media: Optional[bool] = None
    is_active: Optional[bool] = None


class RetentionPolicyOut(Schema):
    id: int
    name: str
    model_name: str
    retention_days: int
    delete_media: bool
    is_active: bool
    last_run: Optional[datetime]
    created_at: datetime
    updated_at: datetime


class DataAccessLogOut(Schema):
    id: int
    user_id: Optional[int]
    action: str
    resource_type: str
    resource_id: str
    ip_address: Optional[str]
    timestamp: datetime
    details: dict[str, Any]
