from rest_framework import serializers
from .models import Alert, DevicePushToken


class AlertSerializer(serializers.ModelSerializer):
    farm_name = serializers.ReadOnlyField(source='farm.name')

    class Meta:
        model = Alert
        fields = ('id', 'farm', 'farm_name', 'alert_type', 'title', 'message', 'severity', 'is_read', 'created_at')
        read_only_fields = ('id', 'created_at')


class DevicePushTokenSerializer(serializers.ModelSerializer):
    class Meta:
        model = DevicePushToken
        fields = ('id', 'token', 'platform', 'is_active', 'updated_at')
        read_only_fields = ('id', 'is_active', 'updated_at')
