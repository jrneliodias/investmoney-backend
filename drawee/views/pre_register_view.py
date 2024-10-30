from rest_framework import generics, permissions, status
from rest_framework.response import Response
from drawee.models import PreRegister
from drawee.serializers.pre_register_serializer import PreRegisterDetailsSerializer, PreRegisterWriteSerializer
from drawee.permissions import DraweePermission
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.db.models import Count
from utils.pagination import CustomPagination
from utils.inspector import LimitOffsetPaginatorInspectorClass
from django_filters.rest_framework import DjangoFilterBackend
from drawee.filters.pre_register_filter import PreRegisterFilter


class PreRegisterView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        DraweePermission
    )
    queryset = PreRegister.objects.all()

    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = PreRegisterFilter

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return PreRegisterDetailsSerializer

        return PreRegisterWriteSerializer

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PreRegisterUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        DraweePermission
    )
    queryset = PreRegister.objects.all()

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return PreRegisterDetailsSerializer

        return PreRegisterWriteSerializer

    lookup_field = 'id'


class PreRegisterStatusSummaryView(APIView):
    """
    API view to return the status summary of pre-register.
    """
    @swagger_auto_schema(
        responses={200: openapi.Response(
            description="The status summary of pre-register.",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'pending': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'registred': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'rejected': openapi.Schema(type=openapi.TYPE_INTEGER),
                }
            ),
            examples={
                'application/json': {
                    'pending': 1,
                    'registred': 1,
                    'rejected': 1,
                    'total': 3
                }
            }
        )}
    )
    def get(self, request, *args, **kwargs):

        all_statuses = ['pending', 'registred', 'rejected']

        pre_register_count = PreRegister.objects.count()

        pre_register_summary = PreRegister.objects.values(
            'status').annotate(count=Count('status'))

        status_summary = {status: 0 for status in all_statuses}

        for item in pre_register_summary:
            status_summary[item['status']] = item['count']

        status_summary['total'] = pre_register_count

        return Response(status_summary, status=status.HTTP_200_OK)
