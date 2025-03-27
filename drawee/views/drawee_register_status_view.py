from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drawee.schemas import drawee_register_status_schema
from drawee.services.drawee_register_status_service import DraweeRegisterStatusService

class DraweeRegisterStatusView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    """
    Endpoint that retrieves the registration status for a user based on their CPF.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.drawee_register_status_service = DraweeRegisterStatusService()

    @swagger_auto_schema(**drawee_register_status_schema)
    def get(self, request, user_cpf):
      try:
         response_data = self.drawee_register_status_service.get_registration_status(user_cpf)
         return Response(response_data, status=status.HTTP_200_OK)
      except Exception as e:
         return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
