import pandas as pd
# Ajuste o import para o seu app
from inquiries.models.analysis_risk import AnalysisRisk
from inquiries.serializers.analysis_risk_serializer import AnalysisRiskModelToDFSerializer


class AdvancedInquiryService:
    def model_to_dataframe(self):
        # Buscar todos os objetos do modelo AnalysisRisk
        queryset = AnalysisRisk.objects.all()
        # Converter o QuerySet em uma lista de dicionários
        serializer = AnalysisRiskModelToDFSerializer(queryset, many=True)

        data = serializer.data
        # Criar o DataFrame a partir da lista de dicionários
        df = pd.DataFrame(data)
        return df
