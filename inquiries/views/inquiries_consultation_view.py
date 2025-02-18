from inquiries.services.inquiries_service import InquiriesService
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from inquiries.serializers.inquiries_serializer import ConsultaDetalheNegativoSerializer

class ConsultaDetalheNegativoAPIView(APIView):

    def get(self, request, cpf):
        service = InquiriesService()
        results = service.consultar_detalhe_negativo(cpf)
        if "erro" in results:
            return Response({"erro": results["erro"]}, status=status.HTTP_400_BAD_REQUEST)
        
        dados_result = results.get('Result', [])[0] if results.get('Result') else {}

        dados_quod = dados_result.get('QUODCreditRiskPerson', {})
        
        print(results)
        
        result_data = {
            "match_keys": dados_result.get('MatchKeys', ''),
            "transaction_id": dados_quod.get('TransactionID', ''),
            "has_min_register": dados_quod.get('HasMinRegister', False),
            "has_negative_indicator": dados_quod.get('HasNegativeIndicator', False),
            "has_inquiry_indicator": dados_quod.get('HasInquiryIndicator', False),
            "total_indebtedness_value": dados_quod.get('TotalIndebtednessValue', 0),
            "total_active_negative_appointments": dados_quod.get('TotalActiveNegativeAppointments', 0),
            "total_inactive_negative_appointments": dados_quod.get('TotalInactiveNegativeAppointments', 0),
            "total_lawsuits_appointments": dados_quod.get('TotalLawsuitsAppointments', 0),
            "last_negative_appointment_date": dados_quod.get('LastNegativeAppointmentDate', None),
            "total_registered_protests": dados_quod.get('TotalRegisteredProtests', 0),
            "total_inquiries_last_30_days": dados_quod.get('TotalInquiriesLast30Days', 0),
            "total_inquiries_last_60_days": dados_quod.get('TotalInquiriesLast60Days', 0),
            "total_inquiries_last_90_days": dados_quod.get('TotalInquiriesLast90Days', 0),
            "total_inquiries_more_90_days": dados_quod.get('TotalInquiriesMore90Days', 0),
            "total_inquiries_by_segment": dados_quod.get('TotalInquiriesBySegment', {}),
            "status": results.get('Status', {}),
            "evidences": results.get('Evidences', {}),
            "query_id": results.get('QueryId', ''),
            "elapsed_milliseconds": results.get('ElapsedMilliseconds', 0),
            "query_date": results.get('QueryDate', ''),
        }

        serializer = ConsultaDetalheNegativoSerializer(data=result_data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

