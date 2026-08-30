from rest_framework import viewsets, permissions, decorators, response, status
from drf_spectacular.utils import extend_schema, OpenApiResponse
from .models import Alert, DevicePushToken
from .serializers import AlertSerializer, DevicePushTokenSerializer


class AlertViewSet(viewsets.ModelViewSet):
    serializer_class = AlertSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return Alert.objects.filter(farm__owner=self.request.user)

    @extend_schema(summary="Marquer une alerte comme lue")
    @decorators.action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        alert = self.get_object()
        alert.is_read = True
        alert.save()
        return response.Response({'status': 'Alerte marquée comme lue.'})

    @extend_schema(summary="Marquer toutes les alertes comme lues")
    @decorators.action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        alerts = self.get_queryset().filter(is_read=False)
        count = alerts.update(is_read=True)
        return response.Response({'status': f'{count} alertes marquées comme lues.'})

    @extend_schema(summary="Nombre d'alertes non lues")
    @decorators.action(detail=False, methods=['get'], url_path='unread-count')
    def unread_count(self, request):
        count = self.get_queryset().filter(is_read=False).count()
        return response.Response({'unread_count': count})

    @extend_schema(
        summary="Enregistrer un terminal pour les notifications push (FCM/Web)",
        request=DevicePushTokenSerializer,
        responses={200: OpenApiResponse(description="Token enregistré avec succès.")}
    )
    @decorators.action(detail=False, methods=['post'], url_path='register-device')
    def register_device(self, request):
        token_str = request.data.get('token')
        platform_str = request.data.get('platform', DevicePushToken.Platform.WEB)

        if not token_str:
            return response.Response({'error': 'Le champ token est obligatoire.'}, status=status.HTTP_400_BAD_REQUEST)

        device_token, created = DevicePushToken.objects.update_or_create(
            token=token_str,
            defaults={
                'user': request.user,
                'platform': platform_str,
                'is_active': True,
            }
        )

        return response.Response({
            'status': 'Jeton de notification enregistré avec succès.',
            'device_id': device_token.id,
            'created': created,
        }, status=status.HTTP_200_OK)

    @extend_schema(summary="Désenregistrer un terminal Push lors de la déconnexion")
    @decorators.action(detail=False, methods=['post'], url_path='unregister-device')
    def unregister_device(self, request):
        token_str = request.data.get('token')
        if token_str:
            DevicePushToken.objects.filter(user=request.user, token=token_str).update(is_active=False)
        return response.Response({'status': 'Terminal désinscrit des notifications push.'})
