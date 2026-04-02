from django.shortcuts import get_object_or_404
from ninja import Router

from apps.vehicles.models import VehicleEvent, WatchlistPlate
from apps.vehicles.schemas import (
    VehicleEventOut,
    WatchlistPlateIn,
    WatchlistPlateOut,
    WatchlistPlateUpdate,
)

router = Router(tags=['Vehicles'])


@router.get('/watchlist/', response=list[WatchlistPlateOut])
def list_watchlist_plates(request):
    return WatchlistPlate.objects.all()


@router.get('/watchlist/{plate_id}', response=WatchlistPlateOut)
def get_watchlist_plate(request, plate_id: int):
    return get_object_or_404(WatchlistPlate, id=plate_id)


@router.post('/watchlist/', response={201: WatchlistPlateOut})
def create_watchlist_plate(request, payload: WatchlistPlateIn):
    plate = WatchlistPlate.objects.create(**payload.dict())
    return 201, plate


@router.patch('/watchlist/{plate_id}', response=WatchlistPlateOut)
def update_watchlist_plate(request, plate_id: int, payload: WatchlistPlateUpdate):
    plate = get_object_or_404(WatchlistPlate, id=plate_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(plate, attr, value)
    plate.save()
    return plate


@router.delete('/watchlist/{plate_id}', response={204: None})
def delete_watchlist_plate(request, plate_id: int):
    plate = get_object_or_404(WatchlistPlate, id=plate_id)
    plate.delete()
    return 204, None


@router.get('/events/', response=list[VehicleEventOut])
def list_vehicle_events(request):
    return VehicleEvent.objects.select_related('camera').all()[:100]


@router.get('/events/{event_id}', response=VehicleEventOut)
def get_vehicle_event(request, event_id: int):
    return get_object_or_404(VehicleEvent, id=event_id)
