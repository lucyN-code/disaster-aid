from rest_framework import serializers
from .models import Resource

class ResourceSerializer(serializers.ModelSerializer):
    added_by = serializers.ReadOnlyField(source='added_by.username')

    class Meta:
        model = Resource
        fields = ['id', 'name', 'description', 'resource_type', 'location', 'added_by', 'created_at']
