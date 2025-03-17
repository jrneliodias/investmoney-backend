from inquiries.services.inquiries_service import BigDataCorpInquiriesService
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from inquiries.serializers.inquiries_serializer import InquiriesSerializer
from inquiries.models.inquiries import Inquiries
from utils.enums.inquiries_desc import HashMapFields
from django.utils.dateparse import parse_datetime
from django.utils import timezone
from rest_framework import permissions, generics
from authentication.permissions import IsAdmin
from utils.pagination import CustomPagination
from rest_framework.exceptions import NotFound


class InquiriesConsultationAPIView(APIView):

    permission_classes = (permissions.IsAuthenticated, IsAdmin)

    def get(self, request, cpf):
        try:
            service = BigDataCorpInquiriesService()
            results = service.inquery_negative_history(cpf)
            if "erro" in results:
                return Response({"erro": results["erro"]}, status=status.HTTP_400_BAD_REQUEST)

            dados_result = results.get('Result', [])[
                0] if results.get('Result') else {}

            data_quod = dados_result.get('QUODCreditRiskPerson', {})

            transaction_id = data_quod.get('TransactionID', '')

            if not transaction_id:
                return Response({"detail": "O serviço não achou resultados para esse CPF"}, status=status.HTTP_400_BAD_REQUEST)

            last_negative_appointment_date = data_quod.get(
                'LastNegativeAppointmentDate', '0001-01-01T00:00:00')

            if last_negative_appointment_date == '0001-01-01T00:00:00':
                last_negative_appointment_date = None
            else:
                last_negative_appointment_date = parse_datetime(
                    last_negative_appointment_date)
                if last_negative_appointment_date is not None:
                    last_negative_appointment_date = timezone.make_aware(
                        last_negative_appointment_date, timezone.get_current_timezone())

            result_data = Inquiries.objects.create(
                match_keys=dados_result.get('MatchKeys', ''),
                transaction_id=data_quod.get('TransactionID', ''),
                has_min_register=data_quod.get('HasMinRegister', False),
                has_negative_indicator=data_quod.get(
                    'HasNegativeIndicator', False),
                has_inquiry_indicator=data_quod.get(
                    'HasInquiryIndicator', False),
                total_indebtedness_value=data_quod.get(
                    'TotalIndebtednessValue', 0),
                total_active_negative_appointments=data_quod.get(
                    'TotalActiveNegativeAppointments', 0),
                total_inactive_negative_appointments=data_quod.get(
                    'TotalInactiveNegativeAppointments', 0),
                total_lawsuits_appointments=data_quod.get(
                    'TotalLawsuitsAppointments', 0),
                last_negative_appointment_date=last_negative_appointment_date,
                total_registered_protests=data_quod.get(
                    'TotalRegisteredProtests', 0),
                total_inquiries_last_30_days=data_quod.get(
                    'TotalInquiriesLast30Days', 0),
                total_inquiries_last_60_days=data_quod.get(
                    'TotalInquiriesLast60Days', 0),
                total_inquiries_last_90_days=data_quod.get(
                    'TotalInquiriesLast90Days', 0),
                total_inquiries_more_90_days=data_quod.get(
                    'TotalInquiriesMore90Days', 0),
                total_inquiries_by_segment=data_quod.get(
                    'TotalInquiriesBySegment', {}),
                status=results.get('Status', {}),
                evidences=results.get('Evidences', {}),
                query_id=results.get('QueryId', ''),
                elapsed_milliseconds=results.get('ElapsedMilliseconds', 0),
                query_date=results.get('QueryDate', ''),
            )
            response_data = self.get_inquiries_response(result_data)
            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def get_inquiries_response(self, result_data):
        response_data = []
        for field, description_enum in HashMapFields.__members__.items():
            value_field = getattr(result_data, field.lower(), None)
            if value_field is not None:
                response_data.append({
                    field: value_field,
                    "description": description_enum.value
                })
        return response_data


class InquiriesListByCPFAPIView(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated, IsAdmin)
    serializer_class = InquiriesSerializer
    pagination_class = CustomPagination
    lookup_field = 'cpf'

    def get_queryset(self):
        cpf = self.kwargs.get('cpf')
        queryset = Inquiries.objects.filter(match_keys__contains=f"{{{cpf}}}")

        return queryset

    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
