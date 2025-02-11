from django.urls import path
from contracts.views.simulations_view import SimulationRetrieveView
from contracts.views.drawee_simulation_view import DraweeSimulationView, DraweeSimulationDetailView, DraweeSimulationDestroyView
from contracts.views.drawee_installments_view import DraweeSimulationInstallmentView
from contracts.views.drawee_selfie_contract_view import DraweeSelfieContractUploadView, DraweeSelfieContractDownloadView, DraweeSelfieContractDeleteView, DraweeSelfieContractListView, DraweeSelfieContractUpdateView
from contracts.views.drawee_contract_view import *

urlpatterns = [
    path(
        'contract/simulations-available/cpf/<str:cpf>/',
        SimulationRetrieveView.as_view(),
        name='simulation-retrieve'
    ),
    path(
        'contract/drawee-simulations/',
        DraweeSimulationView.as_view(),
        name='drawee-simulation'
    ),
    path(
        'contract/drawee-simulations/drawee/<int:drawee_id>/',
        DraweeSimulationDetailView.as_view(),
        name='drawee-simulation-detail'
    ),
    path(
        'contract/drawee-simulations/delete/<int:id>/',
        DraweeSimulationDestroyView.as_view(),
        name='drawee-simulation-delete'
    ),
    path(
        'contract/simulations/send-installments/',
        DraweeSimulationInstallmentView.as_view(),
        name='drawee-installments'
    ),
    path(
        'contract/drawee-contract-selfie/upload/',
        DraweeSelfieContractUploadView.as_view(),
        name='drawee-selfie-contract'
    ),
    path(
        'contract/drawee-contract-selfie/download/<int:id>/',
        DraweeSelfieContractDownloadView.as_view(),
        name='drawee-selfie-contract-download'
    ),
    path(
        'contract/drawee-contract-selfie/delete/<int:id>/',
        DraweeSelfieContractDeleteView.as_view(),
        name='drawee-selfie-contract-delete'
    ),
    path(
        'contract/drawee-contract-selfie/list/',
        DraweeSelfieContractListView.as_view(),
        name='drawee-selfie-contract-list'
    ),
    path(
        'contract/drawee-contract-selfie/upload/<int:id>/',
        DraweeSelfieContractUpdateView.as_view(),
        name='drawee-selfie-contract-update'),
    path(
        'contract/drawee-contract/',
        DraweeContractListCreateView.as_view(),
        name='drawee-contract'
    ),
    path(
        'contract/drawee-contract/drawee/<int:drawee_id>/',
        DraweeContractRetrieveByDraweeIdView.as_view(),
        name='drawee-contract-by-drawee-id'
    ),
    path(
        'contract/drawee-contract/contract/<int:id>/',
        DraweeContractRetrieveByContractIdView.as_view(),
        name='drawee-contract-by-contract-id'
    ),
    path(
        'contract/drawee-contract/delete/<int:id>/',
        DraweeContractDestroyView.as_view(),
        name='drawee-contract-delete'
    ),
    path(
        'contract/drawee-contract/update/<int:id>/',
        DraweeContractUpdateView.as_view(),
        name='drawee-contract-update'),

]
