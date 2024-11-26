import django_filters
from drawee.models import Person, Drawee
from django.db.models import Q


class DraweeFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(method='filter_by_all_fields')
    name = django_filters.CharFilter(
        field_name='name', lookup_expr='icontains')
    identification_number = django_filters.CharFilter(
        field_name='personal_documents__identification_number', lookup_expr='icontains')
    assignor = django_filters.CharFilter(
        field_name='assignor__cnpj', lookup_expr='icontains')

    class Meta:
        model = Drawee
        fields = ['name', 'identification_number', 'assignor__cnpj']

    def filter_by_all_fields(self, queryset, name, value):
        return queryset.filter(
            Q(person__full_name__icontains=value) |
            Q(person__personal_documents__identification_number__icontains=value) |
            Q(assignor__cnpj__icontains=value)
        )
