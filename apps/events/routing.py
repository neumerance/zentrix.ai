from django.urls import path

from apps.events.consumers import EventConsumer

websocket_urlpatterns = [
    path('ws/events/', EventConsumer.as_asgi()),
]
