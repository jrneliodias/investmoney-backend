from django.urls import path

from inquiries.views.inquiries_consultation_view import InquiriesConsultationAPIView, InquiriesListByCPFAPIView
from inquiries.views.risk_analysis_view import AdvancedRiskAnalysisView

urlpatterns = [
    path(
        'inquiries/make-inquiry/<str:cpf>/',
        InquiriesConsultationAPIView.as_view(),
        name='inquiries-consultation'
    ),
    path(
        'inquiries/by-cpf/<str:cpf>/',
        InquiriesListByCPFAPIView.as_view(),
        name='inquiries-by-cpf'
    ),
    path(
        'inquiries/advanced-risk-analysis/',
        AdvancedRiskAnalysisView.as_view(),
        name='advanced-risk-analysis'
    ),
]
