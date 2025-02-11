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

    path(
        'billing/cobexpress/installment-charge/<int:id>/',
        CobexpressChargeDraweeDetailByIdView.as_view(),
        name='installment-charge-detail'
    ),

    path(
        'billing/cobexpress/installment-charge/contract/<int:contract_id>/',
        CobexpressChargeDetailByContractView.as_view(),
        name='installment-charge-detail-contract'
    ),

    path(
        'billing/cobexpress/installment-charge/drawee/<int:drawee_id>/',
        CobexpressChargeDetailByDraweeView.as_view(),
        name='installment-charge-detail-contract'
    ),

    path(
        'billing/cobexpress/summary/',
        CobexpressStatusSummaryView.as_view(),
        name='cobexpress-status-summary'
    ),
]
