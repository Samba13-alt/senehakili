from rest_framework.routers import DefaultRouter
from .views import CropViewSet, CropCycleViewSet

router = DefaultRouter()
router.register(r'crops', CropViewSet, basename='crop')
router.register(r'crop-cycles', CropCycleViewSet, basename='crop-cycle')

urlpatterns = router.urls
