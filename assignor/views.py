from django.shortcuts import render
from rest_framework import generics, permissions, status, serializers
from .permissions import AssignorPermission
from .models import Assignor
from .serializers import AssignorSerializer
# Create your views here.


class AssignorCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        AssignorPermission
    )
    queryset = Assignor.objects.all()
    serializer_class = AssignorSerializer


class AssignorUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        AssignorPermission
    )
    queryset = Assignor.objects.all()
    serializer_class = AssignorSerializer
    lookup_field = 'id'
