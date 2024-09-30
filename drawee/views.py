from rest_framework import generics, permissions
from .models import Person
from .serializers import PersonSerializer
from .permissions import DraweePermission


class DraweeCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        DraweePermission
    )
    queryset = Person.objects.all()
    serializer_class = PersonSerializer


class DraweeUpdateView(generics.RetrieveUpdateAPIView):
    queryset = Person.objects.all()
    serializer_class = PersonSerializer
    lookup_field = 'id'
