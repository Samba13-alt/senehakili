from rest_framework import viewsets, permissions, exceptions
from .models import Crop, CropCycle
from .serializers import CropSerializer, CropCycleSerializer

class CropViewSet(viewsets.ModelViewSet):
    queryset = Crop.objects.all()
    serializer_class = CropSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)

class CropCycleViewSet(viewsets.ModelViewSet):
    serializer_class = CropCycleSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return CropCycle.objects.filter(field__farm__owner=self.request.user)

    def perform_create(self, serializer):
        field = serializer.validated_data['field']
        if field.farm.owner != self.request.user:
            raise exceptions.PermissionDenied("Vous n'êtes pas propriétaire de cette parcelle.")
        serializer.save()
