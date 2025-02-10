from django.urls import path
from billing.views import *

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
    path(
        'billing/cobexpress/create-installment-charge/',
        CreateInstallmentChargeView.as_view(),
        name='create-installment-charge'
    ),
    path(
        'billing/cobexpress/installment-charges/',
        DraweeInstallmentChargeListView.as_view(),
        name='list-installment-charges'
    ),
]
