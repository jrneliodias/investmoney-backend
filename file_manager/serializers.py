from rest_framework import serializers
from file_manager.models import S3File
from drawee.models import Drawee


class S3FileSerializer(serializers.ModelSerializer):
    file_name = serializers.CharField(read_only=True)
    file_url = serializers.URLField(read_only=True)
    drawee = serializers.PrimaryKeyRelatedField(
        queryset=Drawee.objects.all(), required=False, allow_null=True)
    type = serializers.CharField(required=True)

    class Meta:
        model = S3File
        fields = ['id', 'file_name', 'file_url',
                  'uploaded_at', 'type', 'status', 'drawee', 'file_name', 'file_url']
        read_only_fields = ['created_at', 'updated_at', 'is_deleted']
