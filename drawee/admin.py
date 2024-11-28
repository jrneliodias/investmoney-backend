from django.contrib import admin
from .models import *
from assignor.models import Assignor
# Register your models here.


class DraweeAdmin(admin.ModelAdmin):

    list_display = ('person', 'status', )
    search_fields = ('assignor',)
    list_filter = ('status',)


class PersonAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'birth_date', 'birthplace',
                    'nationality', 'profession', 'income', 'marital_status')


class AdressAdmin(admin.ModelAdmin):
    list_display = ('street', 'number', 'city', 'state', 'country')


class PersonalDocumentAdmin(admin.ModelAdmin):
    list_display = ('user', 'spouse', 'type_doc', 'identification_number',
                    'issuer_date', 'issuer_state', 'issuing_institution')


class SpouseAdmin(admin.ModelAdmin):
    list_display = ('user', 'name', 'nationality')
    search_fields = ('user', 'name', 'nationality')


class BusinessAdmin(admin.ModelAdmin):
    list_display = ('employer_name', 'person', 'cnpj', 'phone')


class HistorySummaryAdmin(admin.ModelAdmin):
    list_display = ('operation_code', 'assignor', 'free_consultations', 'needs_proofs',
                    'has_previous_assignor', 'previous_procedure', 'is_continuous', 'im_contact')


class PreRegisterAdmin(admin.ModelAdmin):

    list_display = ('name', 'email', 'cpf', 'phone', 'status')


admin.site.register(PreRegister, PreRegisterAdmin)
admin.site.register(HistorySummary, HistorySummaryAdmin)

admin.site.register(PersonalDocument, PersonalDocumentAdmin)
admin.site.register(Spouse, SpouseAdmin)
admin.site.register(Business, BusinessAdmin)
admin.site.register(Address, AdressAdmin)
admin.site.register(Person, PersonAdmin)
admin.site.register(Drawee, DraweeAdmin)
