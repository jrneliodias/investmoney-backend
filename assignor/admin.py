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


admin.site.register(Assignor, AssignorAdmin)
