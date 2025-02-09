from rest_framework import generics, permissions, status
from rest_framework.response import Response
from contracts.serializers.drawee_simulation_serializer import DraweeSimulationSerializer
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from contracts.models import DraweeSimulation


class DraweeSimulationView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated, (IsAdmin | IsAssignor | IsDrawee)
    )
    serializer_class = DraweeSimulationSerializer

    def post(self, request):
        serializer = DraweeSimulationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class DraweeSimulationDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (
        permissions.IsAuthenticated, (IsAdmin | IsAssignor | IsDrawee)
    )
    queryset = DraweeSimulation.objects.all()
    serializer_class = DraweeSimulationSerializer
    lookup_field = 'id'
