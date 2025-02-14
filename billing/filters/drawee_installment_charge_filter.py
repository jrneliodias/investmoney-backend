import django_filters
from billing.models import CobexpressCharge


class DraweeInstallmentChargeFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(
        field_name='status', lookup_expr='exact')
    data_vencimento = django_filters.DateFromToRangeFilter()
    valor_documento = django_filters.RangeFilter()
    numero_documento = django_filters.CharFilter(lookup_expr='icontains')
    sequencial = django_filters.NumberFilter(lookup_expr='exact')
    cnpj = django_filters.CharFilter(
        field_name='assignor__cnpj',
        lookup_expr='icontains'
    )

    class Meta:
        model = CobexpressCharge
        fields = [
            'status',
            'data_vencimento',
            'valor_documento',
            'numero_documento',
            'sequencial',
            'assignor__cnpj'
        ]
