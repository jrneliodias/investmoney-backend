from rest_framework import generics, permissions
from .models import Drawee
from .serializers import DraweeSerializer
from .permissions import DraweePermission

class DraweeCreateListView(generics.ListCreateAPIView):
    permission_classes = (
      permissions.IsAuthenticated,
      DraweePermission
    )
    queryset = Drawee.objects.all()
    serializer_class = DraweeSerializer
