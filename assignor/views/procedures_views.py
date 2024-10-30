from rest_framework import generics, permissions
from assignor.permissions import AssignorPermission
from assignor.models import Procedure
from assignor.serializers.procedure_serializer import ProcedureSerializer, ProcedureDetailSerializer
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from utils.inspector import LimitOffsetPaginatorInspectorClass
from django_filters.rest_framework import DjangoFilterBackend
from assignor.filters.procedure_filter import ProcedureFilter


class ProcedureCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        AssignorPermission
    )

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    queryset = Procedure.objects.all()

    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProcedureFilter

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ProcedureDetailSerializer

        return ProcedureSerializer


class ProcedureUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        AssignorPermission
    )

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ProcedureDetailSerializer

        return ProcedureSerializer

    queryset = Procedure.objects.all()
    lookup_field = 'id'
