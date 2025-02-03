from rest_framework import serializers
from file_manager.models import AssignorS3File
from assignor.models import Assignor
from utils.enums.document_types import AssignorDocumentType


class AssignorS3FileSerializer(serializers.ModelSerializer):
    file_name = serializers.CharField(required=False, allow_blank=False)
    file_url = serializers.URLField(required=False, allow_blank=False)

    assignor = serializers.PrimaryKeyRelatedField(
        queryset=Assignor.objects.all(), required=False, allow_null=True)
    type = serializers.ChoiceField(
        required=True, choices=AssignorDocumentType.choices())

    class Meta:
        model = AssignorS3File
        fields = ['id', 'file_name', 'file_url',
                  'type', 'category', 'status', 'assignor', 'file_name', 'file_url']

        read_only_fields = ['created_at', 'updated_at', 'is_deleted']

    def validate(self, attrs):
        # If `file_name` is present and it's an empty string, raise validation error
        file_name = attrs.get('file_name', None)
        if file_name == "":
            raise serializers.ValidationError(
                {"file_name": "File name cannot be an empty string."})

        # Check if `file_url` is empty
        file_url = attrs.get('file_url', None)
        if file_url == "":
            raise serializers.ValidationError(
                {"file_url": "File URL cannot be an empty string."})

        return attrs


class AssignorS3FileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssignorS3File

        # Allow only 'type' and 'status' to be updated
        fields = ['type', 'category', 'status', 'assignor']
