from django.contrib import admin
from .models import *
from drawee.models import Drawee
# Register your models here.


class DraweeInline(admin.TabularInline):
    model = Drawee
    extra = 0  # Number of empty forms to show in the admin


class AssignorAdmin(admin.ModelAdmin):
    inlines = [DraweeInline]
    list_display = ('fantasy_name', 'social_reason', 'cnpj')


class ProcedureAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'price', 'isActive',
                    'category', 'created_at', 'updated_at')


class ProcedureCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at', 'updated_at')


class PreRegisterProcedureInline(admin.TabularInline):
    model = PreRegisterProcedure
    extra = 0  # Number of empty forms to show in the admin


admin.site.register(ProcedureCategory, ProcedureCategoryAdmin)
admin.site.register(Assignor, AssignorAdmin)
admin.site.register(Procedure, ProcedureAdmin)
