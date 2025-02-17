from rest_framework import serializers
from geolocalization.models import Geolocalization

class GeolocalizationSerializer(serializers.ModelSerializer):
    assignor = serializers.PrimaryKeyRelatedField(queryset=Geolocalization.objects.all())
    latitude = serializers.CharField(max_length=200)
    longitude = serializers.CharField(max_length=200)

    class Meta:
        model = Geolocalization
        fields = ['id', 'assignor', 'latitude', 'longitude']
        read_only_fields = ['created_at', 'updated_at', 'is_deleted']