from django.urls import path
from .views import TelemetryPushView, IoTDeviceListView, TelemetryHistoryView

urlpatterns = [
    path('telemetry/', TelemetryPushView.as_view(), name='iot_telemetry_push'),
    path('devices/', IoTDeviceListView.as_view(), name='iot_device_list'),
    path('devices/<int:device_id>/readings/', TelemetryHistoryView.as_view(), name='iot_telemetry_history'),
]
