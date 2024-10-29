import django_filters
from assignor.models import ProcedureCategory
from django.db.models import Q


class ProcedureCategoryFilter(django_filters.FilterSet):

    q = django_filters.CharFilter(
        method='filter_by_name',
    )

    class Meta:
        model = ProcedureCategory
        fields = ['name']

    def filter_by_name(self, queryset, name, value):
        """
        Filter the queryset by matching value in any of the specified fields.
        """
        return queryset.filter(
            Q(name__icontains=value) |
            Q(category__name__icontains=value)
        )
