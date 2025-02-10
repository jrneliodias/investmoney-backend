from django.contrib import admin
from contracts.models import DraweeSimulation, DraweeSelfieContract

class DraweeSimulationAdmin(admin.ModelAdmin):
    list_display = ('id', 'drawee', 'total_amount', 'downpayment', 'installment_number', 'installment_value', 'due_day')

class DraweeSelfieContractAdmin(admin.ModelAdmin):
    list_display = ('id', 'drawee', 'type', 'file_url', 'status', 'is_deleted')
    readonly_fields = ('created_at', 'updated_at')

print(DraweeSelfieContract)
admin.site.register(DraweeSimulation, DraweeSimulationAdmin)
admin.site.register(DraweeSelfieContract, DraweeSelfieContractAdmin)