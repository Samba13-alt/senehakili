from rest_framework import views, permissions, exceptions, status
from rest_framework.response import Response
from farms.models import Farm
from .models import WeatherData
from .serializers import WeatherDataSerializer
from .services import WeatherService
import datetime

class WeatherForecastView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        farm_id = request.query_params.get('farm_id')
        if not farm_id:
            first_farm = Farm.objects.filter(owner=request.user).first()
            if not first_farm:
                return Response({"detail": "Aucune ferme trouvée. Veuillez créer une ferme d'abord."}, status=status.HTTP_404_NOT_FOUND)
            farm = first_farm
        else:
            try:
                farm = Farm.objects.get(id=farm_id, owner=request.user)
            except Farm.DoesNotExist:
                raise exceptions.PermissionDenied("Ferme non trouvée ou accès refusé.")

        records = WeatherService.fetch_and_cache_forecast(farm)
        serializer = WeatherDataSerializer(records, many=True)
        return Response({
            'farm': {
                'id': farm.id,
                'name': farm.name,
                'region': farm.region,
            },
            'forecast': serializer.data
        })
