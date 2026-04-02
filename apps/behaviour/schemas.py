from datetime import datetime
from typing import Any, Optional

from ninja import Schema


class ROIZoneIn(Schema):
    camera_id: int
    name: str
    zone_type: str
    polygon: list[list[float]]
    is_active: bool = True


class ROIZoneUpdate(Schema):
    name: Optional[str] = None
    zone_type: Optional[str] = None
    polygon: Optional[list[list[float]]] = None
    is_active: Optional[bool] = None


class ROIZoneOut(Schema):
    id: int
    camera_id: int
    name: str
    zone_type: str
    polygon: list[list[float]]
    is_active: bool
    created_at: datetime
    updated_at: datetime


class BehaviourRuleIn(Schema):
    zone_id: int
    rule_type: str
    parameters: dict[str, Any] = {}
    alert_priority: str = 'medium'
    is_active: bool = True


class BehaviourRuleUpdate(Schema):
    rule_type: Optional[str] = None
    parameters: Optional[dict[str, Any]] = None
    alert_priority: Optional[str] = None
    is_active: Optional[bool] = None


class BehaviourRuleOut(Schema):
    id: int
    zone_id: int
    rule_type: str
    parameters: dict[str, Any]
    alert_priority: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
