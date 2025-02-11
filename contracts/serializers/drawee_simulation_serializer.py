from rest_framework import serializers
from contracts.models.drawee_simulation import DraweeSimulation

class DraweeSimulationSerializer(serializers.ModelSerializer):
  class Meta:
    model = DraweeSimulation
    fields = ['id', 'drawee', 'original_amount', 'total_installment_amount', 'downpayment', 'installment_number', 'installment_value', 'due_day']
    read_only_fields = ['created_at', 'updated_at', 'is_deleted']