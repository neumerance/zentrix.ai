from django.shortcuts import get_object_or_404
from ninja import Router

from apps.cameras.models import Camera
from apps.cameras.schemas import CameraIn, CameraOut, CameraUpdate

router = Router(tags=['Cameras'])


@router.get('/', response=list[CameraOut])
def list_cameras(request):
    return Camera.objects.all()


@router.get('/{camera_id}', response=CameraOut)
def get_camera(request, camera_id: int):
    return get_object_or_404(Camera, id=camera_id)


@router.post('/', response={201: CameraOut})
def create_camera(request, payload: CameraIn):
    camera = Camera.objects.create(**payload.dict())
    return 201, camera


@router.patch('/{camera_id}', response=CameraOut)
def update_camera(request, camera_id: int, payload: CameraUpdate):
    camera = get_object_or_404(Camera, id=camera_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(camera, attr, value)
    camera.save()
    return camera


@router.delete('/{camera_id}', response={204: None})
def delete_camera(request, camera_id: int):
    camera = get_object_or_404(Camera, id=camera_id)
    camera.delete()
    return 204, None
