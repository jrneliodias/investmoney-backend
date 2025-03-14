from rest_framework import generics, permissions
from assignor.models import Assignor
from contracts.models import DraweeContract
from drawee.models import Drawee
from contracts.serializers.drawee_contract_serializer import DraweeContractSerializer
from authentication.permissions import IsAdmin, IsDrawee, IsAssignor
from rest_framework.exceptions import NotFound
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from utils.pagination import CustomPagination
from django_filters.rest_framework import DjangoFilterBackend
from contracts.filters.drawee_contracts_filter import DraweeContractFilter
from contracts.serializers.drawee_contract_serializer import DraweeContractDetailSerializer
from drf_yasg.utils import swagger_auto_schema


class DraweeContractListCreateView(generics.ListCreateAPIView):
    queryset = DraweeContract.objects.filter(is_deleted=False)
    pagination_class = CustomPagination
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsAssignor | IsDrawee)
    filter_backends = [DjangoFilterBackend]
    filterset_class = DraweeContractFilter

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return DraweeContractSerializer
        return DraweeContractDetailSerializer

    def get_queryset(self):
        queryset = DraweeContract.objects.filter(is_deleted=False)
        try:
            if self.request.user.groups.filter(name='assignor').exists():
                assignor = Assignor.objects.get(user=self.request.user)
                queryset = queryset.filter(assignor_id=assignor.id)
            if self.request.user.groups.filter(name='drawee').exists():
                drawee = Drawee.objects.get(user=self.request.user)
                queryset = queryset.filter(drawee_id=drawee.id)
        except Assignor.DoesNotExist:
            return Response(
                {"error": "Assignor não encontrado."},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Drawee.DoesNotExist:
            return Response(
                {"error": "Drawee não encontrado."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return queryset

    def perform_create(self, serializer):
        drawee_id = self.request.data.get('drawee')

        assignor_id = self.request.data.get('assignor')

        if not assignor_id:
            try:
                drawee = Drawee.objects.get(id=drawee_id)
                assignor_id = drawee.assignor_id
            except Drawee.DoesNotExist:
                return Response(
                    {"error": "Drawee não encontrado."},
                    status=status.HTTP_400_BAD_REQUEST
                )
        serializer.save(assignor_id=assignor_id)\


    @swagger_auto_schema(
        operation_description="Retrieve contract by drawee ID",
        responses={
            200: "Success",
            404: "Not found"
        }
    )
    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class DraweeContractRetrieveByContractIdView(generics.RetrieveAPIView):
    queryset = DraweeContract.objects.filter(is_deleted=False)
    serializer_class = DraweeContractDetailSerializer
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsAssignor | IsDrawee)
    pagination_class = CustomPagination
    lookup_field = 'id'

    def get_queryset(self):
        queryset = DraweeContract.objects.filter(is_deleted=False)
        try:
            if self.request.user.groups.filter(name='assignor').exists():
                assignor = Assignor.objects.get(user=self.request.user)
                queryset = queryset.filter(assignor_id=assignor.id)
            if self.request.user.groups.filter(name='drawee').exists():
                drawee = Drawee.objects.get(user=self.request.user)
                queryset = queryset.filter(drawee_id=drawee.id)
        except Assignor.DoesNotExist:
            return Response(
                {"error": "Assignor não encontrado."},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Drawee.DoesNotExist:
            return Response(
                {"error": "Drawee não encontrado."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return queryset

    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class DraweeContractRetrieveByDraweeIdView(generics.ListAPIView):
    queryset = DraweeContract.objects.filter(is_deleted=False)
    serializer_class = DraweeContractDetailSerializer
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsAssignor | IsDrawee)
    pagination_class = CustomPagination
    lookup_field = 'drawee_id'

    def get_queryset(self):
        drawee_id = self.kwargs.get('drawee_id')
        queryset = DraweeContract.objects.filter(
            drawee_id=drawee_id, is_deleted=False)

        if not queryset.exists():
            raise NotFound(detail="No simulations found for this drawee_id")
        return queryset

    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class DraweeContractDestroyView(APIView):
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get_object(self, id):
        try:
            return DraweeContract.objects.get(id=id, is_deleted=False)
        except DraweeContract.DoesNotExist:
            raise NotFound(detail="Drawee contract not found.")

    def delete(self, request, id):
        try:
            drawee_contract = self.get_object(id)
            drawee_contract.is_deleted = True
            drawee_contract.save()

            return Response(
                {"detail": "Drawee contract marked as deleted."},
                status=status.HTTP_204_NO_CONTENT,
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class DraweeContractUpdateView(APIView):
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get_object(self, id):
        try:
            return DraweeContract.objects.get(id=id, is_deleted=False)
        except DraweeContract.DoesNotExist:
            raise NotFound(detail="Drawee contract not found.")

    def patch(self, request, id):
        try:
            drawee_contract = self.get_object(id)
            serializer = DraweeContractSerializer(
                drawee_contract, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
