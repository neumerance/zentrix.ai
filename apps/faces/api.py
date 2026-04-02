from django.shortcuts import get_object_or_404
from ninja import Router

from apps.faces.models import FaceProfile
from apps.faces.schemas import FaceProfileIn, FaceProfileOut, FaceProfileUpdate

router = Router(tags=['Faces'])


@router.get('/', response=list[FaceProfileOut])
def list_profiles(request):
    return FaceProfile.objects.all()


@router.get('/{profile_id}', response=FaceProfileOut)
def get_profile(request, profile_id: int):
    return get_object_or_404(FaceProfile, id=profile_id)


@router.post('/', response={201: FaceProfileOut})
def create_profile(request, payload: FaceProfileIn):
    profile = FaceProfile.objects.create(**payload.dict())
    return 201, profile


@router.patch('/{profile_id}', response=FaceProfileOut)
def update_profile(request, profile_id: int, payload: FaceProfileUpdate):
    profile = get_object_or_404(FaceProfile, id=profile_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(profile, attr, value)
    profile.save()
    return profile


@router.delete('/{profile_id}', response={204: None})
def delete_profile(request, profile_id: int):
    profile = get_object_or_404(FaceProfile, id=profile_id)
    profile.delete()
    return 204, None
