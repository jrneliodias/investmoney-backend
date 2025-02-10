from rest_framework import serializers
from drawee.models import Drawee
from contracts.models.drawee_selfie_contract import DraweeSelfieContract

class DraweeSelfieContractSerializer(serializers.ModelSerializer):
    file_name = serializers.CharField(required=False, allow_blank=False)
    file_url = serializers.URLField(required=False, allow_blank=False)
    drawee = serializers.PrimaryKeyRelatedField(
        queryset=Drawee.objects.all(), required=False, allow_null=True)
    type = serializers.CharField(required=True)
    status = serializers.CharField(required=False, allow_blank=True)
    class Meta:
        model = DraweeSelfieContract
        fields = ['id', 'drawee', 'type','file_name', 'file_url', 'status']
        read_only_fields = ['created_at', 'updated_at', 'is_deleted']
  