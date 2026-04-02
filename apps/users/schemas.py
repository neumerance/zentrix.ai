from datetime import datetime
from typing import Optional

from ninja import Schema


class UserCreate(Schema):
    username: str
    email: str
    password: str
    role: str = 'viewer'
    phone_number: str = ''
    first_name: str = ''
    last_name: str = ''


class UserOut(Schema):
    id: int
    username: str
    email: str
    role: str
    phone_number: str
    first_name: str
    last_name: str
    is_active: bool
    date_joined: datetime
    last_login: Optional[datetime]


class LoginSchema(Schema):
    username: str
    password: str


class TokenSchema(Schema):
    access_token: str
    token_type: str = 'bearer'
