import django_filters
from assignor.models import Procedure
from django.db.models import Q


class ProcedureFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(
        field_name='name', lookup_expr='icontains')
    category_name = django_filters.CharFilter(
        field_name='category__name', lookup_expr='icontains')
    isActive = django_filters.BooleanFilter(field_name='isActive')
    assignor = django_filters.CharFilter(
        field_name='assignor__cnpj', lookup_expr='icontains'
    )

    q = django_filters.CharFilter(
        method='filter_by_name_or_category__name',
    )

    class Meta:
        model = Procedure
        fields = ['name', 'category_name', 'isActive', 'assignor__cnpj']

    def filter_by_name_or_category__name(self, queryset, name, value):
        """
        Filter the queryset by matching value in any of the specified fields.
        """
        return queryset.filter(
            Q(name__icontains=value) |
            Q(category__name__icontains=value) |
            Q(assignor__cnpj__icontains=value)
        )
