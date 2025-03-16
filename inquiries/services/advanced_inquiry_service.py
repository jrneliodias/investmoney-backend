import pandas as pd
# Ajuste o import para o seu app
from inquiries.models.analysis_risk import AnalysisRisk
from inquiries.serializers.analysis_risk_serializer import AnalysisRiskModelToDFSerializer


class AdvancedInquiryService:
    @classmethod
    def retrieve_risk_analysis_dataframe(cls):
        """Convert the AnalysisRisk model to a pandas DataFrame"""
        queryset = AnalysisRisk.objects.all()
        serializer = AnalysisRiskModelToDFSerializer(queryset, many=True)

        data = serializer.data
        df = pd.DataFrame(data)
        return df
