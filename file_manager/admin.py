from django.contrib import admin
from . models import *
# Register your models here.


class FileAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'drawee', 'created_at',
                    'updated_at', 'type', 'is_deleted')


admin.site.register(S3File, FileAdmin)
