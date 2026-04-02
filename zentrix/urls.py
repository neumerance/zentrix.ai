from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from ninja import NinjaAPI

from apps.alerts.api import router as alerts_router
from apps.behaviour.api import router as behaviour_router
from apps.cameras.api import router as cameras_router
from apps.compliance.api import router as compliance_router
from apps.events.api import router as events_router
from apps.faces.api import router as faces_router
from apps.users.api import router as users_router
from apps.vehicles.api import router as vehicles_router

api = NinjaAPI(
    title='Zentrix API',
    version='1.0.0',
    urls_namespace='api-v1',
)

api.add_router('/cameras/', cameras_router)
api.add_router('/faces/', faces_router)
api.add_router('/vehicles/', vehicles_router)
api.add_router('/behaviour/', behaviour_router)
api.add_router('/events/', events_router)
api.add_router('/alerts/', alerts_router)
api.add_router('/compliance/', compliance_router)
api.add_router('/users/', users_router)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', api.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

    if 'debug_toolbar' in settings.INSTALLED_APPS:
        import debug_toolbar

        urlpatterns.insert(0, path('__debug__/', debug_toolbar.urls))
