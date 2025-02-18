from django.urls import path
from .views.calculate_distance_view import CalculateDistanceView

urlpatterns = [
    path('geolocalization/calculate-drawee-assignor-distance/', CalculateDistanceView.as_view(), name='calculate-distance'),
]