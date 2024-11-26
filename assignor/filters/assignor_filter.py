import django_filters
from assignor.models import Assignor
from django.db.models import Q


class AssignorFilter(django_filters.FilterSet):
    cnpj = django_filters.CharFilter(
        field_name='cnpj', lookup_expr='icontains')
    fantasy_name = django_filters.CharFilter(
        field_name='fantasy_name', lookup_expr='icontains')
    social_reason = django_filters.CharFilter(
        field_name='social_reason', lookup_expr='icontains')
    email = django_filters.CharFilter(
        field_name='email', lookup_expr='icontains')
    phone = django_filters.CharFilter(
        field_name='phone', lookup_expr='icontains')
    q = django_filters.CharFilter(
        method='filter_by_all_fields',
    )

    class Meta:
        model = Assignor
        fields = ['cnpj', 'fantasy_name', 'social_reason', 'email', 'phone']

    def filter_by_all_fields(self, queryset, name, value):
        """
        Filter the queryset by matching value in any of the specified fields.
        """
        return queryset.filter(
            Q(cnpj__icontains=value) |
            Q(fantasy_name__icontains=value) |
            Q(social_reason__icontains=value) |
            Q(email__icontains=value) |
            Q(phone__icontains=value)
        )
