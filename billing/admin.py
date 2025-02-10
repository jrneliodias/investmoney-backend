from django.contrib import admin
from billing.models.cobexpress_charge import CobexpressCharge
# Register your models here.


class CobexpressChargeAdmin(admin.ModelAdmin):
    list_display = ('id', 'sequencial', 'drawee', 'assignor', 'numero_documento', 'data_emissao',
                    'data_vencimento', 'valor_documento', 'status_retorno', 'created_at')
    list_filter = ('assignor', 'status_retorno')
    search_fields = ('assignor__name', 'drawee__name')


admin.site.register(CobexpressCharge, CobexpressChargeAdmin)
