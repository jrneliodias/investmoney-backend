from django.urls import path
from .views.cobexpress_view import GenerateCobexpressTokenView
from .views.charge_view import CreateChargeView

urlpatterns = [
    path(
        'billing/cobexpress/generate-token/',
        GenerateCobexpressTokenView.as_view(),
        name='cobexpress-generate-token'
    ),
    path(
        'billing/cobexpress/create-charge-manually/',
        CreateChargeView.as_view(),
        name='cobexpress-create-charge'
    ),
]
