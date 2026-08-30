from rest_framework import views, permissions, exceptions, status
from rest_framework.response import Response
from farms.models import Field
from .engine import IrrigationRecommendationEngine

class IrrigationRecommendationView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        field_id = request.query_params.get('field_id')
        moisture_str = request.query_params.get('moisture')
        
        if not field_id:
            first_field = Field.objects.filter(farm__owner=request.user).first()
            if not first_field:
                return Response({"detail": "Aucune parcelle trouvée. Créez d'abord une parcelle."}, status=status.HTTP_404_NOT_FOUND)
            field = first_field
        else:
            try:
                field = Field.objects.get(id=field_id, farm__owner=request.user)
            except Field.DoesNotExist:
                raise exceptions.PermissionDenied("Parcelle non trouvée ou accès refusé.")

        manual_moisture = float(moisture_str) if moisture_str is not None else None
        res = IrrigationRecommendationEngine.calculate_recommendation(field, manual_moisture)
        return Response(res)
