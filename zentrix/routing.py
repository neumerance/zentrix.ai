from apps.alerts.routing import websocket_urlpatterns as alerts_ws
from apps.events.routing import websocket_urlpatterns as events_ws

websocket_urlpatterns = events_ws + alerts_ws
