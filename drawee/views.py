from rest_framework import generics, permissions,status, serializers  
from .models import Person
from .serializers import PersonSerializer
from .permissions import DraweePermission
from django.db import IntegrityError


class DraweeCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        DraweePermission
    )
    queryset = Person.objects.all()
    serializer_class = PersonSerializer

    def perform_create(self, serializer):
        try:
            serializer.save()
        except IntegrityError as e:
            # Catch the duplicate key IntegrityError
            if 'duplicate key value violates unique constraint' in str(e):
                # Raise a custom response with a meaningful error message
                raise serializers.ValidationError(
                    {'error': 'A person with this identification already exists.'})
            # Handle any other IntegrityError
            raise serializers.ValidationError(
                {'error': 'An integrity error occurred. Please check your data.'})


class DraweeUpdateView(generics.RetrieveUpdateAPIView):
    queryset = Person.objects.all()
    serializer_class = PersonSerializer
    lookup_field = 'id'
    
    def perform_update(self, serializer):
        try:
            serializer.save()
        except IntegrityError as e:
            if 'duplicate key value violates unique constraint' in str(e):
                raise serializers.ValidationError({'error': 'A person with this identification already exists.'})
            raise serializers.ValidationError({'error': 'An integrity error occurred. Please check your data.'})
