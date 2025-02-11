from django.contrib import admin
from contracts.models import DraweeSimulation, DraweeSelfieContract, DraweeContract

class DraweeSimulationAdmin(admin.ModelAdmin):
    list_display = ('id', 'drawee', 'original_amount', 'total_installment_amount', 'downpayment', 'installment_number', 'installment_value', 'due_day', 'created_at', 'updated_at', 'is_deleted')

class DraweeSelfieContractAdmin(admin.ModelAdmin):
    list_display = ('id', 'drawee', 'type', 'file_url', 'status', 'is_deleted', 'created_at', 'updated_at')

class DraweeContractAdmin(admin.ModelAdmin):
    list_display = ('id', 'drawee', 'assignor', 'drawee_simulation', 'drawee_selfie_contract', 'total_amount', 'downpayment', 'installment_number', 'installment_value', 'due_day', 'status', 'created_at', 'updated_at', 'is_deleted')

admin.site.register(DraweeSimulation, DraweeSimulationAdmin)
admin.site.register(DraweeSelfieContract, DraweeSelfieContractAdmin)
admin.site.register(DraweeContract, DraweeContractAdmin)