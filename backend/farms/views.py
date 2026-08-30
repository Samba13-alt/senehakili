from rest_framework import viewsets, permissions, exceptions
from .models import Farm, Field
from .serializers import FarmSerializer, FieldSerializer

class IsFarmOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'owner'):
            return obj.owner == request.user
        elif hasattr(obj, 'farm'):
            return obj.farm.owner == request.user
        return False

class FarmViewSet(viewsets.ModelViewSet):
    serializer_class = FarmSerializer
    permission_classes = (permissions.IsAuthenticated, IsFarmOwner)

    def get_queryset(self):
        return Farm.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class FieldViewSet(viewsets.ModelViewSet):
    serializer_class = FieldSerializer
    permission_classes = (permissions.IsAuthenticated, IsFarmOwner)

    def get_queryset(self):
        return Field.objects.filter(farm__owner=self.request.user)

    def perform_create(self, serializer):
        farm_id = self.request.data.get('farm')
        try:
            farm = Farm.objects.get(id=farm_id, owner=self.request.user)
        except Farm.DoesNotExist:
            raise exceptions.PermissionDenied("Vous n'êtes pas propriétaire de cette ferme.")
        serializer.save(farm=farm)
