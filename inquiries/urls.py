from django.urls import path

from inquiries.views.inquiries_consultation_view import ConsultaDetalheNegativoAPIView

urlpatterns = [
    path('consulta/<str:cpf>/', ConsultaDetalheNegativoAPIView.as_view(), name='consulta_detalhe_negativo'),
]
