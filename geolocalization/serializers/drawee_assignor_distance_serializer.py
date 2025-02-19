from rest_framework import serializers
from geolocalization.models import DraweeAssignorDistance

class DraweeAssignorDistanceSerializer(serializers.ModelSerializer):
    pre_register = serializers.PrimaryKeyRelatedField(queryset=DraweeAssignorDistance.objects.all())
    assignor = serializers.PrimaryKeyRelatedField(queryset=DraweeAssignorDistance.objects.all())
    assignor_latitude = serializers.CharField(max_length=200)
    assignor_longitude = serializers.CharField(max_length=200)
    drawee_latitude = serializers.CharField(max_length=200)
    drawee_longitude = serializers.CharField(max_length=200)
    distance = serializers.FloatField()

    class Meta:
        model = DraweeAssignorDistance
        fields = ['id', 'pre_register', 'assignor', 'assignor_latitude', 'assignor_longitude', 'drawee_latitude', 'drawee_longitude', 'distance']
        read_only_fields = ['created_at', 'updated_at', 'is_deleted']