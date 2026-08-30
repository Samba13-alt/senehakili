from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .models import PlantDiagnosis, ChatMessage
from .serializers import (
    PlantDiagnosisSerializer,
    DiagnoseRequestSerializer,
    ChatMessageSerializer,
    ChatPromptRequestSerializer
)
from .predictor import predict_disease
from .assistant_engine import HakiliAssistantEngine
from alerts.engine import SmartAlertEngine


class DiagnoseView(APIView):
    """
    POST /api/ai/diagnose/
    Submits a plant leaf photo + crop type and performs Computer Vision AI analysis.
    Returns disease classification, confidence score, infected area %, and treatment guidelines.
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    serializer_class = DiagnoseRequestSerializer

    @extend_schema(summary="Diagnostic IA de santé foliaire par photo")
    def post(self, request):
        serializer = DiagnoseRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        crop_type = serializer.validated_data['crop_type']
        image = serializer.validated_data.get('image')

        # Run the vision prediction engine
        result = predict_disease(crop_type, image=image)

        # Persist diagnosis in database
        diagnosis = PlantDiagnosis.objects.create(
            user=request.user,
            crop_type=crop_type,
            image=image,
            detected_disease=result['detected_disease'],
            scientific_name=result.get('scientific_name', ''),
            confidence_score=result['confidence_score'],
            affected_area_pct=result['affected_area_pct'],
            severity_level=result['severity_level'],
            symptoms=result['symptoms'],
            treatment_recommendation=result['treatment_recommendation'],
        )

        # Trigger Smart Alert Engine if severity is high
        if result['severity_level'] in ['MODÉRÉ', 'SÉVÈRE', 'CRITICAL']:
            SmartAlertEngine.create_disease_alert(
                user=request.user,
                crop_type=crop_type,
                disease_name=result['detected_disease'],
                severity=result['severity_level'],
                affected_area_pct=result['affected_area_pct'],
            )

        return Response({
            **result,
            'diagnosis_id': diagnosis.id,
            'saved_at': diagnosis.created_at,
        }, status=status.HTTP_200_OK)


class DiagnosisHistoryView(generics.ListAPIView):
    """
    GET /api/ai/history/
    Returns the authenticated user's past plant diagnoses.
    """
    serializer_class = PlantDiagnosisSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PlantDiagnosis.objects.filter(user=self.request.user)


class HakiliChatView(APIView):
    """
    POST /api/ai/chat/
    Interactive contextual agronomic chat with Hakili AI (French & Bambara).
    Supports both authenticated and guest/demo users.
    """
    permission_classes = []
    serializer_class = ChatPromptRequestSerializer

    @extend_schema(
        summary="Échanger avec l'Assistant Hakili AI (Français/Bambara)",
        request=ChatPromptRequestSerializer,
        responses={200: ChatMessageSerializer}
    )
    def post(self, request):
        serializer = ChatPromptRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        prompt = serializer.validated_data['prompt']
        language = serializer.validated_data['language']
        user = request.user if request.user.is_authenticated else None

        # 1. Generate grounded response with IoT & Alert context
        ai_response_text, context_used = HakiliAssistantEngine.generate_response(
            user=user,
            prompt=prompt,
            language=language
        )

        # 2. Persist message history if user is logged in
        if user:
            ChatMessage.objects.create(
                user=user,
                sender=ChatMessage.Sender.USER,
                message=prompt,
                language=language,
            )
            ai_msg = ChatMessage.objects.create(
                user=user,
                sender=ChatMessage.Sender.ASSISTANT,
                message=ai_response_text,
                language=language,
                context_used=context_used,
            )
            return Response(ChatMessageSerializer(ai_msg).data, status=status.HTTP_200_OK)

        # Guest response payload
        return Response({
            'id': 0,
            'sender': 'assistant',
            'message': ai_response_text,
            'language': language,
            'context_used': context_used,
            'created_at': timezone.now()
        }, status=status.HTTP_200_OK)


class HakiliChatHistoryView(generics.ListAPIView):
    """
    GET /api/ai/chat/history/
    Returns past chat conversation messages.
    """
    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ChatMessage.objects.filter(user=self.request.user)


class HakiliChatClearView(APIView):
    """
    POST /api/ai/chat/clear/
    Clears user's chat history.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(summary="Effacer l'historique de chat Hakili AI")
    def post(self, request):
        count, _ = ChatMessage.objects.filter(user=request.user).delete()
        return Response({'status': f'{count} messages effacés.'}, status=status.HTTP_200_OK)
