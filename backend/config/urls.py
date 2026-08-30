from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # OpenAPI Schema & Docs
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    
    # Apps API endpoints
    path('api/auth/', include('accounts.urls')),
    path('api/farms/', include('farms.urls')),
    path('api/crops/', include('crops.urls')),
    path('api/weather/', include('weather.urls')),
    path('api/irrigation/', include('irrigation.urls')),
    path('api/finance/', include('finance.urls')),
    path('api/alerts/', include('alerts.urls')),
    path('api/sync/', include('sync.urls')),
    path('api/ai/', include('ai_diagnosis.urls')),
    path('api/iot/', include('iot.urls')),
    # Hardware-Agnostic Universal Data Ingestion (LoRaWAN, MQTT, Webhook, ...)
    path('api/v1/integrations/', include('integrations.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
