from django.contrib import admin
from contracts.models import DraweeSimulation

class DraweeSimulationAdmin(admin.ModelAdmin):
    list_display = ('id', 'drawee', 'total_amount', 'downpayment', 'installment_number', 'installment_value', 'due_day')

admin.site.register(DraweeSimulation, DraweeSimulationAdmin)