from django.urls import path
from contracts.views.simulations_view import SimulationRetrieveView


urlpatterns = [
    path('contract/simulations-available/cpf/<str:cpf>/', SimulationRetrieveView.as_view() , name='simulation-retrieve'),
]
