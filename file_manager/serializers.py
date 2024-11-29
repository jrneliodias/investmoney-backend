from rest_framework import serializers
from file_manager.models import S3File
from drawee.models import Drawee


class S3FileSerializer(serializers.ModelSerializer):
    drawee = serializers.PrimaryKeyRelatedField(
        queryset=Drawee.objects.all(), required=False, allow_null=True)

    class Meta:
        model = S3File
        fields = ['id', 'file_name', 'file_url',
                  'uploaded_at', 'type', 'status', 'drawee']
        read_only_fields = ['file_name', 'file_url', 'uploaded_at']
