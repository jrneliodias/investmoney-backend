from django.contrib import admin
from .models import *
from drawee.models import Drawee, PreRegister
# Register your models here.


class DraweeInline(admin.TabularInline):
    model = Drawee
    extra = 1  # Number of empty forms to show in the admin


class PreRegisterInline(admin.TabularInline):
    model = PreRegister
    extra = 1  # Number of empty forms to show in the admin


class ProcedureInline(admin.TabularInline):
    model = Procedure
    extra = 1  # Number of empty forms to show in the admin


class AssignorAdmin(admin.ModelAdmin):
    inlines = [DraweeInline, PreRegisterInline, ProcedureInline]
    list_display = ('fantasy_name', 'id', 'user', 'social_reason',
                    'cnpj', 'created_at', 'updated_at')

    list_filter = ('social_reason', 'cnpj', 'user', 'drawee')

    search_fields = ('fantasy_name', 'social_reason', 'cnpj')


class ProcedureAdmin(admin.ModelAdmin):
    list_display = ('name', 'id', 'assignor', 'description', 'price', 'isActive',
                    'category', 'created_at', 'updated_at')


class ProcedureCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'id', 'created_at', 'updated_at')


class PreRegisterProcedureAdmin(admin.ModelAdmin):
    list_display = ('pre_register', 'id', 'procedure',
                    'quantity', 'created_at', 'updated_at')
    
class AssignorBankDataAdmin(admin.ModelAdmin):
    list_display = ('id', 'assignor', 'bank_name', 'agency_number', 'account_number', 'created_at', 'updated_at', 'deleted_at', 'is_deleted')


admin.site.register(ProcedureCategory, ProcedureCategoryAdmin)
admin.site.register(Assignor, AssignorAdmin)
admin.site.register(Procedure, ProcedureAdmin)
admin.site.register(PreRegisterProcedure, PreRegisterProcedureAdmin)
admin.site.register(AssignorBankData, AssignorBankDataAdmin)
