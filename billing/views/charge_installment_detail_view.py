from rest_framework import generics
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


class CobexpressChargeDetailByDraweeView(APIView):
    permission_classes = [permissions.IsAuthenticated,
                          IsAdmin | IsAssignor | IsDrawee]

    def get(self, request, drawee_id):
        try:
            queryset = CobexpressCharge.objects.filter(
                is_deleted=False, drawee=drawee_id)

            if queryset.count() == 0:
                return Response({"detail": "Drawee not found."}, status=status.HTTP_400_BAD_REQUEST)

            if request.user.groups.filter(name='assignor').exists():
                assignor = Assignor.objects.filter(user=request.user).first()
                if not assignor:
                    return Response({"detail": "Assignor not found."}, status=status.HTTP_400_BAD_REQUEST)
                queryset = queryset.filter(assignor_id=assignor.id)

            if request.user.groups.filter(name='drawee').exists():
                drawee = Drawee.objects.filter(user=request.user).first()
                if not drawee:
                    return Response({"detail": "Drawee not found."}, status=status.HTTP_400_BAD_REQUEST)
                queryset = queryset.filter(drawee_id=drawee.id)

            serializer = CobexpressChargeListSerializer(queryset, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CobexpressChargeDetailByContractView(APIView):
    permission_classes = [permissions.IsAuthenticated,
                          IsAdmin | IsAssignor | IsDrawee]

    def get(self, request, contract_id):
        try:
            queryset = CobexpressCharge.objects.filter(
                is_deleted=False, contract=contract_id)

            if queryset.count() == 0:
                return Response({"detail": "Contract not found."}, status=status.HTTP_400_BAD_REQUEST)

            if request.user.groups.filter(name='assignor').exists():
                assignor = Assignor.objects.filter(user=request.user).first()
                if not assignor:
                    return Response({"detail": "Assignor not found."}, status=status.HTTP_400_BAD_REQUEST)
                queryset = queryset.filter(assignor_id=assignor.id)

            if request.user.groups.filter(name='drawee').exists():
                drawee = Drawee.objects.filter(user=request.user).first()
                if not drawee:
                    return Response({"detail": "Drawee not found."}, status=status.HTTP_400_BAD_REQUEST)
                queryset = queryset.filter(drawee_id=drawee.id)

            serializer = CobexpressChargeListSerializer(queryset, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
