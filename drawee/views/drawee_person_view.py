from rest_framework import generics, permissions
from drawee.models import Person
from drawee.serializers import PersonSerializer
from drf_yasg.utils import swagger_auto_schema
from drf_yasg.utils import swagger_auto_schema
from utils.pagination import CustomPagination
from utils.inspector import LimitOffsetPaginatorInspectorClass
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee


class PersonCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            return Person.objects.all()
        if user.groups.filter(name='assignor').exists():
            return Person.objects.filter(drawee__assignor__user=user)

        if user.groups.filter(name='drawee').exists():
            return Person.objects.filter(drawee__user=user)

        return Person.objects.none()

    pagination_class = CustomPagination

    def get_serializer_class(self):

        return PersonSerializer

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PersonUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            return Person.objects.all()
        if user.groups.filter(name='assignor').exists():
            return Person.objects.filter(drawee__assignor__user=user)

        if user.groups.filter(name='drawee').exists():
            return Person.objects.filter(drawee__user=user)

        return Person.objects.none()

    def get_serializer_class(self):
        return PersonSerializer

    lookup_field = 'id'
