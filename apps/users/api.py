from datetime import datetime, timedelta, timezone

import jwt
from django.conf import settings
from django.contrib.auth import authenticate
from ninja import Router
from ninja.errors import HttpError

from apps.users.models import User
from apps.users.schemas import LoginSchema, TokenSchema, UserCreate, UserOut

router = Router(tags=['Users'])

TOKEN_EXPIRY_HOURS = 24


def _generate_token(user: User) -> str:
    payload = {
        'user_id': user.id,
        'username': user.username,
        'role': user.role,
        'exp': datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRY_HOURS),
        'iat': datetime.now(timezone.utc),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')


@router.post('/login', response=TokenSchema)
def login(request, payload: LoginSchema):
    user = authenticate(username=payload.username, password=payload.password)
    if user is None:
        raise HttpError(401, 'Invalid credentials')
    return TokenSchema(access_token=_generate_token(user))


@router.post('/register', response={201: UserOut})
def register(request, payload: UserCreate):
    if User.objects.filter(username=payload.username).exists():
        raise HttpError(409, 'Username already exists')
    if User.objects.filter(email=payload.email).exists():
        raise HttpError(409, 'Email already exists')
    user = User.objects.create_user(
        username=payload.username,
        email=payload.email,
        password=payload.password,
        role=payload.role,
        phone_number=payload.phone_number,
        first_name=payload.first_name,
        last_name=payload.last_name,
    )
    return 201, user


@router.get('/me', response=UserOut)
def me(request):
    if not request.user.is_authenticated:
        raise HttpError(401, 'Not authenticated')
    return request.user


@router.post('/refresh', response=TokenSchema)
def refresh_token(request):
    if not request.user.is_authenticated:
        raise HttpError(401, 'Not authenticated')
    return TokenSchema(access_token=_generate_token(request.user))
