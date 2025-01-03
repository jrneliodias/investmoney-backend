from rest_framework import generics, permissions
from drawee.models import Enterprise
from drawee.serializers import EnterpriseSerializer
from utils.pagination import CustomPagination
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee


class DraweeEnterpriseView(generics.ListAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )
    pagination_class = CustomPagination
    queryset = Enterprise.objects.all()

    serializer_class = EnterpriseSerializer
