from rest_framework import serializers
from inquiries.models import AnalysisRisk
from drawee.validations import validate_cpf


class RiskAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisRisk
        fields = '__all__'

    def validate_cpf(self, value):
        return validate_cpf(value)


class AnalysisRiskModelToDFSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisRisk
        exclude = ['created_at', 'updated_at', 'id']
