from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import pandas as pd
from inquiries.services.logistic_regression_service import LogisticRegressionService, ModelParameters


class RiskAnalysisView(APIView):
    def post(self, request):
        try:
            # Load and prepare data
            data = pd.read_excel(request.FILES['file'])
            features = [col for col in data.columns if col != 'REPROVADO']

            # Initialize and train model
            model = LogisticRegressionService(
                features=features, target='REPROVADO')
            params = ModelParameters()
            metrics = model.train(data, params)

            # Make predictions
            predictions = model.predict(data)

            return Response({
                'predictions': predictions.to_dict('records'),
                'metrics': {
                    'accuracy': metrics.accuracy,
                    'precision': metrics.precision,
                    'recall': metrics.recall,
                    'f1_score': metrics.f1_score
                }
            })

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
