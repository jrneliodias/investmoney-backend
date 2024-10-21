import django_filters
from drawee.models import PreRegister


class PreRegisterFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(
        field_name='status', lookup_expr='exact')
    cpf = django_filters.CharFilter(field_name='cpf', lookup_expr='icontains')
    name = django_filters.CharFilter(
        field_name='name', lookup_expr='icontains')
    email = django_filters.CharFilter(
        field_name='email', lookup_expr='icontains')
    phone = django_filters.CharFilter(
        field_name='phone', lookup_expr='icontains')

    class Meta:
        model = PreRegister
        fields = ['status', 'cpf', 'name', 'email', 'phone']
