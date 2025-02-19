from django.contrib import admin

from .models import DraweeAssignorDistance, Geolocalization

class DraweeAssignorDistanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'pre_register', 'assignor', 'assignor_latitude', 'assignor_longitude', 'drawee_latitude', 'drawee_longitude', 'distance', 'created_at', 'updated_at', 'is_deleted')

class GeolocalizationAdmin(admin.ModelAdmin):
    list_display = ('id', 'assignor', 'latitude', 'longitude', 'created_at', 'updated_at', 'is_deleted')

admin.site.register(DraweeAssignorDistance, DraweeAssignorDistanceAdmin)
admin.site.register(Geolocalization, GeolocalizationAdmin)