from rest_framework import serializers
from assignor.models import AssignorBankData

class AssignorBankDataSerializer(serializers.ModelSerializer):
  class Meta:
    model = AssignorBankData
    fields = ['assignor', 'bank_name', 'agency_number', 'account']
    read_only_fields = ['id', 'created_at', 'updated_at', 'deleted_at']