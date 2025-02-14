from rest_framework import generics
from billing.filters.drawee_installment_charge_filter import DraweeInstallmentChargeFilter
from billing.serializers.cobexpress_list_serializer import CobexpressChargeListSerializer
from rest_framework.response import Response
from rest_framework import status
from authentication.permissions import IsAdmin, IsDrawee, IsAssignor
from rest_framework import generics, permissions
from utils.pagination import CustomPagination
from billing.models import CobexpressCharge
from billing.serializers.cobexpress_list_serializer import CobexpressChargeListSerializer
from assignor.models import Assignor
from drawee.models import Drawee
from rest_framework.views import APIView
from rest_framework.exceptions import NotFound
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend


class CobexpressChargeDraweeDetailByIdView(generics.RetrieveAPIView):
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsAssignor | IsDrawee)
    pagination_class = CustomPagination
    queryset = CobexpressCharge.objects.filter(is_deleted=False)
    serializer_class = CobexpressChargeListSerializer
    lookup_field = 'id'

    def get_queryset(self):
        queryset = CobexpressCharge.objects.filter(is_deleted=False)

        try:
            if self.request.user.groups.filter(name='assignor').exists():
                assignor = Assignor.objects.get(user=self.request.user)
                queryset = queryset.filter(assignor_id=assignor.id)
            if self.request.user.groups.filter(name='drawee').exists():
                drawee = Drawee.objects.get(user=self.request.user)
                queryset = queryset.filter(drawee_id=drawee.id)
        except Assignor.DoesNotExist:
            raise NotFound("Assignor não encontrado.")
        except Drawee.DoesNotExist:
            raise NotFound("Drawee não encontrado.")

        return queryset

    def get(self, request, *args, **kwargs):
        try:
            obj = get_object_or_404(self.get_queryset(), id=kwargs.get("id"))
            return Response(self.get_serializer(obj).data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CobexpressChargeDetailByDraweeView(generics.ListAPIView):
    serializer_class = CobexpressChargeListSerializer
    permission_classes = [permissions.IsAuthenticated,
                          IsAdmin | IsAssignor | IsDrawee]
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = DraweeInstallmentChargeFilter
    ordering_fields = ['sequencial', 'created_at',
                       'data_vencimento', 'valor_documento']
    ordering = 'sequencial'

    def get_queryset(self):
        drawee_id = self.kwargs.get('drawee_id')
        queryset = CobexpressCharge.objects.filter(
            is_deleted=False,
            drawee_id=drawee_id
        ).select_related('assignor', 'drawee', 'contract')

        user = self.request.user

        try:
            if user.groups.filter(name='assignor').exists():
                assignor = getattr(user, 'assignor', None)
                if not assignor:
                    return CobexpressCharge.objects.none()
                queryset = queryset.filter(assignor_id=assignor.id)

            elif user.groups.filter(name='drawee').exists():
                drawee = getattr(user, 'drawee', None)
                if not drawee:
                    return CobexpressCharge.objects.none()
                queryset = queryset.filter(drawee_id=drawee.id)

            return queryset.order_by(self.request.query_params.get('ordering', self.ordering))

        except Exception as e:
            return CobexpressCharge.objects.none()

    def list(self, request, *args, **kwargs):
        try:
            return super().list(request, *args, **kwargs)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CobexpressChargeDetailByContractView(generics.ListAPIView):
    serializer_class = CobexpressChargeListSerializer
    permission_classes = [permissions.IsAuthenticated,
                          IsAdmin | IsAssignor | IsDrawee]
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = DraweeInstallmentChargeFilter
    ordering_fields = ['sequencial', 'created_at',
                       'data_vencimento', 'valor_documento']
    ordering = 'sequencial'

    def get_queryset(self):
        contract_id = self.kwargs.get('contract_id')
        queryset = CobexpressCharge.objects.filter(
            is_deleted=False,
            contract_id=contract_id
        ).select_related('assignor', 'drawee', 'contract')

        user = self.request.user

        try:
            if user.groups.filter(name='assignor').exists():
                queryset = queryset.filter(assignor=user.assignor_profile)

            elif user.groups.filter(name='drawee').exists():
                drawee = getattr(user, 'drawee', None)
                if not drawee:
                    return CobexpressCharge.objects.none()
                queryset = queryset.filter(drawee_id=drawee.id)

            return queryset.order_by(self.request.query_params.get('ordering', self.ordering))

        except Exception as e:
            return CobexpressCharge.objects.none()

    def list(self, request, *args, **kwargs):
        try:
            return super().list(request, *args, **kwargs)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
