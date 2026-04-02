from django.shortcuts import get_object_or_404
from ninja import Router

from apps.compliance.models import DataAccessLog, RetentionPolicy
from apps.compliance.schemas import (
    DataAccessLogOut,
    RetentionPolicyIn,
    RetentionPolicyOut,
    RetentionPolicyUpdate,
)

router = Router(tags=['Compliance'])


# Retention Policies

@router.get('/retention/', response=list[RetentionPolicyOut])
def list_retention_policies(request):
    return RetentionPolicy.objects.all()


@router.get('/retention/{policy_id}', response=RetentionPolicyOut)
def get_retention_policy(request, policy_id: int):
    return get_object_or_404(RetentionPolicy, id=policy_id)


@router.post('/retention/', response={201: RetentionPolicyOut})
def create_retention_policy(request, payload: RetentionPolicyIn):
    policy = RetentionPolicy.objects.create(**payload.dict())
    return 201, policy


@router.patch('/retention/{policy_id}', response=RetentionPolicyOut)
def update_retention_policy(request, policy_id: int, payload: RetentionPolicyUpdate):
    policy = get_object_or_404(RetentionPolicy, id=policy_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(policy, attr, value)
    policy.save()
    return policy


@router.delete('/retention/{policy_id}', response={204: None})
def delete_retention_policy(request, policy_id: int):
    policy = get_object_or_404(RetentionPolicy, id=policy_id)
    policy.delete()
    return 204, None


# Data Access Logs

@router.get('/access-logs/', response=list[DataAccessLogOut])
def list_access_logs(request, action: str = None, resource_type: str = None):
    qs = DataAccessLog.objects.all()
    if action:
        qs = qs.filter(action=action)
    if resource_type:
        qs = qs.filter(resource_type=resource_type)
    return qs[:100]


@router.get('/access-logs/{log_id}', response=DataAccessLogOut)
def get_access_log(request, log_id: int):
    return get_object_or_404(DataAccessLog, id=log_id)
