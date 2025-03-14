from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import pandas as pd
from inquiries.services.logistic_regression_service import LogisticRegressionService, ModelParameters
from inquiries.services.investmoney_risk_analysis_script import main
from inquiries.services.advanced_inquiry_service import AdancedInquiryService

class RiskAnalysisView(APIView):
    def post(self, request):
        #try:
            #best_params, internal_preds = main()
            advanced_inquiry_service = AdancedInquiryService()

            df = advanced_inquiry_service.model_to_dataframe()
            print(df)

"""             return Response(
                {'best_params': best_params,
                 'internal_preds': internal_preds},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
            """
