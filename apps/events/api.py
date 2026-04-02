from django.shortcuts import get_object_or_404
from django.utils import timezone
from ninja import Router

from apps.events.models import Event
from apps.events.schemas import EventAcknowledge, EventOut

router = Router(tags=['Events'])


@router.get('/', response=list[EventOut])
def list_events(request, event_type: str = None, priority: str = None, camera_id: int = None):
    qs = Event.objects.all()
    if event_type:
        qs = qs.filter(event_type=event_type)
    if priority:
        qs = qs.filter(priority=priority)
    if camera_id:
        qs = qs.filter(camera_id=camera_id)
    return qs[:100]


@router.get('/{event_id}', response=EventOut)
def get_event(request, event_id: int):
    return get_object_or_404(Event, id=event_id)


@router.patch('/{event_id}/acknowledge', response=EventOut)
def acknowledge_event(request, event_id: int, payload: EventAcknowledge):
    event = get_object_or_404(Event, id=event_id)
    event.is_acknowledged = payload.is_acknowledged
    event.acknowledged_by = request.user if request.user.is_authenticated else None
    event.acknowledged_at = timezone.now() if payload.is_acknowledged else None
    event.save()
    return event
