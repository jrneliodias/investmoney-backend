from rest_framework import serializers
from inquiries.models.risk_analysis_config import RiskAnalysisConfig


class RiskAnalysisConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiskAnalysisConfig
        fields = '__all__'
