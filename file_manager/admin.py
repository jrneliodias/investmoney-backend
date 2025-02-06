from django.contrib import admin
from . models import *
# Register your models here.


class FileAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'id', 'drawee', 'created_at',
                    'updated_at', 'type', 'is_deleted')
    list_filter = ('drawee', 'type', 'is_deleted')
    search_fields = ('drawee', 'file_name')


class AssignorS3FileAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'id', 'assignor', 'type', 'category', 'status', 'created_at',
                    'updated_at', 'is_deleted')
    list_filter = ('assignor', 'type', 'category', 'status', 'is_deleted')
    search_fields = ('assignor', 'file_name')


admin.site.register(S3File, FileAdmin)
admin.site.register(AssignorS3File, AssignorS3FileAdmin)
