from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from authentication.permissions import IsAdmin
from inquiries.serializers.file_upload_serializer import ExcelFileUploadSerializer
from inquiries.services.excel_import_service import ExcelImportService


class ExcelAnalysisRiskUploadView(APIView):
    """
    API para upload de arquivos Excel e importação de dados para a tabela AnalysisRisk
    """
    permission_classes = [permissions.IsAuthenticated,  IsAdmin]

    @swagger_auto_schema(
        operation_description="Upload Excel file with risk analysis data",
        request_body=ExcelFileUploadSerializer,
        responses={
            200: openapi.Response(
                description="Import successful",
                examples={
                    "application/json": {
                        "success": True,
                        "records_created": 10,
                        "records_updated": 5,
                        "total_processed": 15,
                        "errors": []
                    }
                }
            ),
            400: "Bad request or invalid file",
            500: "Internal server error"
        }
    )
    def post(self, request):

        try:
            serializer = ExcelFileUploadSerializer(data=request.data)

            if not serializer.is_valid():
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            file = serializer.validated_data['file']
            result = ExcelImportService.import_analysis_risk_data(file)

            if not result['success']:
                return Response(
                    {
                        'error': result['message']
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            return Response(result, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
