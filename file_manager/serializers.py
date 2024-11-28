from rest_framework import serializers
from file_manager.models import S3File


class S3FileSerializer(serializers.ModelSerializer):
    class Meta:
        model = S3File
        fields = ['id', 'file_name', 'file_url', 'uploaded_at']
        read_only_fields = ['file_name', 'file_url', 'uploaded_at']
