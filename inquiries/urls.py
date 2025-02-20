from django.urls import path

from inquiries.views.inquiries_consultation_view import InquiriesConsultationAPIView, InquiriesListByCPFAPIView
from inquiries.views.risk_analysis_view import RiskAnalysisView

urlpatterns = [
    path(
        'make-inquiry/<str:cpf>/',
        InquiriesConsultationAPIView.as_view(),
        name='inquiry-consultation'
    ),
    path(
        'inquiries/by-cpf/<str:cpf>/',
        InquiriesListByCPFAPIView.as_view(),
        name='inquiries-by-cpf'
    ),
    path(
        'risk-analysis/',
        RiskAnalysisView.as_view(),
        name='risk-analysis'
    ),
]
