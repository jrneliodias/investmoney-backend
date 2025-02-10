import django_filters
from contracts.models import DraweeContract

class DraweeContractFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status", lookup_expr="iexact")
    assignor = django_filters.NumberFilter(field_name="assignor", lookup_expr="exact")
    class Meta:
        model = DraweeContract
        fields = ['status', 'assignor']