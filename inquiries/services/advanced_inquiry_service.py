import pandas as pd
from inquiries.models.analysis_risk import AnalysisRisk  # Ajuste o import para o seu app

class AdancedInquiryService:
    def model_to_dataframe(self):
        # Buscar todos os objetos do modelo AnalysisRisk
        queryset = AnalysisRisk.objects.all()
        # Converter o QuerySet em uma lista de dicionários
        data = list(queryset.values())
        # Criar o DataFrame a partir da lista de dicionários
        df = pd.DataFrame(data)
        return df