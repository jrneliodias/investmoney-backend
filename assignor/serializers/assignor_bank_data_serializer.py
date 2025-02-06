from rest_framework import serializers
from assignor.models import AssignorBankData

class AssignorBankDataSerializer(serializers.ModelSerializer):
  class Meta:
    model = AssignorBankData
    fields = ['id', 'assignor', 'bank_name', 'agency_number', 'account_number']
    read_only_fields = ['created_at', 'updated_at', 'deleted_at']