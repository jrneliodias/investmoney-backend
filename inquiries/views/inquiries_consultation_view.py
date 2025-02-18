from inquiries.services.inquiries_service import InquiriesService
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class ConsultaDetalheNegativoAPIView(APIView):

    def get(self, request, cpf):
        service = InquiriesService()
        print(cpf)
        resultado = service.consultar_detalhe_negativo(cpf)
        if "erro" in resultado:
            return Response({"erro": resultado["erro"]}, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(resultado, status=status.HTTP_200_OK)

