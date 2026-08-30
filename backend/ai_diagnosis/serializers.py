from rest_framework import serializers
from .models import PlantDiagnosis, ChatMessage


class PlantDiagnosisSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlantDiagnosis
        fields = [
            'id', 'crop_type', 'image', 'detected_disease', 'scientific_name',
            'confidence_score', 'affected_area_pct', 'severity_level',
            'symptoms', 'treatment_recommendation', 'created_at',
        ]
        read_only_fields = [
            'id', 'detected_disease', 'scientific_name', 'confidence_score',
            'affected_area_pct', 'severity_level', 'symptoms',
            'treatment_recommendation', 'created_at',
        ]


class DiagnoseRequestSerializer(serializers.Serializer):
    crop_type = serializers.CharField(max_length=50)
    image = serializers.ImageField(required=False, allow_null=True)


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ['id', 'sender', 'message', 'language', 'context_used', 'created_at']
        read_only_fields = ['id', 'sender', 'context_used', 'created_at']


class ChatPromptRequestSerializer(serializers.Serializer):
    prompt = serializers.CharField(max_length=1000)
    language = serializers.ChoiceField(choices=['fr', 'bm'], default='fr')
