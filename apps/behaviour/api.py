from django.shortcuts import get_object_or_404
from ninja import Router

from apps.behaviour.models import BehaviourRule, ROIZone
from apps.behaviour.schemas import (
    BehaviourRuleIn,
    BehaviourRuleOut,
    BehaviourRuleUpdate,
    ROIZoneIn,
    ROIZoneOut,
    ROIZoneUpdate,
)

router = Router(tags=['Behaviour'])


# ROI Zones

@router.get('/zones/', response=list[ROIZoneOut])
def list_zones(request):
    return ROIZone.objects.select_related('camera').all()


@router.get('/zones/{zone_id}', response=ROIZoneOut)
def get_zone(request, zone_id: int):
    return get_object_or_404(ROIZone, id=zone_id)


@router.post('/zones/', response={201: ROIZoneOut})
def create_zone(request, payload: ROIZoneIn):
    zone = ROIZone.objects.create(**payload.dict())
    return 201, zone


@router.patch('/zones/{zone_id}', response=ROIZoneOut)
def update_zone(request, zone_id: int, payload: ROIZoneUpdate):
    zone = get_object_or_404(ROIZone, id=zone_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(zone, attr, value)
    zone.save()
    return zone


@router.delete('/zones/{zone_id}', response={204: None})
def delete_zone(request, zone_id: int):
    zone = get_object_or_404(ROIZone, id=zone_id)
    zone.delete()
    return 204, None


# Behaviour Rules

@router.get('/rules/', response=list[BehaviourRuleOut])
def list_rules(request):
    return BehaviourRule.objects.select_related('zone').all()


@router.get('/rules/{rule_id}', response=BehaviourRuleOut)
def get_rule(request, rule_id: int):
    return get_object_or_404(BehaviourRule, id=rule_id)


@router.post('/rules/', response={201: BehaviourRuleOut})
def create_rule(request, payload: BehaviourRuleIn):
    rule = BehaviourRule.objects.create(**payload.dict())
    return 201, rule


@router.patch('/rules/{rule_id}', response=BehaviourRuleOut)
def update_rule(request, rule_id: int, payload: BehaviourRuleUpdate):
    rule = get_object_or_404(BehaviourRule, id=rule_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(rule, attr, value)
    rule.save()
    return rule


@router.delete('/rules/{rule_id}', response={204: None})
def delete_rule(request, rule_id: int):
    rule = get_object_or_404(BehaviourRule, id=rule_id)
    rule.delete()
    return 204, None
