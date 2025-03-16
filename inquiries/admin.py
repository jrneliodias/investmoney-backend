from django.contrib import admin
from inquiries.models.inquiries import Inquiries
from inquiries.models.analysis_risk import AnalysisRisk
from inquiries.models import RiskAnalysisConfig


class InquiriesAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'match_keys', 'has_negative_indicator',
                    'has_inquiry_indicator', 'query_id', 'query_date')

    def get_total_inquiries_by_segment(self, obj):
        return obj.total_inquiries_by_segment

    def get_status(self, obj):
        return obj.status

    def get_evidences(self, obj):
        return obj.evidences

    get_total_inquiries_by_segment.short_description = 'Inquiries by Segment'
    get_status.short_description = 'Status'
    get_evidences.short_description = 'Evidences'

    readonly_fields = ('get_total_inquiries_by_segment',
                       'get_status', 'get_evidences')


class AnalysisRiskAdmin(admin.ModelAdmin):
    list_display = ('cpf', 'score_de_credito', 'rating_de_credito', 'registro_minimo', 'consultas', 'indicador_negativo', 'indicador_de_consulta', 'valor_total_endividamento',
                    'total_de_consultas_ultimos_30_dias', 'patrimonio', 'renda_estimada', 'empregado', 'recebendo_assistencia', 'score_financeiro', 'nivel_de_risco', 'reprovado', 'created_at', 'updated_at')


class RiskAnalysisConfigAdmin(admin.ModelAdmin):
    list_display = ('learning_rate', 'num_iterations',
                    'batch_size', 'lambda_reg', 'test_size', 'random_state')


admin.site.register(Inquiries, InquiriesAdmin)
admin.site.register(AnalysisRisk, AnalysisRiskAdmin)
admin.site.register(RiskAnalysisConfig, RiskAnalysisConfigAdmin)
