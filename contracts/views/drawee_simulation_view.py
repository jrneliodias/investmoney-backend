from rest_framework import generics, permissions, status
from rest_framework.response import Response
from contracts.serializers.drawee_simulation_serializer import DraweeSimulationSerializer
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from contracts.models import DraweeSimulation
from rest_framework.exceptions import NotFound
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema


class DraweeSimulationView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated, (IsAdmin | IsAssignor | IsDrawee)
    )
    serializer_class = DraweeSimulationSerializer
    queryset = DraweeSimulation.objects.filter(
        is_deleted=False).order_by('-updated_at')

    def post(self, request):
        serializer = DraweeSimulationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class DraweeSimulationDetailView(generics.ListAPIView):
    permission_classes = (
        permissions.IsAuthenticated, (IsAdmin | IsAssignor | IsDrawee)
    )
    queryset = DraweeSimulation.objects.all()
    serializer_class = DraweeSimulationSerializer
    lookup_field = 'drawee_id'

    def get_queryset(self):
        drawee_id = self.kwargs.get('drawee_id')
        queryset = DraweeSimulation.objects.filter(drawee_id=drawee_id)
        if not queryset.exists():
            raise NotFound(detail="No simulations found for this drawee_id")
        return queryset

    @swagger_auto_schema(
        operation_description="Get drawee simulation details",
        responses={
            200: "Success",
            404: "Not found"
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class DraweeSimulationDestroyView(APIView):
    permission_classes = (permissions.IsAuthenticated,
                          IsAdmin | IsDrawee)

    def get_object(self, id):
        try:
            return DraweeSimulation.objects.get(id=id, is_deleted=False)
        except DraweeSimulation.DoesNotExist:
            raise NotFound(detail="Drawee simulation not found.")

    def delete(self, request, id):
        drawee_simulation = self.get_object(id)
        drawee_simulation.is_deleted = True
        drawee_simulation.save()
        return Response(
            {"detail": "Drawee simulation marked as deleted."},
            status=status.HTTP_204_NO_CONTENT,
        )
