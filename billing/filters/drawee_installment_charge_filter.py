import django_filters
from billing.models import CobexpressCharge


class DraweeInstallmentChargeFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(
        field_name='status',
    )
    cnpj = django_filters.CharFilter(
        field_name='assignor__cnpj',
        lookup_expr='icontains'
    )

    class Meta:
        model = CobexpressCharge
        fields = ['status', 'assignor__cnpj']
