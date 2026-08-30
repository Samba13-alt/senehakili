from django.urls import path
from .views import UniversalIngestView

urlpatterns = [
    path('ingest/', UniversalIngestView.as_view(), name='universal_ingest'),
]
