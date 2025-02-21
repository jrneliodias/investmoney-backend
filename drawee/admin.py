from django.contrib import admin
from .models import *
from assignor.models import Assignor
from django.utils.translation import gettext_lazy as _
from file_manager.models import S3File
from .forms import DisableValidationModelForm
from django.urls import reverse
from django.utils.html import format_html


class S3FileInline(admin.TabularInline):
    form = DisableValidationModelForm
    model = S3File
    extra = 1


class DraweeAdmin(admin.ModelAdmin):
    form = DisableValidationModelForm
    inlines = [S3FileInline]
    list_display = ('person', 'id', 'assignor', 'user', 'status', 'history_summary',
                    'created_at', 'updated_at')
    search_fields = ('assignor__cnpj', 'person__name',
                     'person__personal_documents__identification_number')
    list_filter = ('status', 'assignor', 'person', 'user')


class SpouseInline(admin.TabularInline):
    form = DisableValidationModelForm
    model = Spouse
    extra = 1  # Number of empty forms to show in the admin


class PersonalDocumentInline(admin.TabularInline):
    form = DisableValidationModelForm
    model = PersonalDocument
    extra = 1  # Number of empty forms to show in the admin


class DraweeInline(admin.TabularInline):
    form = DisableValidationModelForm
    model = Drawee
    extra = 1  # Number of empty forms to show in the admin


class PersonAdmin(admin.ModelAdmin):
    form = DisableValidationModelForm
    inlines = [
        DraweeInline,
        PersonalDocumentInline,
        SpouseInline,
    ]
    search_fields = ('full_name', 'drawee__assignor__fantasy_name',
                     'drawee__assignor__cnpj', 'email', 'phone', 'personal_documents__identification_number')

    list_display = ('full_name', 'id',  'drawee__assignor__fantasy_name', 'drawee__assignor__cnpj',
                    'email', 'phone',  'created_at', 'updated_at',)
    list_filter = ('drawee', 'drawee__assignor', 'drawee__assignor__fantasy_name',
                   'drawee__assignor__cnpj')


class PersonInline(admin.TabularInline):  # or admin.StackedInline
    model = Person
    extra = 0  # No extra empty forms


class AdressAdmin(admin.ModelAdmin):
    form = DisableValidationModelForm

    list_display = ('street', 'get_people','neighborhood','complement','id', 'number',
                    'city', 'state', 'country', 'postal_code', 'created_at', 'updated_at')

    inlines = [PersonInline]  # Show related Person objects inline

    def get_people(self, obj):
        # Return a comma-separated list of related Person names
        people_links = []
        for person in obj.residents.all():
            # Generate the URL for the Person change form
            url = reverse('admin:drawee_person_change', args=[person.id])
            # Create the HTML link
            link = f'<a href="{url}">{person.full_name}</a>'
            people_links.append(link)
            # Render the links as HTML
        return format_html(", ".join(people_links))
    get_people.short_description = 'Pessoas'  # Column header name


class PersonalDocumentAdmin(admin.ModelAdmin):
    form = DisableValidationModelForm
    list_display = ('user', 'spouse', 'type_doc', 'identification_number',
                    'issuer_date', 'issuer_state', 'issuing_institution', 'created_at', 'updated_at')


class SpouseAdmin(admin.ModelAdmin):
    form = DisableValidationModelForm
    list_display = ('user', 'id', 'name', 'nationality',
                    'birthplace', 'created_at', 'updated_at', 'created_at', 'updated_at')
    search_fields = ('user', 'name', 'nationality')


class BusinessAdmin(admin.ModelAdmin):
    form = DisableValidationModelForm
    list_display = ('enterprise__name', 'id',  'admission_date',
                    'housing_type', 'created_at', 'updated_at')


class EnterpriseAdmin(admin.ModelAdmin):
    form = DisableValidationModelForm
    list_display = ('name', 'id', 'cnpj', 'created_at', 'updated_at')


class HistorySummaryAdmin(admin.ModelAdmin):
    form = DisableValidationModelForm
    list_display = ('operation_code', 'assignor', 'free_consultations', 'needs_proofs',
                    'has_previous_assignor', 'previous_procedure', 'is_continuous', 'im_contact')


class PreRegisterAdmin(admin.ModelAdmin):
    form = DisableValidationModelForm

    list_display = ('name', 'id', 'assignor',
                    'email', 'cpf', 'phone', 'status', 'created_at', 'updated_at')
    search_fields = ('name', 'email', 'cpf', 'phone', 'assignor__fantasy_name',
                     'assignor__cnpj', 'assignor__user__username')
    list_filter = ('assignor', 'status', )


admin.site.register(PreRegister, PreRegisterAdmin)
admin.site.register(HistorySummary, HistorySummaryAdmin)

admin.site.register(PersonalDocument, PersonalDocumentAdmin)
admin.site.register(Spouse, SpouseAdmin)
admin.site.register(Business, BusinessAdmin)
admin.site.register(Enterprise, EnterpriseAdmin)
admin.site.register(Address, AdressAdmin)
admin.site.register(Person, PersonAdmin)
admin.site.register(Drawee, DraweeAdmin)
