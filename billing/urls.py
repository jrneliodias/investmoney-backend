from django.urls import path
from .views.cobexpress_view import GenerateCobexpressTokenView

urlpatterns = [
    path('cobexpress/generate-token/',
         GenerateCobexpressTokenView.as_view(),
         name='cobexpress-generate-token'),
]
