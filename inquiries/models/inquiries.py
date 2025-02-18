from django.db import models

class ConsultaDetalheNegativo(models.Model):
    match_keys = models.CharField(max_length=255)
    transaction_id = models.CharField(max_length=255, unique=True)
    has_min_register = models.BooleanField()
    has_negative_indicator = models.BooleanField()
    has_inquiry_indicator = models.BooleanField()
    total_indebtedness_value = models.DecimalField(max_digits=15, decimal_places=2)
    total_active_negative_appointments = models.IntegerField()
    total_inactive_negative_appointments = models.IntegerField()
    total_lawsuits_appointments = models.IntegerField()
    last_negative_appointment_date = models.DateTimeField(null=True, blank=True)
    total_registered_protests = models.IntegerField()
    total_inquiries_last_30_days = models.IntegerField()
    total_inquiries_last_60_days = models.IntegerField()
    total_inquiries_last_90_days = models.IntegerField()
    total_inquiries_more_90_days = models.IntegerField()
    
    total_inquiries_by_segment = models.JSONField(default=dict)
    status = models.JSONField(default=dict)
    evidences = models.JSONField(default=dict)

    query_id = models.CharField(max_length=255)
    elapsed_milliseconds = models.IntegerField()
    query_date = models.DateTimeField()

    class Meta:
        verbose_name = 'Consulta Detalhe Negativo'
        verbose_name_plural = 'Consultas Detalhe Negativo'

    def __str__(self):
        return f"Consulta {self.transaction_id} - Status: {self.status}"
