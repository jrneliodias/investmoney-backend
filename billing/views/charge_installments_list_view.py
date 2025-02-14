from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee

from utils.pagination import CustomPagination
from django_filters.rest_framework import DjangoFilterBackend
from billing.models import CobexpressCharge
from billing.serializers.cobexpress_list_serializer import CobexpressChargeListSerializer
from billing.filters.drawee_installment_charge_filter import DraweeInstallmentChargeFilter


class DraweeInstallmentChargeListView(generics.ListAPIView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor | IsDrawee)

    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = DraweeInstallmentChargeFilter
    ordering_fields = ['created_at', 'updated_at']
    ordering = '-updated_at'

    serializer_class = CobexpressChargeListSerializer

    def get_queryset(self):
        queryset = CobexpressCharge.objects.none()
        user = self.request.user

        if user.groups.filter(name='admin').exists() or user.is_superuser:
            queryset = CobexpressCharge.objects.filter(is_deleted=False)
        if user.groups.filter(name='assignor').exists():
            queryset = CobexpressCharge.objects.filter(
                assignor__user=user, is_deleted=False).distinct()

        if user.groups.filter(name='drawee').exists():
            queryset = CobexpressCharge.objects.filter(
                drawee__user=user, is_deleted=False).distinct()
        ordering = self.request.query_params.get('order', self.ordering)
        return queryset.order_by(ordering)

    def list(self, request, *args, **kwargs):
        try:
            return super().list(request, *args, **kwargs)
        except Exception as e:
            return Response(
                {'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
