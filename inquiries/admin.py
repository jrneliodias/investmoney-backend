from django.contrib import admin
from inquiries.models.inquiries import ConsultaDetalheNegativo

class ConsultaDetalheNegativoAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'match_keys', 'has_negative_indicator', 'has_inquiry_indicator', 'query_id', 'query_date')

    def get_total_inquiries_by_segment(self, obj):
        return obj.total_inquiries_by_segment

    def get_status(self, obj):
        return obj.status

    def get_evidences(self, obj):
        return obj.evidences

    get_total_inquiries_by_segment.short_description = 'Inquiries by Segment'
    get_status.short_description = 'Status'
    get_evidences.short_description = 'Evidences'

    readonly_fields = ('get_total_inquiries_by_segment', 'get_status', 'get_evidences')

admin.site.register(ConsultaDetalheNegativo, ConsultaDetalheNegativoAdmin)

