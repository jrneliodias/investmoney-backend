import django_filters
from drawee.models import PreRegister
from django.db.models import Q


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
    cnpj = django_filters.CharFilter(
        field_name='assignor__cnpj', lookup_expr='icontains')
    q = django_filters.CharFilter(
        method='filter_by_all_fields',
    )

    class Meta:
        model = PreRegister
        fields = ['status', 'cpf', 'name', 'email', 'phone']

    def filter_by_all_fields(self, queryset, name, value):
        """
        Filter the queryset by matching value in any of the specified fields.
        """
        return queryset.filter(
            Q(name__icontains=value) |
            Q(email__icontains=value) |
            Q(cpf__icontains=value) |
            Q(phone__icontains=value) |
            Q(assignor__cnpj__icontains=value)

        )
