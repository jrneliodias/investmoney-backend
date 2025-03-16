from rest_framework import serializers
from inquiries.models.analysis_risk import AnalysisRisk


class InquiriesSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisRisk
        fields = '__all__'


class AnalysisRiskModelToDFSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisRisk
        exclude = ['created_at', 'updated_at', 'id']
